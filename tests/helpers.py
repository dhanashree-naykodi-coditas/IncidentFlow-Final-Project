"""Small helpers shared by test modules (a uniquely named module; `conftest` names clash across folders)."""
import re


def csrf_token(client):
    m = re.search(r'name="csrf_token" value="([^"]+)"', client.get("/signin").text)
    return m.group(1) if m else None
