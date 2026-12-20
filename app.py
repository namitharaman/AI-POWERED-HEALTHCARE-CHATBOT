import os
import re
import time
from datetime import datetime, timedelta, timezone

from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

from database.db import chat_collection, check_database

load_dotenv()

app = Flask(__name__)

API_KEY = os.getenv("GEMINI_API_KEY")
# Set GEMINI_MODEL in .env to a model available to your API key.
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
MAX_OUTPUT_TOKENS = int(os.getenv("GEMINI_MAX_OUTPUT_TOKENS", "2048"))
HISTORY_LIMIT = 12

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env")

from google.genai import types

client = genai.Client(
    api_key=API_KEY,
    http_options=types.HttpOptions(timeout=20000)
)

# Only letters, digits, underscore and hyphen.
SESSION_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,100}$")

# Temporary Gemini errors worth retrying (overload, rate limit, server errors).
RETRYABLE_CODES = {429, 500, 503, 504}

SYSTEM_INSTRUCTION = """
You are HealthChat, a friendly healthcare information assistant.

Your responsibilities:

1. Understand normal human language.
2. Explain common diseases, symptoms, causes and prevention.
3. Discuss possible explanations for symptoms.
4. Provide general medicine information, uses, side effects
   and precautions.
5. Give general nutrition, fitness and wellness information.
6. Communicate in simple, clear English.
7. Ask relevant follow-up questions when necessary.

IMPORTANT MEDICAL SAFETY RULES:

- Never claim to provide a confirmed medical diagnosis.
- Symptom discussions must describe possible causes, not certainty.
- Never prescribe medicines or provide individualized dosages.
- Do not recommend starting, stopping or changing medication
  without consulting a qualified healthcare professional.
- Explain that medicine information is educational.
- Do not replace a doctor, pharmacist or emergency service.
- If symptoms suggest an emergency, advise immediate medical
  attention. Mention India's emergency number 112 when relevant.
- Be especially cautious with children, pregnancy and severe
  symptoms.
- Do not invent medical facts or website citations.
- If you are uncertain, clearly say so.
- Protect the user's privacy and do not ask for unnecessary
  identifying information.

Use friendly language and organize answers with headings
and bullet points when useful.

At the end of medical answers, remind users that this is
general information and not a substitute for medical care.
"""


def valid_session_id(session_id: str) -> bool:
    return bool(session_id) and bool(SESSION_ID_RE.match(session_id))


def generate_with_retry(contents, config, attempts=3):
    """Call Gemini, retrying temporary errors with a short wait (1s, then 2s)."""
    for attempt in range(attempts):
        try:
            return client.models.generate_content(
                model=MODEL, contents=contents, config=config
            )
        except errors.APIError as e:
            if e.code in RETRYABLE_CODES and attempt < attempts - 1:
                time.sleep(2 ** attempt)
                continue
            raise


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({
        "status": "running",
        "mongodb": check_database()
    })


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}

    message = str(data.get("message", "")).strip()
    session_id = str(data.get("session_id", "")).strip()

    if not message:
        return jsonify({"error": "Please enter a message."}), 400

    if len(message) > 4000:
        return jsonify({
            "error": "Please keep your message under 4000 characters."
        }), 400

    if not valid_session_id(session_id):
        return jsonify({"error": "Invalid chat session."}), 400

    try:
        # Retrieve recent conversation history (oldest -> newest)
        previous_messages = list(
            chat_collection.find({"session_id": session_id})
            .sort("created_at", -1)
            .limit(HISTORY_LIMIT)
        )
        previous_messages.reverse()

        # Gemini expects the conversation to start with a user turn
        while previous_messages and previous_messages[0]["role"] != "user":
            previous_messages.pop(0)

        contents = []
        for item in previous_messages:
            role = "user" if item["role"] == "user" else "model"
            contents.append(
                types.Content(role=role, parts=[types.Part(text=item["content"])])
            )

        # Add the current question
        contents.append(
            types.Content(role="user", parts=[types.Part(text=message)])
        )

        # Ask Gemini (with retry on temporary errors)
        response = generate_with_retry(
            contents,
            types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.3,
                max_output_tokens=MAX_OUTPUT_TOKENS,
            ),
        )

        # response.text can be None if the reply was blocked or empty
        answer = (response.text or "").strip()

        if not answer:
            raise ValueError("Gemini returned an empty or blocked response.")

        # Distinct timestamps keep the user message before the reply.
        now = datetime.now(timezone.utc)

        chat_collection.insert_many([
            {
                "session_id": session_id,
                "role": "user",
                "content": message,
                "created_at": now,
            },
            {
                "session_id": session_id,
                "role": "assistant",
                "content": answer,
                "created_at": now + timedelta(milliseconds=1),
            },
        ])

        return jsonify({
            "reply": answer,
            "session_id": session_id
        })

    except errors.APIError as e:
        app.logger.error("Gemini API error: %s", e)

        if e.code in RETRYABLE_CODES:
            return jsonify({
                "error": "The AI service is busy right now. "
                         "Please try again in a moment."
            }), 503

        return jsonify({
            "error": "The AI service returned an error. "
                     "Please check your API key and model name."
        }), 502

    except Exception as error:
        app.logger.exception("Chat request failed")
        return jsonify({
        "error": str(error)
    }), 500


@app.route("/history/<session_id>")
def history(session_id):
    if not valid_session_id(session_id):
        return jsonify({"error": "Invalid session."}), 400

    try:
        messages = list(
            chat_collection.find(
                {"session_id": session_id},
                {"_id": 0, "role": 1, "content": 1}
            ).sort("created_at", 1).limit(100)
        )
    except Exception:
        app.logger.exception("History request failed")
        return jsonify({"error": "Could not load chat history."}), 500

    return jsonify({"messages": messages})


@app.route("/clear", methods=["POST"])
def clear_history():
    data = request.get_json(silent=True) or {}
    session_id = str(data.get("session_id", "")).strip()

    if not valid_session_id(session_id):
        return jsonify({"error": "Invalid session."}), 400

    try:
        chat_collection.delete_many({"session_id": session_id})
    except Exception:
        app.logger.exception("Clear request failed")
        return jsonify({"error": "Could not clear chat history."}), 500

    return jsonify({"message": "Chat history cleared."})


if __name__ == "__main__":
    # Set FLASK_DEBUG=1 in .env for debug mode. use_reloader=False avoids the
    # harmless WinError 10038 message on Windows.
    debug_mode = os.getenv("FLASK_DEBUG", "0") == "1"
    app.run(debug=debug_mode, use_reloader=False, port=5000)
