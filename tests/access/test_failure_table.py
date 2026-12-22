"""CR-03: the failed-attempt table must not grow without limit."""
import pytest

from incidentflow.access import SignInError, admin


def count(conn):
    return conn.execute("SELECT count(*) FROM login_failure").fetchone()[0]


def test_old_failures_are_pruned(svc, conn, clock, people):
    for i in range(4):
        with pytest.raises(SignInError):
            svc.sign_in(f"ghost{i}", "wrong-password-1")
    assert count(conn) == 4
    clock.advance(minutes=11)
    with pytest.raises(SignInError):
        svc.sign_in("another", "wrong-password-1")
    assert count(conn) == 1          # only the new failure remains


def test_oversize_names_are_rejected_and_not_stored(svc, conn, people):
    with pytest.raises(SignInError):
        svc.sign_in("x" * 5000, "wrong-password-1")
    assert count(conn) == 0


def test_admin_rejects_oversize_name(conn):
    with pytest.raises(ValueError, match="at most"):
        admin.create_person(conn, "n" * 101)
