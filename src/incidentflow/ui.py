"""Shared page layout and helpers. All output is escaped (XC-05). Laptop-width layout only (D-026)."""
from html import escape

from fastapi import Request
from fastapi.responses import HTMLResponse
from jinja2 import DictLoader, Environment

from .access.service import AccessService
from .access.web import COOKIE

NO_STORE = {"Cache-Control": "no-store"}

_BASE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>{% block title %}{% endblock %} - IncidentFlow</title>
<style>
 body{font-family:system-ui,sans-serif;max-width:64rem;margin:1rem auto;padding:0 1rem;line-height:1.4}
 table{border-collapse:collapse;width:100%} th,td{border:1px solid #999;padding:.3rem .5rem;text-align:left;vertical-align:top}
 label{display:inline-block;min-width:9rem} fieldset{margin:1rem 0} .note{color:#333} [role=alert]{border:2px solid #900;padding:.5rem}
</style></head>
<body>
<header><nav aria-label="Main"><a href="/incidents">Incidents</a> |
{% if person %}Signed in as {{ person.name }}{% if not person.is_responder %} (read only){% endif %} | <a href="/signin">Account</a>
{% else %}<a href="/signin">Sign in</a>{% endif %}</nav></header>
<main>{% block body %}{% endblock %}</main>
</body></html>"""

env = Environment(autoescape=True, loader=DictLoader({"base.html": _BASE}))


def template(name: str, body: str):
    """Register a page template that extends the base layout."""
    src = "{% extends 'base.html' %}" + body
    env.loader.mapping[name] = src
    return name


def context(request: Request, svc: AccessService, **extra) -> dict:
    sid = request.cookies.get(COOKIE)
    return {"person": svc.current_person(sid), "token": svc.issue_token(sid), **extra}


def render(name: str, request: Request, svc: AccessService, status_code: int = 200, **extra) -> HTMLResponse:
    return HTMLResponse(env.get_template(name).render(**context(request, svc, **extra)),
                        status_code=status_code, headers=NO_STORE)


def error_html(status_code: int, message: str) -> HTMLResponse:
    body = (f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Error</title></head>"
            f"<body><main><h1>Cannot do that</h1><p role='alert'>{escape(str(message))}</p>"
            f"<p><a href='/incidents'>Back to incidents</a></p></main></body></html>")
    return HTMLResponse(body, status_code=status_code, headers=NO_STORE)
