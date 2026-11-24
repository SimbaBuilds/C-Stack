#!/usr/bin/env python3
"""One-shot OAuth consent flow for {{OAUTH_PROVIDER}}.

Requests the configured scopes and overwrites the refresh_token for the chosen account in the
token store ({{OAUTH_TOKENS_PATH}}). Run it when a refresh token is revoked or a scope is added;
picking a new account in the browser adds that account.

TEMPLATE: replace {{TOKENS}} — see skills/TEMPLATE_TOKENS.md.
Secrets are loaded from env vars at runtime; never hardcode them here:
  {{OAUTH_CLIENT_ID_ENV}}      OAuth client id
  {{OAUTH_CLIENT_SECRET_ENV}}  OAuth client secret
The token file holds live refresh tokens: git-ignore it (or swap the read/write below for a
secret-manager call).
"""

import http.server
import json
import os
import secrets
import socketserver
import subprocess
import sys
import threading
import urllib.parse
import webbrowser
from pathlib import Path


def _curl_post(url: str, form: dict) -> dict:
    body = urllib.parse.urlencode(form)
    out = subprocess.run(
        ["curl", "-sS", "-X", "POST", url,
         "-H", "Content-Type: application/x-www-form-urlencoded", "-d", body],
        capture_output=True, check=True, text=True)
    return json.loads(out.stdout)


def _curl_get(url: str, bearer: str) -> dict:
    out = subprocess.run(
        ["curl", "-sS", url, "-H", f"Authorization: Bearer {bearer}"],
        capture_output=True, check=True, text=True)
    return json.loads(out.stdout)


def _require_env(name: str) -> str:
    val = os.environ.get(name)
    if not val:
        sys.exit(f"ERROR: env var {name} is not set (load it from .env or your secret manager).")
    return val


CLIENT_ID = _require_env("{{OAUTH_CLIENT_ID_ENV}}")
CLIENT_SECRET = _require_env("{{OAUTH_CLIENT_SECRET_ENV}}")

# Resolve the token store from one fixed place (e.g. relative to the repo root) so every skills
# mirror uses the same file. Override with OAUTH_TOKENS_PATH if needed.
TOKENS_PATH = Path(os.environ.get(
    "OAUTH_TOKENS_PATH",
    Path(__file__).resolve().parent.parent / "google-tokens.json",  # {{OAUTH_TOKENS_PATH}}
))

AUTH_URL = "{{OAUTH_AUTH_URL}}"          # provider authorization endpoint
TOKEN_URL = "{{OAUTH_TOKEN_URL}}"        # provider token endpoint
USERINFO_URL = "{{OAUTH_USERINFO_URL}}"  # returns the signed-in account's email

PORT = int("{{OAUTH_REDIRECT_PORT}}")    # redirect URI must be registered on the OAuth client
REDIRECT = f"http://localhost:{PORT}/oauth/callback"

# Request every scope the comms skill needs in ONE consent so email + docs tokens stay in sync.
SCOPES = " ".join([
    "{{OAUTH_SCOPE_USER_EMAIL}}",
    "openid",
    "{{EMAIL_SCOPES}}",       # e.g. read, send, modify
    "{{DOCS_READ_SCOPE}}",    # e.g. read-only files
    # "{{OAUTH_SCOPE_N}}",    # add more (spreadsheets, calendar, ...) as needed
])

state = secrets.token_urlsafe(16)
result: dict = {}


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a, **k): pass

    def do_GET(self):
        qs = urllib.parse.urlparse(self.path).query
        params = dict(urllib.parse.parse_qsl(qs))
        if params.get("state") != state:
            self.send_response(400); self.end_headers(); self.wfile.write(b"bad state"); return
        result["code"] = params.get("code")
        self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers()
        self.wfile.write(b"<h2>Done. You can close this tab.</h2>")


auth_url = AUTH_URL + "?" + urllib.parse.urlencode({
    "client_id": CLIENT_ID, "redirect_uri": REDIRECT, "response_type": "code",
    # access_type/prompt are how one provider guarantees a refresh token; adjust per provider.
    "scope": SCOPES, "access_type": "offline", "prompt": "consent", "state": state,
})

print("Opening browser for consent…")
print(auth_url)
threading.Thread(target=lambda: webbrowser.open(auth_url), daemon=True).start()

with socketserver.TCPServer(("localhost", PORT), Handler) as srv:
    while "code" not in result:
        srv.handle_request()

print("Got code, exchanging for tokens…")
tok = _curl_post(TOKEN_URL, {
    "code": result["code"], "client_id": CLIENT_ID, "client_secret": CLIENT_SECRET,
    "redirect_uri": REDIRECT, "grant_type": "authorization_code",
})
if "refresh_token" not in tok:
    # Don't print the full response: it may contain an access token.
    print("ERROR: no refresh_token in response. Keys returned:", sorted(tok)); sys.exit(1)

ui = _curl_get(USERINFO_URL, tok["access_token"])
email = ui["email"]
print(f"Authorized as: {email}")
print(f"Scope: {tok.get('scope')}")

data = json.loads(TOKENS_PATH.read_text()) if TOKENS_PATH.exists() else {}
entry = data.get(email, {})
entry["refresh_token"] = tok["refresh_token"]
entry["scope"] = tok.get("scope")
data[email] = entry
TOKENS_PATH.write_text(json.dumps(data, indent=2))
print(f"Updated {TOKENS_PATH}")
