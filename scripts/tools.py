"""Single source of truth for tool definitions, system prompt, validation and grading.

Imported by the data generator, the evaluation harness and the tests, so training
and evaluation always see byte-identical tool schemas and system prompt.
"""

import ast
import json
import math
import operator
import re

import jsonschema

SYSTEM_PROMPT = (
    "You are a helpful assistant with access to tools. Call a tool only when it is "
    "needed to answer. Use calculate for any numerical computation. If a required "
    "argument is missing or ambiguous, ask the user a clarifying question instead of "
    "guessing. Never invent tool results."
)

TABLES = {
    "sales": ["region", "quarter", "year", "product"],
    "employees": ["department", "location", "title"],
    "products": ["category", "in_stock"],
    "orders": ["status", "customer_id", "month"],
}

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Search the public web for current or external information.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search keywords."},
                    "num_results": {"type": "integer", "minimum": 1, "maximum": 10,
                                    "description": "Number of results, default 5."},
                },
                "required": ["query"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a local text file and return its contents.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string", "description": "File path."}},
                "required": ["path"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_jobs",
            "description": "Search job and internship listings.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Job title or keywords."},
                    "location": {"type": "string", "description": "City or country."},
                    "job_type": {"type": "string",
                                 "enum": ["internship", "full_time", "part_time", "contract"]},
                },
                "required": ["query", "location"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "query_database",
            "description": (
                "Query the company database. Tables and filterable columns: "
                + "; ".join(f"{t}({', '.join(c)})" for t, c in TABLES.items()) + "."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "table": {"type": "string", "enum": list(TABLES)},
                    "filters": {"type": "object",
                                "additionalProperties": {"type": ["string", "number", "boolean"]},
                                "description": "Column -> value equality filters."},
                    "limit": {"type": "integer", "minimum": 1, "maximum": 100},
                },
                "required": ["table"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": ("Evaluate an arithmetic expression. Supports + - * / ** % "
                            "parentheses and sqrt(), abs(), round()."),
            "parameters": {
                "type": "object",
                "properties": {"expression": {"type": "string"}},
                "required": ["expression"],
                "additionalProperties": False,
            },
        },
    },
]

TOOL_NAMES = [t["function"]["name"] for t in TOOLS]
SCHEMAS = {t["function"]["name"]: t["function"]["parameters"] for t in TOOLS}


# ---------------------------------------------------------------- safe calculator
_BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod}
_FUN = {"sqrt": math.sqrt, "abs": abs, "round": round}


def safe_eval(expr: str) -> float:
    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in _BIN:
            l, r = ev(n.left), ev(n.right)
            if isinstance(n.op, ast.Pow) and abs(r) > 100:
                raise ValueError("exponent too large")
            return _BIN[type(n.op)](l, r)
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            v = ev(n.operand)
            return -v if isinstance(n.op, ast.USub) else v
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                and n.func.id in _FUN and not n.keywords):
            return _FUN[n.func.id](*[ev(a) for a in n.args])
        raise ValueError(f"unsupported syntax: {ast.dump(n)[:40]}")
    return float(ev(ast.parse(expr.strip(), mode="eval")))


# ---------------------------------------------------------------- output parsing
TOOL_CALL_RE = re.compile(r"<tool_call>\s*(.*?)\s*</tool_call>", re.S)


def strip_think(text: str) -> str:
    return re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()


def parse_output(text: str):
    """Parse a raw Qwen3 completion.

    Returns dict(calls=[{name, arguments}], content=str, format_ok=bool, errors=[...]).
    format_ok is False when a <tool_call> block is present but is not valid JSON
    with a name and an object of arguments.
    """
    text = strip_think(text)
    calls, errors = [], []
    for raw in TOOL_CALL_RE.findall(text):
        try:
            obj = json.loads(raw)
            args = obj.get("arguments", {})
            if isinstance(args, str):
                args = json.loads(args)
            if not isinstance(obj.get("name"), str) or not isinstance(args, dict):
                raise ValueError("missing name or arguments object")
            calls.append({"name": obj["name"], "arguments": args})
        except Exception as e:  # noqa: BLE001
            errors.append(f"bad tool_call json: {e}")
    if "<tool_call>" in text and not TOOL_CALL_RE.search(text):
        errors.append("unterminated <tool_call>")
    content = TOOL_CALL_RE.sub("", text).replace("<tool_call>", "").strip()
    return {"calls": calls, "content": content, "format_ok": not errors, "errors": errors}


def validate_call(call) -> list:
    """Schema-level problems for one parsed call ([] means valid)."""
    name = call["name"]
    if name not in SCHEMAS:
        return [f"unknown tool '{name}'"]
    errs = [e.message for e in jsonschema.Draft202012Validator(SCHEMAS[name])
            .iter_errors(call["arguments"])]
    if name == "query_database" and not errs:
        cols = TABLES[call["arguments"]["table"]]
        bad = [k for k in call["arguments"].get("filters", {}) if k not in cols]
        if bad:
            errs.append(f"unknown column(s) {bad} for table {call['arguments']['table']}")
    if name == "calculate" and not errs:
        try:
            safe_eval(call["arguments"]["expression"])
        except Exception as e:  # noqa: BLE001
            errs.append(f"expression not evaluable: {e}")
    return errs


# ---------------------------------------------------------------- argument grading
def _norm(s) -> str:
    return re.sub(r"\s+", " ", str(s)).strip().strip("'\"").casefold()


def check_args(args: dict, spec: dict) -> list:
    """Compare model arguments to a per-case spec. Returns a list of mismatches.

    Spec keys are argument names; values are one of
      {"equals_any": [...]}             normalized string equality with any option
      {"groups": [[tok, ...], ...]}     some group whose tokens all appear (substring)
      {"numeric": x}                    safe_eval(arg) == x (rel 1e-6)
      {"int": n}                        integer equality
      {"filters": {col: value}}         every expected filter present and equal
      {"absent": true}                  argument must not be given
    """
    bad = []
    for key, rule in spec.items():
        val = args.get(key)
        if rule.get("absent"):
            if key in args:
                bad.append(f"{key} should be absent")
            continue
        if val is None:
            bad.append(f"{key} missing")
            continue
        if "equals_any" in rule:
            if _norm(val) not in {_norm(o) for o in rule["equals_any"]}:
                bad.append(f"{key}={val!r} not in {rule['equals_any']}")
        elif "groups" in rule:
            v = _norm(val)
            if not any(all(_norm(t) in v for t in g) for g in rule["groups"]):
                bad.append(f"{key}={val!r} lacks {rule['groups']}")
        elif "numeric" in rule:
            try:
                got = safe_eval(str(val))
                if not math.isclose(got, rule["numeric"], rel_tol=1e-6, abs_tol=1e-9):
                    bad.append(f"{key} evaluates to {got}, want {rule['numeric']}")
            except Exception as e:  # noqa: BLE001
                bad.append(f"{key} not evaluable: {e}")
        elif "int" in rule:
            if val != rule["int"]:
                bad.append(f"{key}={val!r} want {rule['int']}")
        elif "filters" in rule:
            if not isinstance(val, dict):
                bad.append(f"{key} not an object")
                continue
            for col, want in rule["filters"].items():
                got = val.get(col)
                if got is None or _norm(got) != _norm(want):
                    bad.append(f"filter {col}={got!r} want {want!r}")
            for col in rule.get("forbid", []):
                if col in val:
                    bad.append(f"filter {col} should be absent")
    return bad
