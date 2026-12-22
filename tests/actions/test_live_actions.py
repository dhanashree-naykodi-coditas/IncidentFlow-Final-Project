"""AC-T25: six responders work on actions at once against a real server."""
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
from incidentflow.actions.service import ActionService
from incidentflow.db import connect
from incidentflow.incidents.service import IncidentService
from incidentflow.timeline import service as tl

SRC = str(Path(__file__).resolve().parents[2] / "src")


def test_concurrent_responders_on_actions(db_path, app):
    pw = secrets.token_urlsafe(14)
    c = connect(db_path)
    ids = [admin.create_person(c, f"R{n}", pw, is_responder=True)[0] for n in range(6)]
    seed = people.get_person(c, ids[0])
    iid = IncidentService(c).declare(seed, "Seed incident", "Sev2")
    shared = ActionService(c).create_action(seed, iid, "Everyone wants this", owner_me=False)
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
            out = {}
            with httpx.Client(base_url=base, timeout=60) as cl:
                assert cl.post("/signin", data={"name": f"R{n}", "password": pw}).status_code in (200, 303)
                tok = lambda: re.search(r'name="csrf_token" value="([^"]+)"', cl.get("/signin").text).group(1)
                out["claim"] = cl.post(f"/actions/{shared}/claim", data={"csrf_token": tok()}, follow_redirects=False).status_code
                r = cl.post(f"/incidents/{iid}/actions", data={"title": f"mine {n}", "owner": "me", "csrf_token": tok()},
                            follow_redirects=False)
                out["create"] = r.status_code
                mine = int(re.search(r'/actions/(\d+)">mine %d<' % n, cl.get(f"/incidents/{iid}/actions").text).group(1))
                out["done"] = cl.post(f"/actions/{mine}/status", data={"new_status": "done", "csrf_token": tok()},
                                      follow_redirects=False).status_code
                out["read"] = cl.get(f"/incidents/{iid}/timeline").status_code
            return out
        with cf.ThreadPoolExecutor(6) as ex:
            results = list(ex.map(responder, range(6)))
    finally:
        srv.terminate(); srv.wait(timeout=10)

    codes = [v for r in results for v in r.values()]
    assert not [x for x in codes if x >= 500], results
    assert sorted(r["claim"] for r in results) == [303] + [409] * 5
    assert all(r["create"] == 303 and r["done"] == 303 and r["read"] == 200 for r in results)
    c = connect(db_path)
    ev = tl.list_entries(c, iid)
    count = lambda kind: sum(e.event_type == kind for e in ev)
    assert (count("action_created"), count("action_owner_changed"), count("action_status_changed")) == (7, 1, 6)
    assert [e.occurred_at for e in ev] == sorted(e.occurred_at for e in ev)
    assert ActionService(c).get(shared).owner_name is not None
    c.close()
