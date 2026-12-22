"""RV-T29: responders save the same first version at the same time while readers load pages and the export,
against a real server. Exactly one save wins; nobody gets a server error; every page is complete."""
import concurrent.futures as cf
import os
import re
import secrets
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import httpx

from incidentflow.access import admin, repository as people
from incidentflow.db import connect
from incidentflow.incidents.service import IncidentService

SRC = str(Path(__file__).resolve().parents[2] / "src")


def test_contested_first_save_and_readers(db_path, app):
    pw = secrets.token_urlsafe(14)
    c = connect(db_path)
    ids = [admin.create_person(c, f"R{n}", pw, is_responder=True)[0] for n in range(6)]
    svc = IncidentService(c)
    lead = people.get_person(c, ids[0])
    iid = svc.declare(lead, "Seed incident", "Sev2")
    svc.change_status(lead, iid, "resolved")
    c.close()
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    srv = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "--app-dir", SRC, "--factory", "incidentflow.main:create_app",
         "--host", "127.0.0.1", "--port", str(port), "--log-level", "warning"],
        env={**os.environ, "INCIDENTFLOW_DB": db_path}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(100):
            try:
                httpx.get(base + "/signin", timeout=1); break
            except httpx.TransportError:
                time.sleep(0.2)
        else:
            raise AssertionError("server did not start")
        gate = threading.Barrier(6)

        def responder(n):
            with httpx.Client(base_url=base, timeout=60) as cl:
                assert cl.post("/signin", data={"name": f"R{n}", "password": pw}).status_code in (200, 303)
                tok = re.search(r'name="csrf_token" value="([^"]+)"', cl.get("/signin").text).group(1)
                gate.wait(timeout=60)                                   # all six save from version 0 at once
                first = cl.post(f"/incidents/{iid}/review", data={"csrf_token": tok, "version": "0",
                                "summary": f"by R{n}", "root_cause": f"cause {n}"}, follow_redirects=False)
                return first.status_code

        def reader(n):
            pages = []
            with httpx.Client(base_url=base, timeout=60) as cl:
                for _ in range(10):
                    for path in (f"/incidents/{iid}/review", f"/incidents/{iid}/export.txt", f"/incidents/{iid}"):
                        r = cl.get(path)
                        pages.append((path, r.status_code, r.text))
            return pages

        with cf.ThreadPoolExecutor(12) as ex:
            writers = [ex.submit(responder, n) for n in range(6)]
            readers = [ex.submit(reader, n) for n in range(6)]
            codes = [f.result() for f in writers]
            pages = [p for f in readers for p in f.result()]
    finally:
        srv.terminate(); srv.wait(timeout=10)

    assert sorted(codes) == [303, 409, 409, 409, 409, 409], codes            # exactly one winner, no server error
    assert len(pages) == 180 and all(code == 200 for _, code, _ in pages)
    for path, _, text in pages:
        if path.endswith("export.txt"):
            assert "ACTIONS (open ones are follow-ups still to do)" in text and text.endswith("\n")
        else:
            assert text.rstrip().endswith("</html>"), path                    # every page complete
    c = connect(db_path)
    row = c.execute("SELECT version, summary, status FROM review WHERE incident_id = ?", (iid,)).fetchone()
    assert row["version"] == 1 and row["status"] == "draft" and row["summary"].startswith("by R")
    assert c.execute("SELECT count(*) FROM review").fetchone()[0] == 1
    c.close()
