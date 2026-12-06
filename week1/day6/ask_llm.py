import os
import sys

import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
URL = "https://api.groq.com/openai/v1/chat/completions"


def ask(question):
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    body = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": "You are a helpful assistant. Answer briefly."},
            {"role": "user", "content": question},
        ],
    }

    response = requests.post(URL, headers=headers, json=body, timeout=30)

    if response.status_code == 401:
        raise RuntimeError("The API key was rejected. Check GROQ_API_KEY in .env.")
    if response.status_code == 429:
        raise RuntimeError("Rate limit reached. Wait a minute and try again.")
    if response.status_code != 200:
        raise RuntimeError(f"API error {response.status_code}: {response.text[:300]}")

    data = response.json()
    return data["choices"][0]["message"]["content"]


def main():
    if not API_KEY:
        print("No API key found. Copy .env.example to .env and add your key.")
        return

    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
    else:
        question = input("Your question: ").strip()

    if question == "":
        print("Please type a question.")
        return

    try:
        answer = ask(question)
    except requests.exceptions.Timeout:
        print("The request timed out. Try again.")
        return
    except requests.exceptions.RequestException as error:
        print(f"Network problem: {error}")
        return
    except RuntimeError as error:
        print(error)
        return
    except (KeyError, IndexError):
        print("The reply had an unexpected format.")
        return

    print(f"\nModel: {MODEL}")
    print(f"Question: {question}")
    print(f"Answer: {answer}")


if __name__ == "__main__":
    main()