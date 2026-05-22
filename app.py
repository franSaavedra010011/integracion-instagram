import logging
import os
from typing import Any

import requests
from flask import Flask, jsonify, request
from dotenv import load_dotenv


load_dotenv()

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)


VERIFY_TOKEN = os.getenv("META_VERIFY_TOKEN", "change-me")
ACCESS_TOKEN = os.getenv("META_ACCESS_TOKEN", "")
INSTAGRAM_ACCOUNT_ID = os.getenv("INSTAGRAM_ACCOUNT_ID", "")
GRAPH_API_VERSION = os.getenv("GRAPH_API_VERSION", "v20.0")


def send_instagram_message(recipient_igsid: str, text: str) -> dict[str, Any]:
    if not ACCESS_TOKEN:
        raise RuntimeError("META_ACCESS_TOKEN is not configured")

    url = f"https://graph.instagram.com/{GRAPH_API_VERSION}/me/messages"
    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "recipient": {"id": recipient_igsid},
        "message": {"text": text},
    }

    app.logger.info("Sending message to Meta: url=%s payload=%s", url, payload)
    response = requests.post(url, headers=headers, json=payload, timeout=30)

    if not response.ok:
        app.logger.error(
            "Meta send error: status=%s body=%s",
            response.status_code,
            response.text,
        )

    response.raise_for_status()
    return response.json()


def iter_message_events(body: dict[str, Any]) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []

    for entry in body.get("entry", []):
        for messaging_event in entry.get("messaging", []):
            if messaging_event.get("message"):
                events.append(messaging_event)

    return events


@app.get("/webhook")
def verify_webhook():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge or "", 200

    return jsonify({"error": "verification failed"}), 403


@app.post("/webhook")
def receive_webhook():
    body = request.get_json(silent=True) or {}
    app.logger.info("Webhook received: %s", body)

    try:
        events = iter_message_events(body)

        for event in events:
            sender = event.get("sender", {})
            message = event.get("message", {})
            sender_id = sender.get("id")
            text = message.get("text", "")
            is_echo = message.get("is_echo", False)

            app.logger.info(
                "Parsed event: sender_id=%s recipient_id=%s is_echo=%s text=%s",
                sender_id,
                event.get("recipient", {}).get("id"),
                is_echo,
                text,
            )

            if not sender_id or not text:
                continue

            reply_text = f"Recibi tu mensaje: {text}"
            send_instagram_message(sender_id, reply_text)
            app.logger.info("Reply sent to %s", sender_id)

    except requests.HTTPError as exc:
        app.logger.exception("Meta API error: %s", exc)
        return jsonify({"error": "meta_api_error", "detail": str(exc)}), 502
    except Exception as exc:
        app.logger.exception("Unexpected error: %s", exc)
        return jsonify({"error": "internal_error", "detail": str(exc)}), 500

    return jsonify({"status": "ok"}), 200


@app.get("/health")
def health():
    return jsonify({"status": "up"}), 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    app.run(host="0.0.0.0", port=port, debug=True)
