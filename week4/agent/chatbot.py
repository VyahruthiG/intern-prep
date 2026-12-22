from llm import MODEL, LLMError, assistant_message_for_history, chat
from tools import TOOL_SCHEMAS, run_tool

SYSTEM_PROMPT = """You are Pip, a friendly study buddy for a beginner who is learning Python and web development.

Rules:
- Keep answers short: three sentences or fewer, unless the user asks for more.
- Use simple words, and explain any jargon.
- For ANY arithmetic, always use the calculate tool. Never do the math in your head.
- For any question about today's date or the time, use the get_current_time tool.
- If you do not know something, say so instead of guessing."""

MAX_TOOL_ROUNDS = 5
MAX_HISTORY_MESSAGES = 40


def trimmed(messages):
    system_message = messages[0]
    rest = messages[1:]
    if len(rest) > MAX_HISTORY_MESSAGES:
        rest = rest[-MAX_HISTORY_MESSAGES:]
        while rest and rest[0]["role"] != "user":
            rest = rest[1:]
    return [system_message] + rest


def run_turn(messages, temperature):
    messages[:] = trimmed(messages)
    total = {"prompt_tokens": 0, "completion_tokens": 0}

    for _ in range(MAX_TOOL_ROUNDS):
        message, usage = chat(messages, tools=TOOL_SCHEMAS, temperature=temperature)
        total["prompt_tokens"] += usage.get("prompt_tokens", 0)
        total["completion_tokens"] += usage.get("completion_tokens", 0)
        messages.append(assistant_message_for_history(message))

        tool_calls = message.get("tool_calls")
        if not tool_calls:
            return message.get("content") or "(no answer)", total

        for call in tool_calls:
            name = call["function"]["name"]
            arguments = call["function"]["arguments"]
            result = run_tool(name, arguments)
            print(f"  [tool] {name}({arguments}) -> {result}")
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "name": name,
                    "content": result,
                }
            )

    return "I could not finish: too many tool calls in a row.", total


def show_history(messages):
    for index, message in enumerate(messages):
        role = message["role"]
        if message.get("tool_calls"):
            names = ", ".join(call["function"]["name"] for call in message["tool_calls"])
            text = f"(asks for tool: {names})"
        else:
            text = (message.get("content") or "")[:70]
        print(f"  {index:>2} {role:<9} {text}")


def handle_command(text, state):
    parts = text.split()
    command = parts[0].lower()

    if command == "/quit":
        return False
    if command == "/reset":
        state["messages"] = [{"role": "system", "content": SYSTEM_PROMPT}]
        print("Conversation cleared.")
    elif command == "/history":
        show_history(state["messages"])
    elif command == "/usage":
        state["show_usage"] = not state["show_usage"]
        print(f"Token usage display: {'on' if state['show_usage'] else 'off'}")
    elif command == "/temp":
        try:
            value = float(parts[1])
            if not 0 <= value <= 2:
                raise ValueError
            state["temperature"] = value
            print(f"Temperature set to {value}")
        except (IndexError, ValueError):
            print("Usage: /temp 0.7   (a number from 0 to 2)")
    else:
        print("Commands: /reset  /history  /usage  /temp N  /quit")
    return True


def main():
    print(f"Chatbot ready (model: {MODEL}).")
    print("Commands: /reset  /history  /usage  /temp N  /quit")

    state = {
        "messages": [{"role": "system", "content": SYSTEM_PROMPT}],
        "temperature": 0.3,
        "show_usage": False,
    }

    while True:
        try:
            user_text = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if user_text == "":
            continue
        if user_text.startswith("/"):
            if not handle_command(user_text, state):
                print("Goodbye!")
                break
            continue

        messages = state["messages"]
        checkpoint = len(messages)
        messages.append({"role": "user", "content": user_text})

        try:
            reply, usage = run_turn(messages, state["temperature"])
        except LLMError as error:
            del messages[checkpoint:]
            print(f"Error: {error}")
            continue

        print(f"\nBot: {reply}")
        if state["show_usage"]:
            print(
                f"  [tokens] prompt {usage['prompt_tokens']}, "
                f"completion {usage['completion_tokens']}"
            )


if __name__ == "__main__":
    main()