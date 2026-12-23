import sys

from chatbot import show_history, trimmed
from llm import MODEL, LLMError, assistant_message_for_history, chat
from tools import TOOL_SCHEMAS, run_tool

SYSTEM_PROMPT = """You are a helpful assistant with three tools: calculate, get_current_time and get_sensor_reading.

Rules:
- Use a tool whenever the answer depends on arithmetic, the current date or time, or a room's sensor. Never guess numbers.
- Call get_sensor_reading once per room.
- If a tool returns an error, read it, then either fix the input and try again or explain the problem to the user.
- Never claim to have done something you have no tool for.
- Keep final answers short."""

MAX_STEPS = 6


def run_agent(messages, max_steps=MAX_STEPS, temperature=0.2):
    tools_used = []

    for step in range(1, max_steps + 1):
        print(f"\n--- Step {step} of {max_steps} ---")
        message, usage = chat(messages, tools=TOOL_SCHEMAS, temperature=temperature)
        messages.append(assistant_message_for_history(message))
        tool_calls = message.get("tool_calls")

        if not tool_calls:
            print("  model: final answer")
            return {
                "answer": message.get("content") or "(no answer)",
                "steps": step,
                "tools_used": tools_used,
                "hit_limit": False,
            }

        if message.get("content"):
            print(f"  model says: {message['content']}")

        for call in tool_calls:
            name = call["function"]["name"]
            arguments = call["function"]["arguments"]
            print(f"  tool:   {name}")
            print(f"  input:  {arguments}")
            result = run_tool(name, arguments)
            print(f"  result: {result}")
            tools_used.append({"step": step, "tool": name, "input": arguments, "result": result})
            messages.append(
                {"role": "tool", "tool_call_id": call["id"], "name": name, "content": result}
            )

    answer = f"I stopped after {max_steps} steps without reaching a final answer."
    print(f"\n!!! Step limit reached ({max_steps}). Stopping.")
    messages.append({"role": "assistant", "content": answer})
    return {"answer": answer, "steps": max_steps, "tools_used": tools_used, "hit_limit": True}


def ask(messages, question, max_steps):
    messages[:] = trimmed(messages)
    checkpoint = len(messages)
    messages.append({"role": "user", "content": question})
    try:
        result = run_agent(messages, max_steps=max_steps)
    except LLMError as error:
        del messages[checkpoint:]
        print(f"Error: {error}")
        return None

    used = ", ".join(item["tool"] for item in result["tools_used"]) or "none"
    print(f"\nAnswer: {result['answer']}")
    print(f"(steps: {result['steps']}, tools used: {used})")
    return result


def main():
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    max_steps = MAX_STEPS

    if len(sys.argv) > 1:
        ask(messages, " ".join(sys.argv[1:]), max_steps)
        return

    print(f"Agent ready (model: {MODEL}, max steps: {max_steps}).")
    print("Commands: /reset  /history  /steps N  /quit")

    while True:
        try:
            text = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if text == "":
            continue
        if text == "/quit":
            print("Goodbye!")
            break
        if text == "/reset":
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            print("Conversation cleared.")
        elif text == "/history":
            show_history(messages)
        elif text.startswith("/steps"):
            try:
                max_steps = int(text.split()[1])
                if max_steps < 1:
                    raise ValueError
                print(f"Max steps set to {max_steps}")
            except (IndexError, ValueError):
                print("Usage: /steps 4   (a whole number, 1 or more)")
        elif text.startswith("/"):
            print("Commands: /reset  /history  /steps N  /quit")
        else:
            ask(messages, text, max_steps)


if __name__ == "__main__":
    main()