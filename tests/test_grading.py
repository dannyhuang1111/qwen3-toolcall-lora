import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "eval")]

import make_data  # noqa: E402
from harness import grade_single, numbers_in  # noqa: E402
from tools import check_args, parse_output, safe_eval, validate_call  # noqa: E402


def render_call(name, args):
    return f'<think>\n\n</think>\n\n<tool_call>\n{json.dumps({"name": name, "arguments": args})}\n</tool_call>'


def test_parse_and_validate():
    p = parse_output(render_call("search_jobs", {"query": "AI intern", "location": "Seoul"}))
    assert p["format_ok"] and p["calls"][0]["name"] == "search_jobs"
    assert validate_call(p["calls"][0]) == []
    bad = parse_output("<tool_call>\n{not json}\n</tool_call>")
    assert not bad["format_ok"] and bad["calls"] == []
    assert validate_call({"name": "search_jobs", "arguments": {"query": "x"}})  # location missing
    assert validate_call({"name": "query_database", "arguments": {"table": "sales", "filters": {"area": "APAC"}}})
    assert validate_call({"name": "send_email", "arguments": {}})


def test_safe_eval_rejects_code():
    assert safe_eval("(3 + 4) * 2") == 14
    assert safe_eval("sqrt(16)") == 4
    for evil in ["__import__('os')", "open('x')", "2 ** 10000"]:
        try:
            safe_eval(evil)
            raise AssertionError(evil)
        except ValueError:
            pass
        except SyntaxError:
            pass


def test_check_args_rules():
    assert check_args({"expression": "240*15/100"}, {"expression": {"numeric": 36}}) == []
    assert check_args({"expression": "0.15*240"}, {"expression": {"numeric": 36}}) == []
    assert check_args({"query": "NLP Research Intern"}, {"query": {"groups": [["nlp"]]}}) == []
    assert check_args({"location": "香港"}, {"location": {"equals_any": ["Hong Kong", "香港"]}}) == []
    assert check_args({"filters": {"region": "APAC"}}, {"filters": {"filters": {"region": "EMEA"}}})


def test_reference_answers_score_perfectly():
    """Every generated single-step reference passes its own grading spec."""
    r = random.Random(0)
    for pool in ("train", "test"):
        P = make_data.POOLS[pool]
        for g in make_data.GEN_SINGLE + make_data.GEN_ARGS:
            for held in (False, True):
                for _ in range(30):
                    _, exp = g(r, P, held)
                    out = parse_output(render_call(exp["tool"], exp["args"]))
                    grade = grade_single(out, {"tool": exp["tool"], "spec": exp["spec"]})
                    assert grade["success"], (exp, grade)


def test_no_tool_grading_and_numbers():
    g = grade_single(parse_output("<think>\n\n</think>\n\nWhich city?"), {"tool": None})
    assert g["success"] and g["pred_tool"] is None
    assert numbers_in("total is 1,234.5 and 7%") == [1234.5, 7.0]
