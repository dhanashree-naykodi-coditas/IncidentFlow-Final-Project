"""Administrator script (spec: accounts are created outside the web app, D-023).

Usage:  python -m incidentflow.access.admin --db app.db create NAME [--responder]
        ... set-responder NAME --on/--off | deactivate NAME | reset-password NAME
A generated password is printed once and never stored in plain text or committed.
"""
import argparse
import secrets
import sqlite3
import sys

from ..db import connect, iso, utcnow
from . import repository as repo
from .passwords import hash_password
from .service import MAX_NAME_LENGTH


def create_person(conn, name, password=None, is_responder=False):
    generated = password is None
    password = password or secrets.token_urlsafe(12)
    if len(name.strip()) > MAX_NAME_LENGTH:
        raise ValueError(f"name must be at most {MAX_NAME_LENGTH} characters")
    try:
        pid = repo.add_person(conn, name, hash_password(password), is_responder, iso(utcnow()))
    except sqlite3.IntegrityError:
        raise ValueError(f"a person named '{name.strip()}' already exists") from None
    return pid, (password if generated else None)


def reset_password(conn, name, password=None):
    generated = password is None
    password = password or secrets.token_urlsafe(12)
    if not repo.update_person(conn, name, password_hash=hash_password(password)):
        raise KeyError(name)
    return password if generated else None


def set_responder(conn, name, on: bool):
    if not repo.update_person(conn, name, is_responder=int(on)):
        raise KeyError(name)


def deactivate(conn, name):
    if not repo.update_person(conn, name, active=0):
        raise KeyError(name)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="incidentflow.access.admin")
    ap.add_argument("--db", required=True)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("create"); c.add_argument("name"); c.add_argument("--responder", action="store_true")
    r = sub.add_parser("set-responder"); r.add_argument("name"); g = r.add_mutually_exclusive_group(required=True)
    g.add_argument("--on", action="store_true"); g.add_argument("--off", action="store_true")
    d = sub.add_parser("deactivate"); d.add_argument("name")
    p = sub.add_parser("reset-password"); p.add_argument("name")
    a = ap.parse_args(argv)
    conn = connect(a.db)
    repo.init_schema(conn)
    try:
        return _run(a, conn)
    except (ValueError, KeyError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    finally:
        conn.close()


def _run(a, conn):
    if a.cmd == "create":
        _, pw = create_person(conn, a.name, is_responder=a.responder)
        print(f"created {a.name}; one-time password: {pw}")
    elif a.cmd == "set-responder":
        set_responder(conn, a.name, a.on)
    elif a.cmd == "deactivate":
        deactivate(conn, a.name)
    elif a.cmd == "reset-password":
        print(f"one-time password: {reset_password(conn, a.name)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
