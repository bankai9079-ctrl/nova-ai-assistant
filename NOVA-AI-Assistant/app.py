import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai

load_dotenv()
app = Flask(__name__)

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
SYSTEM_PROMPT = (
    "You are NOVA, a helpful, clear, and reliable AI assistant. "
    "Answer in the language used by the user. Be honest when uncertain. "
    "Use concise explanations unless the user asks for detail. "
    "For coding requests, provide practical, runnable examples."
)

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

    try:
        client = genai.Client(api_key=api_key)
        result = client.interactions.create(
            model=MODEL,
            input=prompt
        )
        answer = (result.output_text or "").strip()
        if not answer:
            answer = "I couldn't generate a response. Please try again."
        return jsonify({"reply": answer})
    except Exception as exc:
        # Avoid returning secrets or full provider traces to the browser.
        app.logger.exception("Gemini request failed")
        return jsonify({
            "error": "The AI request failed. Check your API key, internet connection, and model access, then try again."
        }), 502

if __name__ == "__main__":
    app.run(debug=True, port=5000)
