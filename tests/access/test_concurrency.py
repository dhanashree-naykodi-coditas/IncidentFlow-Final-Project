"""CR-01: sign-in must work when requests are handled by several threads at once.

Written to fail before the fix: it ran into 'SQLite objects created in a thread can only be used
in that same thread' and timeouts. The test client cannot show this (single-threaded), so one
test uses a connection across threads and one runs a real server.
"""
import concurrent.futures as cf
import os
import secrets
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx

from incidentflow.access import admin, init_schema
from incidentflow.db import connect

SRC = str(Path(__file__).resolve().parents[2] / "src")


def test_connection_usable_from_another_thread(db_path):
    conn = connect(db_path)
    with cf.ThreadPoolExecutor(1) as ex:
        assert ex.submit(lambda: conn.execute("SELECT 1").fetchone()[0]).result() == 1
    conn.close()


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def test_concurrent_sign_ins_against_real_server(db_path):
    pw = secrets.token_urlsafe(14)
    c = connect(db_path)
    init_schema(c)
    admin.create_person(c, "Riya", pw, True)
    c.close()
    port = _free_port()
    srv = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "--app-dir", SRC, "--factory", "incidentflow.main:create_app",
         "--host", "127.0.0.1", "--port", str(port), "--log-level", "warning"],
        env={**os.environ, "INCIDENTFLOW_DB": db_path},
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(100):
            try:
                httpx.get(base + "/signin", timeout=1)
                break
            except httpx.TransportError:
                time.sleep(0.2)
        else:
            raise AssertionError("server did not start")

        def hit(_):
            return httpx.post(base + "/signin", data={"name": "Riya", "password": pw}, timeout=60).status_code

        with cf.ThreadPoolExecutor(16) as ex:
            results = list(ex.map(hit, range(48)))
        assert results == [303] * 48
    finally:
        srv.terminate()
        srv.wait(timeout=10)
