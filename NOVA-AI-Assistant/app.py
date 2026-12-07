import os
import time

from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai

load_dotenv()
app = Flask(__name__)

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
MAX_GEMINI_ATTEMPTS = 3
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}

SYSTEM_PROMPT = (
    "You are NOVA, a helpful, clear, and reliable AI assistant. "
    "Answer in the language used by the user. Be honest when uncertain. "
    "Use concise explanations unless the user asks for detail. "
    "For coding requests, provide practical, runnable examples."
)


def get_provider_status_code(error):
    """Return the HTTP status exposed by google-genai errors, if available."""
    code = getattr(error, "code", None)
    if code is None:
        code = getattr(error, "status_code", None)
    try:
        return int(code)
    except (TypeError, ValueError):
        return None


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/status")
def status():
    return jsonify({
        "configured": bool(os.getenv("GEMINI_API_KEY")),
        "model": MODEL
    })


@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    history = data.get("history") or []

    if not message:
        return jsonify({"error": "Please enter a message."}), 400

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return jsonify({
            "error": "Gemini API key is not configured. Add GEMINI_API_KEY to your .env file."
        }), 503

    # Build a bounded text transcript so the browser can keep chat history locally.
    transcript = []
    for item in history[-12:]:
        role = "User" if item.get("role") == "user" else "NOVA"
        content = str(item.get("content", ""))[:5000]
        if content:
            transcript.append(f"{role}: {content}")

    context = "\n".join(transcript)
    prompt = (
        f"{SYSTEM_PROMPT}\n\n"
        f"Conversation so far:\n{context}\n\n"
        f"User: {message}\nNOVA:"
    )

    client = genai.Client(api_key=api_key)

    # Temporary rate limits and provider outages are retried automatically.
    # Delays are 1.5s and 3s, with a maximum of three total attempts.
    for attempt in range(1, MAX_GEMINI_ATTEMPTS + 1):
        try:
            result = client.interactions.create(
                model=MODEL,
                input=prompt
            )
            answer = (result.output_text or "").strip()
            if not answer:
                answer = "I couldn't generate a response. Please try again."
            return jsonify({"reply": answer})

        except Exception as exc:
            status_code = get_provider_status_code(exc)
            can_retry = (
                status_code in RETRYABLE_STATUS_CODES
                and attempt < MAX_GEMINI_ATTEMPTS
            )

            if can_retry:
                delay = 1.5 * (2 ** (attempt - 1))
                app.logger.warning(
                    "Gemini returned HTTP %s. Retrying attempt %s/%s in %.1f seconds.",
                    status_code, attempt + 1, MAX_GEMINI_ATTEMPTS, delay
                )
                time.sleep(delay)
                continue

            app.logger.exception("Gemini request failed")

            if status_code in RETRYABLE_STATUS_CODES:
                if status_code == 503:
                    error_message = (
                        "Gemini is temporarily overloaded (503). NOVA tried again "
                        "automatically, but the service is still busy. Please wait "
                        "a minute and try again."
                    )
                elif status_code == 429:
                    error_message = (
                        "Gemini rate limit reached (429). Please wait a little "
                        "before sending another message."
                    )
                else:
                    error_message = (
                        f"Gemini is temporarily unavailable (HTTP {status_code}). "
                        "Please try again in a moment."
                    )
                return jsonify({"error": error_message}), 503

            return jsonify({
                "error": (
                    "The AI request failed. Check your API key, internet connection, "
                    "and model access, then try again."
                )
            }), 502

    return jsonify({"error": "NOVA could not get a response. Please try again."}), 503


if __name__ == "__main__":
    app.run(debug=True, port=5000)
