import sys

from llm import LLMError
from rag.pipeline import answer_question

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def ask(question, show_context):
    try:
        result = answer_question(question)
    except (LLMError, RuntimeError) as error:
        print(f"Error: {error}")
        return

    if show_context:
        print("\n--- Context sent to the model ---")
        print(result["context"])
        print("--- End of context ---")

    print(f"\nAnswer: {result['answer']}")
    print("\nSources (retrieved chunks):")
    for source in result["sources"]:
        print(f"  page {source['page']:>2}  similarity {source['score']:.3f}  {source['snippet']}...")

    usage = result["usage"]
    print(
        f"\n[tokens] prompt {usage.get('prompt_tokens', 0)}, "
        f"completion {usage.get('completion_tokens', 0)}"
    )


def main():
    arguments = sys.argv[1:]
    show_context = "--context" in arguments
    words = [argument for argument in arguments if argument != "--context"]

    if words:
        ask(" ".join(words), show_context)
        return

    print("Ask questions about the PDF. Type /quit to stop.")
    while True:
        try:
            question = input("\nQuestion: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        if question == "":
            continue
        if question == "/quit":
            print("Goodbye!")
            break
        ask(question, show_context)


if __name__ == "__main__":
    main()