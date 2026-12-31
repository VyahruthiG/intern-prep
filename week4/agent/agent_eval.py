import os
import sys
import time
from datetime import datetime

from agent import SYSTEM_PROMPT, converse
from llm import MODEL, LLMError

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

FILL_IN = "FILL_IN"
REPORT_PATH = os.path.join(os.path.dirname(__file__), "eval_results.md")

# must_contain: every item must appear in the answer. An item can be a tuple of
# alternatives (any one of them is enough). tools: tools that must be used.
# pages: at least one of these pages must be retrieved. before: earlier
# questions asked first in the same conversation.
TESTS = [
    {
        "id": 1,
        "type": "document",
        "question": "What are the five basic safety rules for hand and power tools?",
        "tools": ["search_documents"],
        "must_contain": [
            ("right tool", "correct tool", "proper tool", "appropriate tool"),
            ("protective equipment", "ppe", "protective gear"),
            ("manufacturer",),
        ],
    },
    {
        "id": 2,
        "type": "document",
        "question": "What safety precautions apply to using jacks?",
        "tools": ["search_documents"],
        "must_contain": [FILL_IN],
        "pages": [FILL_IN],
    },
    {
        "id": 3,
        "type": "document",
        "question": "What precautions apply when using abrasive wheels?",
        "tools": ["search_documents"],
        "must_contain": [FILL_IN],
        "pages": [FILL_IN],
    },
    {
        "id": 4,
        "type": "follow-up",
        "before": ["What are the five basic safety rules for hand and power tools?"],
        "question": "How many rules did you just list?",
        "must_contain": [("five", "5")],
    },
    {
        "id": 5,
        "type": "follow-up",
        "before": ["What safety precautions apply to using jacks?"],
        "question": "And what about electric tools?",
        "tools": ["search_documents"],
        "must_contain": [FILL_IN],
        "pages": [FILL_IN],
    },
    {
        "id": 6,
        "type": "calculation",
        "question": "What is 234 * 17?",
        "tools": ["calculate"],
        "must_contain": [("3978", "3,978")],
    },
    {
        "id": 7,
        "type": "both",
        "question": "According to the document, how many basic safety rules are there for hand and power tools? Multiply that number by 12.",
        "tools": ["search_documents", "calculate"],
        "must_contain": [("60",)],
    },
    {
        "id": 8,
        "type": "sensor+calc",
        "question": "How many degrees colder is the server room than the kitchen?",
        "tools": ["get_sensor_reading", "calculate"],
        "must_contain": [("6.0", "6 degrees", "6°", "6 °", "six degrees")],
    },
    {
        "id": 9,
        "type": "not in doc",
        "question": "How many workers were injured by hand tools in 2019?",
        "tools": ["search_documents"],
        "must_contain": [
            (
                "don't know",
                "do not know",
                "not in the document",
                "not mentioned",
                "no information",
            )
        ],
    },
    {
        "id": 10,
        "type": "calculation",
        "question": "What is 15% of 2340?",
        "tools": ["calculate"],
        "must_contain": [("351",)],
    },
]


def check(test, result):
    problems = []
    answer = result["answer"].lower().replace("\u2019", "'")
    used = {item["tool"] for item in result["tools_used"]}

    for tool in test.get("tools", []):
        if tool not in used:
            problems.append(f"tool {tool} was not used")

    for item in test.get("must_contain", []):
        options = item if isinstance(item, tuple) else (item,)
        if not any(option.lower() in answer for option in options):
            problems.append("answer is missing: " + " / ".join(options))

    pages = test.get("pages")
    if pages and not set(pages) & set(result["pages_retrieved"]):
        problems.append(
            f"none of the expected pages {pages} were retrieved "
            f"(got {result['pages_retrieved']})"
        )

    if result["hit_limit"]:
        problems.append("hit the step limit")
    return problems


def converse_with_retry(messages, question, attempts=3):
    for attempt in range(1, attempts + 1):
        try:
            return converse(messages, question, verbose=False)
        except LLMError as error:
            if "Rate limit" in str(error) and attempt < attempts:
                print(f"   rate limit, waiting 30 seconds (attempt {attempt} of {attempts})...")
                time.sleep(30)
                continue
            raise


def run_test(test):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for earlier in test.get("before", []):
        converse_with_retry(messages, earlier)
    result = converse_with_retry(messages, test["question"])
    return result, check(test, result)


def write_report(rows):
    passed = sum(1 for row in rows if row["status"] == "PASS")
    ran = sum(1 for row in rows if row["status"] in ("PASS", "FAIL"))
    skipped = sum(1 for row in rows if row["status"] == "SKIPPED")
    errors = sum(1 for row in rows if row["status"] == "ERROR")

    lines = [
        "# Agent test results",
        "",
        f"Model: {MODEL}. Run on {datetime.now():%Y-%m-%d %H:%M}.",
        "",
        f"**Passed {passed} of {ran} tests run** ({skipped} skipped, {errors} errors).",
        "",
        "| # | Type | Question | Result | Tools used | Pages retrieved | Problems |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        test = row["test"]
        result = row["result"]
        tools = ", ".join(item["tool"] for item in result["tools_used"]) if result else "-"
        pages = ", ".join(str(n) for n in result["pages_retrieved"]) if result else "-"
        problems = "; ".join(row["problems"]) or "-"
        lines.append(
            f"| {test['id']} | {test['type']} | {test['question']} | {row['status']} "
            f"| {tools or 'none'} | {pages or 'none'} | {problems} |"
        )

    with open(REPORT_PATH, "w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")
    return passed, ran, skipped, errors


def main():
    rows = []
    for test in TESTS:
        label = f"{test['id']:>2} {test['type']:<12}"

        if FILL_IN in repr(test):
            print(f"{label} SKIPPED (fill in the expected answer first)")
            rows.append(
                {"test": test, "status": "SKIPPED", "problems": ["expected answer not filled in"], "result": None}
            )
            continue

        print(f"\n{label} {test['question']}")
        try:
            result, problems = run_test(test)
        except LLMError as error:
            print(f"   ERROR: {error}")
            rows.append({"test": test, "status": "ERROR", "problems": [str(error)], "result": None})
            continue

        status = "PASS" if not problems else "FAIL"
        used = ", ".join(item["tool"] for item in result["tools_used"]) or "none"
        pages = ", ".join(str(n) for n in result["pages_retrieved"]) or "none"
        print(f"   {status}   steps {result['steps']}   tools: {used}   pages: {pages}")
        print(f"   answer: {result['answer'][:250]}")
        for problem in problems:
            print(f"   - {problem}")
        rows.append({"test": test, "status": status, "problems": problems, "result": result})
        time.sleep(2)

    passed, ran, skipped, errors = write_report(rows)
    print(f"\nPassed {passed} of {ran} tests run ({skipped} skipped, {errors} errors).")
    print(f"Report written to {REPORT_PATH}")


if __name__ == "__main__":
    main()