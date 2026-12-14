"""Send email from pb@btscc.co.uk through Microsoft Graph. Replaces Zapier.

Client-credentials flow: an Azure app registration in the BTS tenant with the
Mail.Send *application* permission, so it runs headless on GitHub Actions with
no sign-in.

Env (GitHub Actions secrets; the values never live in a repo):
    GRAPH_TENANT_ID      Directory (tenant) ID
    GRAPH_CLIENT_ID      Application (client) ID
    GRAPH_CLIENT_SECRET  client secret *value* (not the secret ID)
Optional:
    GRAPH_SENDER         mailbox to send from (default pb@btscc.co.uk)

Graph takes HTML or plain text directly, so there is no separate "HTML Zap"
any more: pass html=True (the default) or html=False.

The same file lives in three repos. Keep the copies identical:
    mortgage-market-briefing/src/graph_mail.py  (canonical, has the tests)
    investment-coach/src/graph_mail.py
    mortgagelab-newsletter/scripts/graph_mail.py

Shell use (workflow steps), body on stdin:
    python3 graph_mail.py --subject "..." [--to a@b.c] [--text] < body
Exit 0 sent, 2 not configured, 1 Graph refused or could not be reached.

Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

TOKEN_URL = "https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token"
SENDMAIL_URL = "https://graph.microsoft.com/v1.0/users/{sender}/sendMail"
DEFAULT_SENDER = "pb@btscc.co.uk"
DEFAULT_TO = "pb@btscc.co.uk"
CREDENTIALS = ("GRAPH_TENANT_ID", "GRAPH_CLIENT_ID", "GRAPH_CLIENT_SECRET")


class MailerNotConfigured(RuntimeError):
    """The GRAPH_* credentials are absent or incomplete."""


class MailerError(RuntimeError):
    """Graph refused the token request or the send, or could not be reached."""


def _post(url: str, data: bytes, headers: dict, what: str) -> bytes:
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.read()
    except urllib.error.HTTPError as e:
        # Graph's error text is useful and never contains the secret.
        detail = e.read().decode("utf-8", errors="replace")[:300]
        raise MailerError(f"{what} failed (HTTP {e.code}): {detail}") from e
    except OSError as e:  # URLError, timeouts, DNS
        raise MailerError(f"{what} failed: {e}") from e


def _recipients(to: str) -> list[dict]:
    addrs = [a.strip() for a in to.replace(";", ",").split(",") if a.strip()]
    if not addrs:
        raise ValueError("no recipient address")
    return [{"emailAddress": {"address": a}} for a in addrs]


def send_email(subject: str, body: str, to: str | None = None, *, html: bool = True) -> None:
    """Send one email. Returns on success (Graph answers 202 Accepted).

    ``to`` may hold several addresses separated by commas. Raises
    MailerNotConfigured or MailerError; callers that must not break on a
    failed email should catch both.
    """
    env = {k: os.environ.get(k, "") for k in CREDENTIALS}
    missing = [k for k, v in env.items() if not v]
    if missing:
        raise MailerNotConfigured("Graph mailer not configured, missing: " + ", ".join(missing))
    sender = os.environ.get("GRAPH_SENDER") or DEFAULT_SENDER

    form = urllib.parse.urlencode({
        "grant_type": "client_credentials",
        "client_id": env["GRAPH_CLIENT_ID"],
        "client_secret": env["GRAPH_CLIENT_SECRET"],
        "scope": "https://graph.microsoft.com/.default",
    }).encode("utf-8")
    raw = _post(
        TOKEN_URL.format(tenant=env["GRAPH_TENANT_ID"]),
        form,
        {"Content-Type": "application/x-www-form-urlencoded"},
        "Graph token request",
    )
    try:
        token = json.loads(raw.decode("utf-8")).get("access_token")
    except ValueError:
        token = None
    if not token:
        raise MailerError("Graph token response had no access_token")

    message = {
        "message": {
            "subject": subject,
            "body": {"contentType": "HTML" if html else "Text", "content": body},
            "toRecipients": _recipients(to or DEFAULT_TO),
        },
        "saveToSentItems": True,
    }
    _post(
        SENDMAIL_URL.format(sender=urllib.parse.quote(sender)),
        json.dumps(message).encode("utf-8"),
        {"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        "Graph sendMail",
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Email from pb@btscc.co.uk via Microsoft Graph. Body on stdin.")
    ap.add_argument("--subject", required=True)
    ap.add_argument("--to", default=None, help=f"comma-separated addresses (default {DEFAULT_TO})")
    ap.add_argument("--text", action="store_true", help="send as plain text (default HTML)")
    args = ap.parse_args(argv)
    try:
        send_email(args.subject, sys.stdin.read(), args.to, html=not args.text)
    except MailerNotConfigured as e:
        print(e, file=sys.stderr)
        return 2
    except MailerError as e:
        print(e, file=sys.stderr)
        return 1
    print("Email sent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
