"""Send data to, and read it back from, an Excel table in OneDrive via a Power Automate flow.

Usage in a notebook:

    import datasharing as ds
    ds.upload("Group 3", {"random_string": "abcdef", "random_int": 42})
    rows = ds.download()  # list of dicts: group, parameter, data, timestamp

See POWER_AUTOMATE_SETUP.md for the flow this talks to.
"""

import json
import re
import sys

# HTTP URL of the Power Automate flow (from its trigger "When a HTTP request is received")
FLOW_URL = "https://default3ff6cfa4e71548dbb8e10867b9f9fb.a3.environment.api.powerplatform.com:443/powerautomate/automations/direct/cu/25/workflows/06f61e30480c4cfc8e4595ee411cb724/triggers/manual/paths/invoke?api-version=1&sp=%2Ftriggers%2Fmanual%2Frun&sv=1.0&sig=igeFy84cGsH1CkpGBxmfrIVcppW8yv6AkLim1VRnF9I"
TOKEN = "demo2026"  # shared token, must match the token in the flow

COLUMNS = ["group", "parameter", "data", "timestamp"]

# Letters, digits, space, _ . - only, so Excel never reads a text as a formula
_SAFE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 _.\-]{0,39}$")


def _post(payload):
    """Send one JSON request to the flow and return its parsed JSON reply."""
    if not FLOW_URL:
        raise ValueError("Set datasharing.FLOW_URL to the flow's HTTP URL first.")
    body = json.dumps({"token": TOKEN, **payload})
    if sys.platform == "emscripten":
        # JupyterLite: the kernel runs in a web worker, where a synchronous request is allowed.
        # text/plain keeps it a "simple" request, so the browser sends no CORS preflight.
        from js import XMLHttpRequest
        req = XMLHttpRequest.new()
        req.open("POST", FLOW_URL, False)
        req.setRequestHeader("Content-Type", "text/plain;charset=utf-8")
        req.send(body)
        if req.status != 200:
            raise RuntimeError(f"HTTP {req.status} from the flow")
        text = req.responseText
    else:
        # Regular Jupyter / Python
        from urllib.request import Request, urlopen
        req = Request(FLOW_URL, data=body.encode("utf-8"), method="POST",
                      headers={"Content-Type": "text/plain;charset=utf-8"})
        with urlopen(req, timeout=60) as r:
            text = r.read().decode("utf-8")
    reply = json.loads(text)
    if not reply.get("ok"):
        raise RuntimeError(f"Flow error: {reply.get('error')}")
    return reply


def upload(group, params):
    """Upload several parameters in one request, one table row each, e.g.
    upload("Group 3", {"random_string": "abcdef", "random_int": 42}).
    The flow adds the timestamp."""
    if not isinstance(group, str) or "?" in group or not _SAFE.match(group):
        raise ValueError("Set GROUP to your group's name first (letters, digits, spaces, _ . - only).")
    rows = []
    for name, value in params.items():
        if isinstance(value, str) and not _SAFE.match(value):
            raise ValueError(f"Text for {name!r} may only use letters, digits, spaces, _ . -")
        if not isinstance(value, (str, int, float)) or isinstance(value, bool):
            raise ValueError(f"{name!r} must be a text or a number")
        rows.append({"group": group, "parameter": str(name), "data": value})
    _post({"action": "upload", "rows": rows})
    for r in rows:
        print(f"Uploaded: {group} | {r['parameter']} = {r['data']}")


def download():
    """Return every row of the Excel table as a list of dicts
    (group, parameter, data, timestamp). Numbers come back as text."""
    rows = _post({"action": "download"})["rows"]
    return [r for r in rows if r.get("group")]  # skip empty rows in the table
