"""Shared page layout and helpers. All output is escaped (XC-05). Laptop-width layout only (D-026).

Styles and the one small script are served from /static so the Content-Security-Policy can forbid
inline code (XC-14).
"""
from html import escape

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, Response
from jinja2 import DictLoader, Environment

from .access.service import AccessService
from .access.web import COOKIE

NO_STORE = {"Cache-Control": "no-store"}
router = APIRouter()

CSS = """body{font-family:system-ui,sans-serif;max-width:64rem;margin:1rem auto;padding:0 1rem;line-height:1.4}
table{border-collapse:collapse;width:100%} th,td{border:1px solid #999;padding:.3rem .5rem;text-align:left;vertical-align:top}
label{display:inline-block;min-width:9rem} fieldset{margin:1rem 0} .note{color:#333}
[role=alert]{border:2px solid #900;padding:.5rem} [role=status]{border:2px solid #060;padding:.5rem}
.sr-only{position:absolute;left:-10000px;width:1px;height:1px;overflow:hidden}
textarea{max-width:100%}
.pre{white-space:pre-wrap}
"""

# Remaining-characters counter. The visible count updates on every key; the screen-reader
# region is told only at a few milestones so it does not announce each keystroke (TL-CR-02).
COUNTER_JS = """(function () {
  function bind(t, c, s) {
    if (!t || !c || !s) { return; }
    var max = t.maxLength, last = null, marks = [100, 50, 10, 0];
    function update() {
      var left = max - t.value.length;
      c.textContent = left + ' characters left';
      if (marks.indexOf(left) > -1 && left !== last) { s.textContent = left + ' characters left'; }
      last = left;
    }
    t.addEventListener('input', update);
    update();
  }
  bind(document.getElementById('text'), document.getElementById('count'), document.getElementById('count-sr'));
  var boxes = document.querySelectorAll('textarea[data-counter]');
  for (var i = 0; i < boxes.length; i++) {
    var id = boxes[i].id;
    bind(boxes[i], document.getElementById('count-' + id), document.getElementById('count-sr-' + id));
  }
})();
"""

_BASE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>{% block title %}{% endblock %} - IncidentFlow</title>
<link rel="stylesheet" href="/static/app.css">
</head>
<body>
<header><nav aria-label="Main"><a href="/incidents">Incidents</a> |
{% if person %}Signed in as {{ person.name }}{% if not person.is_responder %} (read only){% endif %} | <a href="/signin">Account</a>
{% else %}<a href="/signin">Sign in</a>{% endif %}</nav></header>
<main>
{% if notice %}<p role="status">{{ notice }}</p>{% endif %}
{% block body %}{% endblock %}</main>
</body></html>"""

env = Environment(autoescape=True, loader=DictLoader({"base.html": _BASE}))

# Short result messages shown after a change. The page reads only a fixed key from the address,
# never free text, so nothing typed by anyone can be injected through it (IC-CR-02).
NOTICES = {
    "declared": "Incident declared.",
    "severity": "Severity changed.", "severity-same": "No change: the severity was already that.",
    "details": "Details saved.", "details-same": "No change: the details were already that.",
    "status": "Status changed.",
    "claimed": "You are now the lead.",
    "lead": "Lead changed.", "lead-same": "No change: that was already the lead.",
    "posted": "Update posted.",
    "action-created": "Action added.",
    "action-claimed": "You now own this action.",
    "action-owner": "Owner changed.", "action-owner-same": "No change: that was already the owner.",
    "action-status": "Status changed.", "action-status-same": "No change: the status was already that.",
    "action-edited": "Changes saved.", "action-edited-same": "No change to the action.",
    "review-saved": "Review saved.", "review-same": "No change: the review was already like that.",
    "review-completed": "Review marked complete.",
    "review-reopened": "Review reopened for changes.", "review-reopen-same": "No change: the review was not complete.",
}


def template(name: str, body: str):
    """Register a page template that extends the base layout."""
    env.loader.mapping[name] = "{% extends 'base.html' %}" + body
    return name


def context(request: Request, svc: AccessService, **extra) -> dict:
    sid = request.cookies.get(COOKIE)
    return {"person": svc.current_person(sid), "token": svc.issue_token(sid),
            "notice": NOTICES.get(request.query_params.get("done")), **extra}


def render(name: str, request: Request, svc: AccessService, status_code: int = 200, **extra) -> HTMLResponse:
    return HTMLResponse(env.get_template(name).render(**context(request, svc, **extra)),
                        status_code=status_code, headers=NO_STORE)


_DRAFT_LABELS = {"title": "Title", "text": "Update text", "affected_service": "Affected service", "impact": "Impact",
                 "summary": "Summary", "root_cause": "Root cause", "went_well": "What went well",
                 "went_badly": "What went badly"}


def error_html(status_code: int, message: str, draft: dict | None = None, signin: bool = False) -> HTMLResponse:
    """A readable error page. `draft` gives back text the person had typed (XC-13, XC-15)."""
    parts = ["<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Error - IncidentFlow</title>"
             "<link rel='stylesheet' href='/static/app.css'></head><body><main>",
             f"<h1>Cannot do that</h1><p role='alert'>{escape(str(message))}</p>"]
    if signin:
        parts.append("<p><a href='/signin'>Sign in</a> (open it in a new tab to keep the text below)</p>")
    if draft:
        parts.append("<section><h2>Your unsaved text</h2><p>Copy it before you leave this page.</p>")
        for key, value in draft.items():
            label = _DRAFT_LABELS.get(key, key)
            parts.append(f"<p><label for='d-{escape(key)}'>{escape(label)}</label><br>"
                         f"<textarea id='d-{escape(key)}' readonly rows='4' cols='70'>{escape(value)}</textarea></p>")
        parts.append("</section>")
    parts.append("<p><a href='/incidents'>Back to incidents</a></p></main></body></html>")
    return HTMLResponse("".join(parts), status_code=status_code, headers=NO_STORE)


_STATIC_CACHE = {"Cache-Control": "public, max-age=3600"}


@router.get("/static/app.css")
def css():
    return Response(CSS, media_type="text/css", headers=_STATIC_CACHE)


@router.get("/static/counter.js")
def counter_js():
    return Response(COUNTER_JS, media_type="text/javascript", headers=_STATIC_CACHE)
