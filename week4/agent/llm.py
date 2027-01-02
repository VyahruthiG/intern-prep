import os

import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
URL = "https://api.groq.com/openai/v1/chat/completions"


class LLMError(Exception):
    def __init__(self, message, status_code=502):
        super().__init__(message)
        self.status_code = status_code


def chat(messages, tools=None, temperature=0.3):
    if not API_KEY:
        raise LLMError("No API key found. Copy .env.example to .env and add your key.", 500)

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    body = {
        "model": MODEL,
        "messages": messages,
        "temperature": temperature,
    }
    if tools:
        body["tools"] = tools
        body["tool_choice"] = "auto"

    try:
        response = requests.post(URL, headers=headers, json=body, timeout=60)
    except requests.exceptions.Timeout:
        raise LLMError("The request timed out. Try again.")
    except requests.exceptions.RequestException as error:
        raise LLMError(f"Network problem: {error}")

    if response.status_code == 401:
        raise LLMError("The API key was rejected. Check GROQ_API_KEY in .env.", 500)
    if response.status_code == 429:
        raise LLMError("Rate limit reached. Wait a minute and try again.", 429)
    if response.status_code != 200:
        raise LLMError(f"API error {response.status_code}: {response.text[:300]}")

    data = response.json()
    try:
        message = data["choices"][0]["message"]
    except (KeyError, IndexError):
        raise LLMError("The reply had an unexpected format.")
    return message, data.get("usage", {})


def assistant_message_for_history(message):
    cleaned = {"role": "assistant"}
    if message.get("content"):
        cleaned["content"] = message["content"]
    if message.get("tool_calls"):
        cleaned["tool_calls"] = message["tool_calls"]
    if "content" not in cleaned and "tool_calls" not in cleaned:
        cleaned["content"] = ""
    return cleaned