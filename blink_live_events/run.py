"""Add-on entry point: map the Home Assistant add-on options to the upstream receiver commands.

Modes:
  listen          normal operation (keeps the Blink push connection open)
  sign_in_start   create the FCM identity, then print Blink's sign-in URL in the add-on log
  sign_in_finish  finish the sign-in with the callback URL, reset the options, then listen
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

OPTIONS = Path("/data/options.json")
DATA_DIR = Path("/data/receiver")
UID = GID = 1000  # user of the upstream image
HA_INTERNAL = "http://homeassistant:8123"
RECEIVER = ["python", "-m", "receiver.blink_live_events", "--data-dir", str(DATA_DIR)]


def log(message: str) -> None:
    print(f"[blink-live-events] {message}", flush=True)


def webhook_url(value: str) -> str:
    """Accept the URL HA shows (internal or external) or a bare webhook id.

    The webhook is local-only, so the receiver must reach HA over the add-on network rather than
    through Cloudflare: only the webhook id is kept from whatever was pasted.
    """
    value = (value or "").strip()
    if not value:
        raise SystemExit("receiver_url est vide : colle l'URL affichée par l'intégration Blink Live Events.")
    path = urlsplit(value).path if "://" in value else f"/api/webhook/{value}"
    if "/api/webhook/" not in path:
        raise SystemExit("receiver_url doit être une URL de webhook Home Assistant (…/api/webhook/…).")
    webhook_id = path.split("/api/webhook/", 1)[1].strip("/")
    if not webhook_id or "/" in webhook_id:
        raise SystemExit("receiver_url ne contient pas d'identifiant de webhook valide.")
    return f"{HA_INTERNAL}/api/webhook/{webhook_id}"


def receiver_env(options: dict) -> dict:
    env = {k: v for k, v in os.environ.items() if k != "SUPERVISOR_TOKEN"}  # the receiver has no use for it
    env["BLINK_LIVE_EVENTS_DATA_DIR"] = str(DATA_DIR)
    env["BLINK_LIVE_EVENTS_HA_WEBHOOK_URL"] = webhook_url(options.get("receiver_url", ""))
    return env


def run(args: list, env: dict, stdin: str | None = None) -> int:
    return subprocess.run(RECEIVER + args, input=stdin, text=True, env=env, check=False,
                          user=UID, group=GID, extra_groups=[]).returncode


def reset_options(options: dict) -> None:
    """Back to normal listening, and forget the single-use callback URL."""
    body = json.dumps({"options": {**options, "mode": "listen", "callback_url": ""}}).encode()
    request = urllib.request.Request(
        "http://supervisor/addons/self/options", data=body, method="POST",
        headers={"Authorization": f"Bearer {os.environ['SUPERVISOR_TOKEN']}", "Content-Type": "application/json"},
    )
    urllib.request.urlopen(request, timeout=10).read()


def main() -> int:
    options = json.loads(OPTIONS.read_text(encoding="utf-8"))
    DATA_DIR.mkdir(exist_ok=True)
    os.chown(DATA_DIR, UID, GID)
    os.chmod(DATA_DIR, 0o700)  # holds the FCM identity and the Blink session
    env = receiver_env(options)
    mode = options.get("mode", "listen")

    if mode == "sign_in_start":
        log("Étape 1/2 : création de l'identité de notification (FCM)…")
        if run(["register-fcm"], env) != 0:
            log("Échec de la création de l'identité FCM : voir les lignes ci-dessus.")
            return 1
        log("Étape 2/2 : ouvre l'URL Blink ci-dessous dans ton navigateur et connecte-toi.")
        log("Copie ensuite l'URL complète de la page finale dans « URL de retour Blink »,")
        log("mets le mode sur sign_in_finish, enregistre, puis redémarre l'add-on.")
        return run(["register-blink", "--start"], env)

    if mode == "sign_in_finish":
        callback = (options.get("callback_url") or "").strip()
        if not callback:
            raise SystemExit("callback_url est vide : colle l'URL de la page finale de la connexion Blink.")
        if run(["register-blink", "--callback-url", "-"], env, stdin=callback + "\n") != 0:
            log("La connexion Blink a échoué (lien expiré ou déjà utilisé ?). Relance sign_in_start.")
            return 1
        reset_options(options)
        log("Blink est connecté. Options remises en mode listen, URL de retour effacée.")

    log("Écoute des notifications Blink en temps réel…")
    os.setgroups([])
    os.setgid(GID)
    os.setuid(UID)
    os.execvpe(RECEIVER[0], RECEIVER + ["listen"], env)
    return 0  # not reached


if __name__ == "__main__":
    sys.exit(main())
