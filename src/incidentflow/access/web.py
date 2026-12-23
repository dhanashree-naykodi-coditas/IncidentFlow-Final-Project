"""Sign-in/sign-out pages and the guards other modules' routes use (AX-K4, K5, K8, K10).

Reading needs no sign-in (D-024): read routes simply do not use `responder_dep`.
"""
from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from jinja2 import Environment

from ..db import connect
from .service import AccessService, NotAllowed, SignInError, Throttled

COOKIE = "session"
DRAFT_FIELDS = ("title", "text", "affected_service", "impact", "summary", "root_cause", "went_well", "went_badly")
DRAFT_LIMIT = 10000   # a browser sends each line break as two characters, the server counts one (RV-CR-03)
NO_STORE = {"Cache-Control": "no-store"}  # pages may carry a token (CR-08)
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1", "[::1]"}
LOCAL_PEERS = {"127.0.0.1", "::1"}

_env = Environment(autoescape=True)  # all output escaped (XC-05)
_PAGE = _env.from_string("""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Sign in</title></head>
<body><main>
<h1>Sign in</h1>
{% if person %}
  <p>Signed in as {{ person.name }}.</p>
  <form method="post" action="/signout">
    <input type="hidden" name="csrf_token" value="{{ token }}">
    <button type="submit">Sign out</button>
  </form>
{% else %}
  {% if error %}<p role="alert">{{ error }}</p>{% endif %}
  <form method="post" action="/signin">
    <p><label for="name">Name</label> <input id="name" name="name" autocomplete="username" required></p>
    <p><label for="password">Password</label>
       <input id="password" name="password" type="password" autocomplete="current-password" required></p>
    <button type="submit">Sign in</button>
  </form>
{% endif %}
</main></body></html>""")

router = APIRouter()


def get_service(request: Request):
    conn = connect(request.app.state.db_path)
    try:
        yield AccessService(conn)
    finally:
        conn.close()


class SignInRequired(HTTPException):
    """The request needs a signed-in person and there is none (never signed in, or the session ended)."""

    def __init__(self):
        super().__init__(status_code=403, detail="you are not signed in, or your session has ended")


async def draft_dep(request: Request) -> dict:
    """Remember what the person typed so an error page can give it back instead of losing it
    (XC-13, XC-15). Only a few named text fields are kept, never the token or a password."""
    try:
        form = await request.form()
    except Exception:
        return {}
    draft = {k: form[k][:DRAFT_LIMIT] for k in DRAFT_FIELDS if isinstance(form.get(k), str) and form[k].strip()}
    request.state.draft = draft
    return draft


def current_person_dep(request: Request, svc: AccessService = Depends(get_service)):
    """Signed-in person or None. Never reads an identity from the request body (XC-03)."""
    return svc.current_person(request.cookies.get(COOKIE))


def responder_dep(request: Request, svc: AccessService = Depends(get_service)):
    """Use on every write route; enforced on the server (XC-06)."""
    sid = request.cookies.get(COOKIE)
    if svc.current_person(sid) is None:
        raise SignInRequired()
    try:
        return svc.require_responder(sid)
    except NotAllowed as e:
        raise HTTPException(status_code=403, detail=str(e))


def csrf_dep(request: Request, csrf_token: str = Form(""), draft: dict = Depends(draft_dep),
             svc: AccessService = Depends(get_service)):
    """Use on every state-changing route (XC-04). The session is checked first so an ended
    session is reported as that, not as a bad token (XC-13)."""
    sid = request.cookies.get(COOKIE)
    if svc.current_person(sid) is None:
        raise SignInRequired()
    if not svc.check_token(sid, csrf_token):
        raise HTTPException(status_code=403, detail="missing or invalid request token; reload the page and try again")


def _secure_enough(request: Request) -> bool:
    """HTTPS, or plain HTTP only when both the Host and the connecting address are local.
    The Host header alone is client-controlled, so the peer address is checked too (CR-04)."""
    if request.url.scheme == "https":
        return True
    peer = request.client.host if request.client else ""
    return (request.url.hostname or "") in LOCAL_HOSTS and peer in LOCAL_PEERS


@router.get("/signin", response_class=HTMLResponse)
def signin_page(request: Request, svc: AccessService = Depends(get_service)):
    sid = request.cookies.get(COOKIE)
    person = svc.current_person(sid)
    return HTMLResponse(_PAGE.render(person=person, token=svc.issue_token(sid), error=None),
                        headers=NO_STORE)


@router.post("/signin", response_class=HTMLResponse)
def signin(request: Request, name: str = Form(""), password: str = Form(""),
           svc: AccessService = Depends(get_service)):
    if not _secure_enough(request):
        raise HTTPException(status_code=403, detail="sign-in requires HTTPS on this host")
    try:
        sid = svc.sign_in(name, password, old_session_id=request.cookies.get(COOKIE))
    except Throttled as e:
        return HTMLResponse(_PAGE.render(person=None, token=None, error=str(e)), status_code=429, headers=NO_STORE)
    except SignInError as e:
        return HTMLResponse(_PAGE.render(person=None, token=None, error=str(e)), status_code=401, headers=NO_STORE)
    resp = RedirectResponse("/signin", status_code=303)
    resp.set_cookie(COOKIE, sid, httponly=True, samesite="lax",
                    secure=request.url.scheme == "https", max_age=12 * 3600)
    return resp


@router.post("/signout", dependencies=[Depends(csrf_dep)])
def signout(request: Request, svc: AccessService = Depends(get_service)):
    svc.sign_out(request.cookies.get(COOKIE))
    resp = RedirectResponse("/signin", status_code=303)
    resp.delete_cookie(COOKIE)
    return resp
