import re
import sys

from chatbot import show_history, trimmed
from llm import MODEL, LLMError, assistant_message_for_history, chat
from tools import TOOL_SCHEMAS, run_tool

SYSTEM_PROMPT = """You are a helpful assistant with four tools: search_documents, calculate, get_current_time and get_sensor_reading.

Rules:
- For any question that could be answered by the uploaded document, or that asks what the document says, call search_documents first. Never answer such questions from memory.
- Base document answers only on the excerpts returned, and mention the page numbers, like (page 5). If the excerpts do not contain the answer, say: I don't know based on the document.
- For a follow-up question, write the search query as a complete standalone phrase. Replace words like "it", "that" or "those" with the real topic from the conversation.
- Use calculate for any arithmetic, even simple sums, including numbers you got from the document.
- Use get_current_time for the date and time, and get_sensor_reading for room sensors, once per room.
- If a tool returns an error, read it, then fix the input or explain the problem.
- Never claim to have done something you have no tool for.
- Keep final answers short."""

MAX_STEPS = 6
RESULT_PREVIEW_CHARS = 300


def run_agent(messages, max_steps=MAX_STEPS, temperature=0.2, verbose=True):
    def log(text=""):
        if verbose:
            print(text)

    tools_used = []
    pages = set()

    for step in range(1, max_steps + 1):
        log(f"\n--- Step {step} of {max_steps} ---")
        message, usage = chat(messages, tools=TOOL_SCHEMAS, temperature=temperature)
        log(
            f"  tokens: prompt {usage.get('prompt_tokens', 0)}, "
            f"completion {usage.get('completion_tokens', 0)}"
        )
        messages.append(assistant_message_for_history(message))
        tool_calls = message.get("tool_calls")

        if not tool_calls:
            log("  model: final answer")
            return {
                "answer": message.get("content") or "(no answer)",
                "steps": step,
                "tools_used": tools_used,
                "pages_retrieved": sorted(pages),
                "hit_limit": False,
            }

        if message.get("content"):
            log(f"  model says: {message['content']}")

        for call in tool_calls:
            name = call["function"]["name"]
            arguments = call["function"]["arguments"]
            log(f"  tool:   {name}")
            log(f"  input:  {arguments}")
            result = run_tool(name, arguments)

            shown = result
            if len(result) > RESULT_PREVIEW_CHARS:
                shown = result[:RESULT_PREVIEW_CHARS] + f"... ({len(result)} characters in total)"
            log(f"  result: {shown}")

            if name == "search_documents":
                pages.update(int(number) for number in re.findall(r"\[Page (\d+)\]", result))
            tools_used.append({"step": step, "tool": name, "input": arguments, "result": result})
            messages.append(
                {"role": "tool", "tool_call_id": call["id"], "name": name, "content": result}
            )

    answer = f"I stopped after {max_steps} steps without reaching a final answer."
    log(f"\n!!! Step limit reached ({max_steps}). Stopping.")
    messages.append({"role": "assistant", "content": answer})
    return {
        "answer": answer,
        "steps": max_steps,
        "tools_used": tools_used,
        "pages_retrieved": sorted(pages),
        "hit_limit": True,
    }


def forget_tool_messages(messages, start):
    kept = []
    for message in messages[start:]:
        if message["role"] == "tool":
            continue
        if message["role"] == "assistant" and message.get("tool_calls"):
            continue
        kept.append(message)
    messages[start:] = kept


def converse(messages, question, max_steps=MAX_STEPS, keep_tool_messages=False, verbose=True):
    messages[:] = trimmed(messages)
    checkpoint = len(messages)
    messages.append({"role": "user", "content": question})
    try:
        result = run_agent(messages, max_steps=max_steps, verbose=verbose)
    except LLMError:
        del messages[checkpoint:]
        raise
    if not keep_tool_messages:
        forget_tool_messages(messages, checkpoint)
    return result


def ask(messages, question, max_steps, keep_tools):
    try:
        result = converse(
            messages, question, max_steps=max_steps, keep_tool_messages=keep_tools
        )
    except LLMError as error:
        print(f"Error: {error}")
        return None

    used = ", ".join(item["tool"] for item in result["tools_used"]) or "none"
    pages = ", ".join(str(number) for number in result["pages_retrieved"]) or "none"
    print(f"\nAnswer: {result['answer']}")
    print(f"(steps: {result['steps']}, tools used: {used}, pages retrieved: {pages})")
    return result


def main():
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    max_steps = MAX_STEPS
    keep_tools = False

    if len(sys.argv) > 1:
        ask(messages, " ".join(sys.argv[1:]), max_steps, keep_tools)
        return

    print(f"Agent ready (model: {MODEL}, max steps: {max_steps}).")
    print("Commands: /reset  /history  /steps N  /keep  /quit")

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
        elif text == "/keep":
            keep_tools = not keep_tools
            print(f"Keep tool messages in the history: {'on' if keep_tools else 'off'}")
        elif text.startswith("/steps"):
            try:
                max_steps = int(text.split()[1])
                if max_steps < 1:
                    raise ValueError
                print(f"Max steps set to {max_steps}")
            except (IndexError, ValueError):
                print("Usage: /steps 4   (a whole number, 1 or more)")
        elif text.startswith("/"):
            print("Commands: /reset  /history  /steps N  /keep  /quit")
        else:
            ask(messages, text, max_steps, keep_tools)


if __name__ == "__main__":
    main()