"""IV-T21: readers load the overview and list while responders change things, against a real server."""
import concurrent.futures as cf
import os
import re
import secrets
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx

from incidentflow.access import admin, repository as people
from incidentflow.db import connect
from incidentflow.incidents.service import IncidentService

SRC = str(Path(__file__).resolve().parents[2] / "src")


def test_readers_and_writers_at_the_same_time(db_path, app):
    pw = secrets.token_urlsafe(14)
    c = connect(db_path)
    ids = [admin.create_person(c, f"R{n}", pw, is_responder=True)[0] for n in range(6)]
    iid = IncidentService(c).declare(people.get_person(c, ids[0]), "Seed incident", "Sev2")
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

        def responder(n):
            codes = []
            with httpx.Client(base_url=base, timeout=60) as cl:
                assert cl.post("/signin", data={"name": f"R{n}", "password": pw}).status_code in (200, 303)
                tok = lambda: re.search(r'name="csrf_token" value="([^"]+)"', cl.get("/signin").text).group(1)
                for k in range(5):
                    codes.append(cl.post(f"/incidents/{iid}/updates", data={"text": f"R{n} note {k}", "csrf_token": tok()},
                                         follow_redirects=False).status_code)
                    codes.append(cl.post(f"/incidents/{iid}/actions", data={"title": f"R{n} action {k}", "owner": "me",
                                         "csrf_token": tok()}, follow_redirects=False).status_code)
                    codes.append(cl.post(f"/incidents/{iid}/severity", data={"severity": ("Sev1", "Sev2", "Sev3")[k % 3],
                                         "csrf_token": tok()}, follow_redirects=False).status_code)
            return codes

        def reader(n):
            pages = []
            with httpx.Client(base_url=base, timeout=60) as cl:
                for _ in range(10):
                    for path in (f"/incidents/{iid}", "/incidents"):
                        r = cl.get(path)
                        pages.append((r.status_code, r.text))
            return pages

        with cf.ThreadPoolExecutor(12) as ex:
            writers = [ex.submit(responder, n) for n in range(6)]
            readers = [ex.submit(reader, n) for n in range(6)]
            wcodes = [x for f in writers for x in f.result()]
            pages = [p for f in readers for p in f.result()]
    finally:
        srv.terminate(); srv.wait(timeout=10)

    assert all(code == 303 for code in wcodes), sorted(set(wcodes))
    assert len(pages) == 120 and all(code == 200 for code, _ in pages)
    assert all(text.rstrip().endswith("</html>") for _, text in pages)             # every page complete
    # Within one page the parts agree (one read, IV-F08): people's open counts add up to the open-actions table
    overviews = [t for _, t in pages if "Who is doing what" in t]
    assert len(overviews) == 60
    for text in overviews:
        counted = sum(int(n) for n in re.findall(r"<li>(?!Lead)[^<]*?: (\d+) open actions?", text))
        assert counted == text.count('<td><a href="/actions/'), text[:200]
    c = connect(db_path)
    assert c.execute("SELECT count(*) FROM action").fetchone()[0] == 30
    c.close()
