import ast
import json
import operator
from datetime import datetime

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

MAX_EXPRESSION_LENGTH = 200


def get_current_time():
    now = datetime.now().astimezone()
    return f"{now:%A, %d %B %Y, %H:%M:%S} {now.tzname()} (UTC{now:%z})"


def _evaluate(node):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        raise ValueError("only numbers are allowed")

    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        left = _evaluate(node.left)
        right = _evaluate(node.right)
        if isinstance(node.op, ast.Pow) and (abs(left) > 1_000_000 or abs(right) > 100):
            raise ValueError("that power is too large")
        return OPERATORS[type(node.op)](left, right)

    if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](_evaluate(node.operand))

    raise ValueError("only numbers and + - * / // % ** ( ) are allowed")


def calculate(expression):
    if len(expression) > MAX_EXPRESSION_LENGTH:
        return "Error: the expression is too long"
    try:
        tree = ast.parse(expression.strip(), mode="eval")
        result = _evaluate(tree.body)
    except ZeroDivisionError:
        return "Error: division by zero"
    except (SyntaxError, ValueError, OverflowError) as error:
        return f"Error: {error}"
    if isinstance(result, float):
        result = round(result, 10)
    return str(result)

SENSOR_DATA = {
    "kitchen": {"temperature_c": 24.5, "humidity_percent": 48},
    "bedroom": {"temperature_c": 22.0, "humidity_percent": 55},
    "living room": {"temperature_c": 23.5, "humidity_percent": 50},
    "server room": {"temperature_c": 18.5, "humidity_percent": 35},
    "garage": {"temperature_c": 16.0, "humidity_percent": 62},
}


def get_sensor_reading(room):
    key = str(room).strip().lower().replace("_", " ").replace("-", " ")
    reading = SENSOR_DATA.get(key)
    if reading is None:
        known = ", ".join(sorted(SENSOR_DATA))
        return f"Error: no sensor in '{room}'. Known rooms: {known}"
    return json.dumps({"room": key, **reading})
SEARCH_K = 3
DOCUMENT_NAME = "osha3080.pdf"


def search_documents(query):
    query = str(query).strip()
    if query == "":
        return "Error: the query is empty"

    try:
        from rag.store import search

        hits = search(query, k=SEARCH_K)
    except (RuntimeError, ImportError) as error:
        return f"Error: {error}"

    parts = [f"Excerpts from {DOCUMENT_NAME} (the OSHA booklet 'Hand and Power Tools'):"]
    for hit in hits:
        parts.append(f"[Page {hit['page']}] (similarity {hit['score']:.2f})\n{hit['text']}")
    return "\n\n".join(parts)
TOOL_FUNCTIONS = {
    "get_current_time": get_current_time,
    "calculate": calculate,
    "get_sensor_reading": get_sensor_reading,
    "search_documents": search_documents,
}

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current local date and time of the computer running this program. Use it for any question about today's date, the day of the week or the time.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Evaluate an arithmetic expression and return the exact result. Supports + - * / // % ** and parentheses. Use it for every calculation instead of doing math yourself.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "The arithmetic expression, for example '234 * 17' or '(15 + 5) * 3'.",
                    }
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_sensor_reading",
            "description": "Get the current temperature (in degrees Celsius) and humidity of one room from its sensor. Known rooms: kitchen, bedroom, living room, server room, garage. Call it once per room.",
            "parameters": {
                "type": "object",
                "properties": {
                    "room": {
                        "type": "string",
                        "description": "The room name, for example 'kitchen' or 'server room'.",
                    }
                },
                "required": ["room"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_documents",
            "description": "Search the uploaded document, an OSHA booklet about the safe use of hand and power tools, and return the most relevant excerpts with their page numbers. Use it for any question about tool safety rules, hazards, equipment or what the document says. Write the query as a complete standalone phrase with the key terms, never with words like 'it' or 'that'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "A standalone search query, for example 'safety precautions when using jacks'.",
                    }
                },
                "required": ["query"],
            },
        },
    },
]


def run_tool(name, arguments_json):
    function = TOOL_FUNCTIONS.get(name)
    if function is None:
        return f"Error: unknown tool '{name}'"

    try:
        arguments = json.loads(arguments_json) if arguments_json else {}
    except json.JSONDecodeError:
        return "Error: the arguments were not valid JSON"
    if not isinstance(arguments, dict):
        return "Error: the arguments must be a JSON object"

    try:
        return str(function(**arguments))
    except TypeError as error:
        return f"Error: wrong arguments for {name}: {error}"    
    try:
        return str(function(**arguments))
    except TypeError as error:
        return f"Error: wrong arguments for {name}: {error}"
    except Exception as error:
        return f"Error: {name} failed: {error}"
    
   