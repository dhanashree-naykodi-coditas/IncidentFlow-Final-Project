"""Whole-app check against a real server: concurrent responders declare incidents, claim leads,
change severity and post updates. Guards against thread and database-lock problems that the
single-threaded test client cannot show (see the access CR-01 finding)."""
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
from incidentflow.timeline import service as tl

SRC = str(Path(__file__).resolve().parents[1] / "src")


def test_concurrent_responders_on_a_real_server(db_path, app):
    pw = secrets.token_urlsafe(14)
    c = connect(db_path)
    ids = [admin.create_person(c, f"R{n}", pw, is_responder=True)[0] for n in range(6)]
    seed = people.get_person(c, ids[0])
    IncidentService(c).declare(seed, "Seed incident", "Sev2")     # incident 1, the one everyone updates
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
                codes.append(cl.post("/signin", data={"name": f"R{n}", "password": pw}).status_code)
                tok = lambda: re.search(r'name="csrf_token" value="([^"]+)"', cl.get("/signin").text).group(1)
                r = cl.post("/incidents", data={"title": f"Outage {n}", "severity": "Sev2", "csrf_token": tok()},
                            follow_redirects=False)
                codes.append(r.status_code)
                for k in range(5):
                    codes.append(cl.post("/incidents/1/updates", data={"text": f"r{n} note {k}", "csrf_token": tok()},
                                         follow_redirects=False).status_code)
                codes.append(cl.post("/incidents/1/lead/claim", data={"csrf_token": tok()},
                                     follow_redirects=False).status_code)
                codes.append(cl.post("/incidents/1/severity", data={"severity": ["Sev1", "Sev3"][n % 2],
                                     "csrf_token": tok()}, follow_redirects=False).status_code)
                codes.append(cl.get("/incidents").status_code)
            return codes

        with cf.ThreadPoolExecutor(6) as ex:
            results = list(ex.map(responder, range(6)))
    finally:
        srv.terminate(); srv.wait(timeout=10)

    flat = [code for r in results for code in r]
    assert not [c for c in flat if c >= 500], results
    assert flat.count(409) == 5                       # exactly one lead claim wins, five get 409
    c = connect(db_path)
    assert len(IncidentService(c).list_all()) == 7    # the seed plus six declared
    entries = tl.list_entries(c, 1)
    assert sum(e.event_type == "update" for e in entries) == 30
    assert sum(e.event_type == "lead_changed" for e in entries) == 1
    assert [e.occurred_at for e in entries] == sorted(e.occurred_at for e in entries)
    c.close()
