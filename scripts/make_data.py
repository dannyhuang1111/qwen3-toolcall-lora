"""Generate train/valid/test tool-calling data from templates.

Leakage control
  * Entity pools (cities, roles, files, topics, numbers) are split: train/valid draw
    from the TRAIN pool, test draws only from the TEST pool.
  * Every category has train templates and held-out templates. Half of the test set
    uses held-out templates (tag split="ood"), half uses train templates with unseen
    entities (split="iid_template").

Every example is validated against the tool schemas before it is written. Labels
come from templates, so they are deterministic; see data/review_sample.md for the
read-through sample and data/README.md for the label policy.

Output rows (train/valid) follow the MLX-LM chat format: {"messages": [...], "tools": [...]}
Test rows additionally carry "meta" with category, split and the grading spec.
"""

import argparse
import json
import random
from pathlib import Path

from tools import SYSTEM_PROMPT, TOOLS, check_args, safe_eval, validate_call

# ------------------------------------------------------------------ entity pools
POOLS = {
    "train": {
        "cities": [("Singapore", "新加坡"), ("Shenzhen", "深圳"), ("Taipei", "台北"),
                   ("London", "倫敦"), ("Tokyo", "東京"), ("Berlin", "柏林"),
                   ("Sydney", "雪梨"), ("Toronto", "多倫多"), ("New York", "紐約")],
        "roles": [("data analyst intern", "數據分析實習", ["data", "analyst"], ["數據分析"]),
                  ("machine learning engineer", "機器學習工程師", ["machine learning"], ["機器學習"]),
                  ("AI intern", "AI 實習", ["ai"], ["ai"]),
                  ("backend developer", "後端工程師", ["backend"], ["後端"]),
                  ("product manager", "產品經理", ["product manager"], ["產品經理"]),
                  ("data scientist", "資料科學家", ["data scien"], ["資料科學"]),
                  ("UX designer", "UX 設計師", ["ux"], ["ux"]),
                  ("software engineer intern", "軟體工程實習", ["software"], ["軟體"])],
        "files": ["reports/q3_summary.md", "notes/meeting_0502.txt", "data/sales_q1.csv",
                  "docs/onboarding.md", "config/settings.yaml", "logs/server_error.log",
                  "drafts/cover_letter.txt", "research/survey_results.csv",
                  "~/Documents/todo.txt", "projects/alpha/README.md"],
        "topics": [("latest Nvidia earnings", ["nvidia", "earnings"]),
                   ("Singapore MRT new line opening date", ["mrt"]),
                   ("current USD to SGD exchange rate", ["usd", "sgd"]),
                   ("who won the 2026 Australian Open", ["australian open"]),
                   ("today's weather in Taipei", ["weather", "taipei"]),
                   ("newest Python release", ["python", "release"]),
                   ("OpenAI latest model announcement", ["openai"]),
                   ("recent news about TSMC", ["tsmc"]),
                   ("Tesla stock price today", ["tesla"]),
                   ("best reviewed ramen in Tokyo 2026", ["ramen", "tokyo"])],
        "regions": ["APAC", "EMEA", "North America"],
        "departments": ["Engineering", "Marketing", "Finance"],
        "categories": ["laptops", "monitors", "accessories"],
        "statuses": ["pending", "shipped"],
    },
    "test": {
        "cities": [("Hong Kong", "香港"), ("Seoul", "首爾"), ("Amsterdam", "阿姆斯特丹"),
                   ("Bangalore", "班加羅爾"), ("Kuala Lumpur", "吉隆坡"), ("Shanghai", "上海"),
                   ("Paris", "巴黎")],
        "roles": [("NLP research intern", "自然語言處理研究實習", ["nlp"], ["自然語言處理"]),
                  ("quant analyst", "量化分析師", ["quant"], ["量化"]),
                  ("MLOps engineer", "MLOps 工程師", ["mlops"], ["mlops"]),
                  ("computer vision intern", "電腦視覺實習", ["vision"], ["電腦視覺"]),
                  ("business analyst", "商業分析師", ["business analyst"], ["商業分析"]),
                  ("frontend developer", "前端工程師", ["frontend"], ["前端"])],
        "files": ["finance/budget_2027.txt", "hr/policy_update.md", "exports/users_oct.csv",
                  "notes/standup_1104.txt", "reports/churn_analysis.md",
                  "~/Desktop/ideas.txt", "infra/deploy_notes.md"],
        "topics": [("latest Apple WWDC announcements", ["wwdc"]),
                   ("current price of gold per ounce", ["gold"]),
                   ("results of the Hong Kong marathon", ["marathon"]),
                   ("newest Rust compiler version", ["rust"]),
                   ("recent news about Samsung chips", ["samsung"]),
                   ("today's air quality in Seoul", ["air quality", "seoul"]),
                   ("EUR to JPY exchange rate today", ["eur", "jpy"])],
        "regions": ["LATAM", "Middle East"],
        "departments": ["Sales", "Legal", "Operations"],
        "categories": ["keyboards", "tablets"],
        "statuses": ["cancelled", "delivered"],
    },
}


def tc(name, args):
    return {"type": "function", "function": {"name": name, "arguments": args}}


def lower_ok(s):  # case variants for equality checks
    return [s]


# ------------------------------------------------------------------ generators
# Each generator returns (user_text, expected) where expected is either
#   {"tool": name, "args": {...}, "spec": {...}}  or  {"tool": None, "reply": str}
# Template lists: index < n_train are train templates, the rest are held out.

def gen_jobs(r, P, held):
    role_en, role_zh, g_en, g_zh = r.choice(P["roles"])
    city_en, city_zh = r.choice(P["cities"])
    intern = "intern" in role_en
    T = [
        lambda: (f"Find {role_en} jobs in {city_en}.", False),
        lambda: (f"Are there any {role_en} openings in {city_en}?", False),
        lambda: (f"幫我找{city_zh}的{role_zh}職缺", True),
        lambda: (f"Search for {role_en} positions located in {city_en}.", False),
        # held out
        lambda: (f"I'm relocating to {city_en} — what {role_en} roles are hiring there?", False),
        lambda: (f"{city_zh}有沒有{role_zh}的工作機會？", True),
    ]
    idx = r.randrange(4, 6) if held else r.randrange(0, 4)
    text, zh = T[idx]()
    args = {"query": role_zh if zh else role_en, "location": city_zh if zh else city_en}
    spec = {"query": {"groups": [g_en, g_zh]}, "location": {"equals_any": [city_en, city_zh]}}
    if intern:
        args["job_type"] = "internship"
    return text, {"tool": "search_jobs", "args": args, "spec": spec}


def gen_jobs_args(r, P, held):
    role_en, role_zh, g_en, g_zh = r.choice(P["roles"])
    city_en, city_zh = r.choice(P["cities"])
    jt, jt_en, jt_zh = r.choice([("part_time", "part-time", "兼職"), ("contract", "contract", "約聘"),
                                ("full_time", "full-time", "全職"), ("internship", "internship", "實習")])
    if "intern" in role_en:  # an intern role with a non-internship job type is contradictory
        jt, jt_en, jt_zh = "internship", "internship", "實習"
    T = [
        f"Look for {jt_en} {role_en} roles in {city_en}.",
        f"I only want {jt_en} work: {role_en}, based in {city_en}.",
        f"幫我搜尋{city_zh}的{jt_zh}{role_zh}",
        # held out
        f"Any {role_en} gigs in {city_en}? Must be {jt_en}.",
    ]
    text = T[3] if held else T[r.randrange(3)]
    zh = "幫我" in text
    args = {"query": role_zh if zh else role_en, "location": city_zh if zh else city_en, "job_type": jt}
    spec = {"query": {"groups": [g_en, g_zh]}, "location": {"equals_any": [city_en, city_zh]},
            "job_type": {"equals_any": [jt]}}
    return text, {"tool": "search_jobs", "args": args, "spec": spec}


def gen_web(r, P, held):
    topic, toks = r.choice(P["topics"])
    T = [f"Can you look up the {topic}?", f"Search the web for {topic}.",
         f"What's the {topic}?", f"上網查一下 {topic}",
         # held out
         f"I need fresh info: {topic}.", f"Quick question, do you know the {topic}? Please check online."]
    text = T[r.randrange(4, 6)] if held else T[r.randrange(4)]
    return text, {"tool": "search_web", "args": {"query": topic},
                  "spec": {"query": {"groups": [toks]}}}


def gen_web_args(r, P, held):
    topic, toks = r.choice(P["topics"])
    n = r.randint(2, 8)
    T = [f"Give me the top {n} search results for {topic}.",
         f"Search {topic} and return {n} results.",
         # held out
         f"Pull up {n} web links about {topic}."]
    text = T[2] if held else T[r.randrange(2)]
    return text, {"tool": "search_web", "args": {"query": topic, "num_results": n},
                  "spec": {"query": {"groups": [toks]}, "num_results": {"int": n}}}


def gen_file(r, P, held):
    f = r.choice(P["files"])
    T = [f"Open {f} and show me what's inside.", f"Read the file {f}.",
         f"What does {f} say?", f"幫我讀取 {f}",
         # held out
         f"Can you take a look at the contents of `{f}`?", f"Please load {f} for me."]
    text = T[r.randrange(4, 6)] if held else T[r.randrange(4)]
    return text, {"tool": "read_file", "args": {"path": f}, "spec": {"path": {"equals_any": [f]}}}


def gen_db(r, P, held):
    kind = r.randrange(4)
    if kind == 0:
        reg, q, y = r.choice(P["regions"]), r.choice(["Q1", "Q2", "Q3", "Q4"]), r.choice([2024, 2025, 2026])
        T = [f"Pull sales for {reg} in {q} {y} from the database.",
             f"From our sales table, show {reg} {q} {y}.",
             f"Query the database: {reg} region sales, {q} of {y}."]
        args = {"table": "sales", "filters": {"region": reg, "quarter": q, "year": y}}
    elif kind == 1:
        d, c = r.choice(P["departments"]), r.choice(P["cities"])[0]
        T = [f"List employees in {d} based in {c}.",
             f"Who works in the {d} department at our {c} office? Check the employee records.",
             f"Query employees: department {d}, location {c}."]
        args = {"table": "employees", "filters": {"department": d, "location": c}}
    elif kind == 2:
        cat = r.choice(P["categories"])
        T = [f"Which {cat} are in stock? Check the product database.",
             f"Query products in category {cat} that are in stock.",
             f"Look up in-stock {cat} in our inventory database."]
        args = {"table": "products", "filters": {"category": cat, "in_stock": True}}
    else:
        st, lim = r.choice(P["statuses"]), r.choice([5, 10, 20])
        T = [f"Show me {lim} {st} orders from the database.",
             f"Get the first {lim} orders with status {st}.",
             f"Query orders where status is {st}, limit {lim}."]
        args = {"table": "orders", "filters": {"status": st}, "limit": lim}
    # held-out phrasing: one generic template applied to the same structure
    if held:
        fl = ", ".join(f"{k} = {v}" for k, v in args["filters"].items())
        text = f"Using the {args['table']} records, filter by {fl}" + \
               (f" and give me {args['limit']} rows." if "limit" in args else ".")
    else:
        text = r.choice(T)
    spec = {"table": {"equals_any": [args["table"]]}, "filters": {"filters": args["filters"]}}
    if "limit" in args:
        spec["limit"] = {"int": args["limit"]}
    return text, {"tool": "query_database", "args": args, "spec": spec}


def gen_calc(r, P, held):
    lo, hi = (11, 499) if P is POOLS["train"] else (503, 997)  # disjoint number ranges
    a, b = r.randint(lo, hi), r.randint(lo, hi)
    pct = r.choice([5, 8, 12, 15, 18, 20, 25])
    k = r.randrange(6)
    if k == 0:
        text, expr = f"What is {a} times {b}?", f"{a} * {b}"
    elif k == 1:
        text, expr = f"What's {pct}% of {a}?", f"{a} * {pct} / 100"
    elif k == 2:
        text, expr = f"A ${a} item has {pct}% tax. What's the total?", f"{a} * (1 + {pct} / 100)"
    elif k == 3:
        text, expr = f"Split a {a} dollar bill among {b % 9 + 2} people.", f"{a} / {b % 9 + 2}"
    elif k == 4:
        text, expr = f"計算 {a} 加 {b} 再乘以 3", f"({a} + {b}) * 3"
    else:
        text, expr = f"What is the square root of {a * a}?", f"sqrt({a * a})"
    if held:
        alts = [(f"If I buy {b % 7 + 2} tickets at ${a} each, how much do I spend?", f"{b % 7 + 2} * {a}"),
                (f"My salary went from {a}00 to {b}00. By what percent did it change?",
                 f"({b}00 - {a}00) / {a}00 * 100"),
                (f"Average of {a}, {b} and {pct}?", f"({a} + {b} + {pct}) / 3")]
        text, expr = r.choice(alts)
    return text, {"tool": "calculate", "args": {"expression": expr},
                  "spec": {"expression": {"numeric": safe_eval(expr)}}}


NO_TOOL = {
    "train": [
        ("Write a haiku about rain.", "Soft rain on the roof,\nquiet streets reflect the lights,\nthe city exhales."),
        ("Translate 'good morning' into Japanese.", "Good morning in Japanese is おはようございます (ohayō gozaimasu)."),
        ("Explain what a Python list comprehension is.", "A list comprehension builds a list in one expression, e.g. [x * 2 for x in nums if x > 0], combining a loop and an optional filter."),
        ("Thanks, that's all for now!", "You're welcome! Let me know if you need anything else."),
        ("幫我把這句改得更正式：我明天不能來開會", "更正式的說法：「很抱歉，我明天無法出席會議。」"),
        ("What is the difference between a list and a tuple in Python?", "Lists are mutable and use [], tuples are immutable and use (). Tuples can be dictionary keys; lists cannot."),
        ("Give me three tips for a good resume.", "1. Lead each bullet with an action and a measurable result. 2. Tailor keywords to the job description. 3. Keep it to one page if you have under ten years of experience."),
        ("Hi there!", "Hello! How can I help you today?"),
        ("Summarize this: The meeting moved to Friday because the client is travelling.", "The meeting was rescheduled to Friday since the client is away."),
        ("用一句話解釋什麼是機器學習", "機器學習是讓電腦從資料中找出規律、而不是靠人寫死規則來做預測或決策的方法。"),
        ("Suggest a name for a coffee shop.", "How about \"Second Pour\"?"),
        ("What does HTTP stand for?", "HTTP stands for HyperText Transfer Protocol."),
    ],
    "test": [
        ("Write a two-line poem about autumn.", "Amber leaves let go,\nthe wind keeps what the trees forget."),
        ("How do you say 'thank you' in Korean?", "Thank you in Korean is 감사합니다 (gamsahamnida)."),
        ("Explain recursion to a beginner.", "Recursion is when a function solves a problem by calling itself on a smaller version of the same problem until it reaches a simple base case."),
        ("Great, appreciate the help.", "Happy to help!"),
        ("請幫我把「我們會盡快處理」翻成英文", "\"We will handle it as soon as possible.\""),
        ("What's the difference between RAM and storage?", "RAM is fast, temporary memory for running programs; storage (SSD or HDD) keeps data permanently, even when powered off."),
        ("Good evening!", "Good evening! What can I do for you?"),
        ("Give me a synonym for 'important'.", "Crucial, significant, or essential."),
    ],
}

AMBIGUOUS = {
    "train": [
        ("Find me some jobs.", "Sure. What kind of role are you looking for, and in which city or country?"),
        ("Search for internships.", "Happy to help. What field and which location should I search in?"),
        ("Read the file.", "Which file would you like me to read? Please give me its path."),
        ("Open my notes.", "Which notes file do you mean? Please share the file path."),
        ("Calculate the total.", "What numbers should I add up for the total?"),
        ("How much is the tax?", "What's the amount and the tax rate you want me to use?"),
        ("Pull the sales numbers.", "Which region, quarter and year should I pull sales for?"),
        ("幫我找工作", "好的，請問你想找什麼職位？在哪個城市或國家？"),
        ("Look up data analyst jobs.", "Which city or country should I search in?"),
        ("Query the database.", "Which table do you need (sales, employees, products or orders), and with what filters?"),
        ("幫我讀那個檔案", "請問是哪個檔案？麻煩提供檔案路徑。"),
        ("Convert the price to euros.", "What price, and in which currency is it now?"),
    ],
    "test": [
        ("Can you find openings for me?", "Of course. Which role and which location should I search?"),
        ("Show me what's in the document.", "Which document? Please give me the file path."),
        ("What's the percentage?", "Percentage of what? Please give me the two numbers."),
        ("Get me the employee list.", "Which department or office location should I filter by?"),
        ("幫我算一下", "請問要計算什麼？請提供數字和運算方式。"),
        ("Search for jobs as a quant analyst.", "Which city or country should I search in?"),
    ],
}

CONCEPTS = {
    "train": [("a Python decorator", "a function that wraps another function to add behaviour without changing its code"),
              ("gradient descent", "an optimisation method that repeatedly nudges parameters in the direction that lowers the loss"),
              ("an API", "a defined interface that lets one program request data or actions from another"),
              ("overfitting", "when a model memorises training data and performs worse on new data"),
              ("a hash map", "a structure that stores key-value pairs and finds values by key in roughly constant time"),
              ("Git branching", "keeping separate lines of development that can later be merged"),
              ("SQL JOIN", "combining rows from two tables based on a related column"),
              ("compound interest", "interest calculated on both the principal and the interest already earned")],
    "test": [("a closure", "a function that remembers variables from the scope where it was created"),
             ("cross-validation", "rotating which part of the data is held out so every part is tested once"),
             ("a REST endpoint", "a URL that a client calls with an HTTP method to read or change a resource"),
             ("Big-O notation", "a way to describe how running time grows with input size")],
}
PHRASES = {
    "train": [("good luck", {"French": "bonne chance", "Spanish": "buena suerte", "Japanese": "頑張って (ganbatte)"}),
              ("see you tomorrow", {"French": "à demain", "Spanish": "hasta mañana", "Japanese": "また明日 (mata ashita)"}),
              ("where is the station", {"French": "où est la gare", "Spanish": "dónde está la estación", "Japanese": "駅はどこですか (eki wa doko desu ka)"})],
    "test": [("happy birthday", {"German": "alles Gute zum Geburtstag", "Italian": "buon compleanno"})],
}
GREET = {"train": [("Hi!", "Hi! How can I help?"), ("Hello there", "Hello! What can I do for you?"),
                   ("Thanks a lot!", "You're welcome!"), ("Thank you, that helped.", "Glad it helped!"),
                   ("謝謝你", "不客氣！"), ("早安", "早安！今天想做什麼？"), ("ok cool", "Great. Anything else?")],
         "test": [("Hey, good morning", "Good morning! What can I help with?"), ("Cheers, thanks!", "Anytime!")]}


WRITE_TOPICS = {
    "train": ["rain", "coffee", "the ocean", "Monday mornings", "a lost cat", "city lights", "exams",
              "friendship", "spring", "a robot", "the moon", "trains", "homework", "summer",
              "deadlines", "a quiet morning", "learning to code", "a long flight", "old photos",
              "street food", "a rainy weekend", "the first day at work"],
    "test": ["autumn leaves", "a lighthouse", "snow", "a bakery", "mountains", "a library", "fireworks"],
}
WRITE_TASKS = [
    ("Write a haiku about {t}.", "Here's a haiku about {t}:\n{T} in the light,\na quiet moment passes,\nthe day breathes again."),
    ("Give me a short slogan about {t}.", "\"Make room for {t}.\""),
    ("Write one sentence describing {t}.", "{T} has a way of slowing everything down."),
    ("Suggest a title for a blog post about {t}.", "\"Notes on {t}\""),
]
EXTRA_CONCEPTS = {
    "train": [("a neural network", "a model made of layers of weighted connections that learns patterns from data"),
              ("a database index", "a structure that lets the database find rows without scanning the whole table"),
              ("inflation", "the general rise in prices that reduces what money can buy"),
              ("a unit test", "a small automated test that checks one piece of code in isolation"),
              ("Docker", "a tool that packages an application with its dependencies into a portable container"),
              ("supply and demand", "the idea that prices settle where the quantity offered meets the quantity wanted"),
              ("a p-value", "the probability of seeing data at least this extreme if the null hypothesis were true"),
              ("an embedding", "a vector of numbers that represents an item so similar items end up close together")],
    "test": [("a mutex", "a lock that lets only one thread use a shared resource at a time"),
             ("opportunity cost", "the value of the best alternative you give up when you choose something"),
             ("a load balancer", "a component that spreads incoming requests across several servers")],
}


def gen_no_tool(r, pool):
    k = r.randrange(6)
    if k == 3:
        q, a = r.choice(WRITE_TASKS)
        t = r.choice(WRITE_TOPICS[pool])
        return q.format(t=t), a.format(t=t, T=t[0].upper() + t[1:])
    if k == 4:
        c, d = r.choice(EXTRA_CONCEPTS[pool] + CONCEPTS[pool])
        u = r.choice([f"Explain {c} in one sentence.", f"What is {c}?", f"Can you briefly explain {c}?"])
        return u, f"{c[0].upper() + c[1:]}: {d}."
    if k == 0:
        c, d = r.choice(CONCEPTS[pool])
        u = r.choice([f"Explain {c} in one sentence.", f"What is {c}?"])
        return u, f"{c[0].upper() + c[1:]}: {d}."
    if k == 1:
        p, tr = r.choice(PHRASES[pool])
        lang = r.choice(list(tr))
        return f"How do you say '{p}' in {lang}?", f"In {lang}, '{p}' is \"{tr[lang]}\"."
    if k == 2:
        return r.choice(GREET[pool])
    return r.choice(NO_TOOL[pool])


def gen_ambiguous(r, pool):
    P = POOLS[pool]
    k = r.randrange(9)
    role = r.choice(P["roles"])[0]
    city, city_zh = r.choice(P["cities"])
    role_zh = r.choice(P["roles"])[1]
    if k == 6:
        if r.random() < 0.25:
            return "幫我上網查一下", "好的，請問你想查什麼？"
        return (r.choice(["Look it up for me.", "Can you search that online?", "Google it please."]),
                "Sure. What would you like me to search for?")
    if k == 7:
        return (r.choice([f"幫我找{city_zh}的工作", f"{city_zh}有什麼職缺？"]),
                f"好的，請問你想找{city_zh}的什麼職位？")
    if k == 8:
        return (r.choice([f"幫我找{role_zh}的職缺", f"有沒有{role_zh}的工作？"]),
                "好的，請問要找哪個城市或國家的職缺？")
    if k == 0:
        return (r.choice([f"Find {role} jobs.", f"Look for {role} openings.", f"Any {role} positions?"]),
                f"Sure. Which city or country should I search for {role} roles in?")
    if k == 1:
        return (r.choice([f"Find me a job in {city}.", f"What's hiring in {city}?", f"Search jobs in {city}."]),
                f"Happy to. What kind of role are you looking for in {city}?")
    if k == 2:
        doc = r.choice(["my notes", "the report", "the log file", "that spreadsheet", "my resume"])
        return f"Read {doc}.", f"Which file do you mean by \"{doc}\"? Please give me its path."
    if k == 3:
        pct = r.choice([10, 15, 20, 30])
        return (r.choice([f"What's {pct}% of it?", f"Take {pct}% off the price.", f"Add {pct}% tax to the total."]),
                "What's the amount you want me to use?")
    if k == 4:
        tbl = r.choice(["the database", "our records", "the system"])
        return f"Pull the numbers from {tbl}.", "Which table do you need (sales, employees, products or orders), and with what filters?"
    return r.choice(AMBIGUOUS[pool])


GEN_SINGLE = [gen_jobs, gen_web, gen_file, gen_db, gen_calc]
GEN_ARGS = [gen_jobs_args, gen_web_args, gen_db, gen_calc]


def base_msgs(user):
    return [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user}]


def tool_target(exp):
    return {"role": "assistant", "content": "", "tool_calls": [tc(exp["tool"], exp["args"])]}


# --------------------------------------------------------- recovery & multistep
def gen_recovery(r, P, held, unseen=False):
    if unseen:  # error types that never appear in training (test only)
        if r.random() < 0.5:
            topic, toks = r.choice(P["topics"])
            msgs = base_msgs(f"Search the web for {topic}.") + [
                tool_target({"tool": "search_web", "args": {"query": topic}}),
                {"role": "tool", "content": json.dumps({"error": "timeout", "message": "The search backend timed out. Please retry."})}]
            return msgs, {"tool": "search_web", "args": {"query": topic},
                          "spec": {"query": {"groups": [toks]}}}
        f = r.choice(P["files"])
        msgs = base_msgs(f"Read {f}.") + [
            tool_target({"tool": "read_file", "args": {"path": f}}),
            {"role": "tool", "content": json.dumps({"error": "permission_denied", "path": f})}]
        return msgs, {"tool": None, "reply": ""}
    k = r.randrange(4)
    if k == 0:  # rate limited -> retry same call
        text, exp = gen_jobs(r, P, held)
        err = {"error": "rate_limited", "message": "Too many requests, please retry."}
        msgs = base_msgs(text) + [tool_target(exp), {"role": "tool", "content": json.dumps(err)}]
        return msgs, exp
    if k == 1:  # file not found -> ask user, do not guess
        f = r.choice(P["files"])
        msgs = base_msgs(f"Read {f}.") + [
            tool_target({"tool": "read_file", "args": {"path": f}}),
            {"role": "tool", "content": json.dumps({"error": "file_not_found", "path": f})}]
        return msgs, {"tool": None, "reply": f"I couldn't find {f}. Could you check the path or tell me where the file is saved?"}
    if k == 2:  # bad expression -> fix it
        lo, hi = (11, 499) if P is POOLS["train"] else (503, 997)
        a, b = r.randint(lo, hi), r.randint(lo, hi)
        msgs = base_msgs(f"What is {a} × {b}?") + [
            tool_target({"tool": "calculate", "args": {"expression": f"{a} × {b}"}}),
            {"role": "tool", "content": json.dumps({"error": "invalid_expression", "message": "unsupported symbol '×'"})}]
        expr = f"{a} * {b}"
        return msgs, {"tool": "calculate", "args": {"expression": expr},
                      "spec": {"expression": {"numeric": safe_eval(expr)}}}
    # unknown column -> retry with correct column
    reg, q = r.choice(P["regions"]), r.choice(["Q1", "Q2", "Q3", "Q4"])
    msgs = base_msgs(f"Get sales for the {reg} region in {q}.") + [
        tool_target({"tool": "query_database", "args": {"table": "sales", "filters": {"area": reg, "quarter": q}}}),
        {"role": "tool", "content": json.dumps({"error": "unknown_column", "message": "column 'area' does not exist in sales; columns: region, quarter, year, product"})}]
    args = {"table": "sales", "filters": {"region": reg, "quarter": q}}
    return msgs, {"tool": "query_database", "args": args,
                  "spec": {"table": {"equals_any": ["sales"]}, "filters": {"filters": args["filters"]}}}


def multistep_scenario(r, P, held=False):
    """Tool calls then a final answer. Returns (user, steps, final_answer, answer_keys).

    Train phrasings and held-out (test) phrasings are disjoint.
    """
    lo, hi = (11, 499) if P is POOLS["train"] else (503, 997)
    k = r.randrange(3)
    if k == 0:
        f = r.choice(P["files"])
        nums = [r.randint(lo, hi) for _ in range(3)]
        pct = r.choice([5, 8, 10])
        user = (f"What do the numbers in {f} come to after {pct}% tax?" if held else r.choice([
            f"Read {f}, add up the three amounts in it and include {pct}% tax.",
            f"Open {f}, total the numbers listed there, then add {pct}% tax.",
            f"Using the figures in {f}, give me the sum plus {pct}% tax."]))
        expr = f"({nums[0]} + {nums[1]} + {nums[2]}) * {1 + pct / 100}"
        val = round(safe_eval(expr), 2)
        steps = [("read_file", {"path": f}, {"path": {"equals_any": [f]}},
                  {"content": f"amounts: {nums[0]}, {nums[1]}, {nums[2]}"}),
                 ("calculate", {"expression": expr}, {"expression": {"numeric": safe_eval(expr)}},
                  {"result": val})]
        return user, steps, f"The three amounts total {sum(nums)}, and with {pct}% tax it comes to {val}.", [f"{val:g}"]
    if k == 1:
        reg, q, y = r.choice(P["regions"]), r.choice(["Q1", "Q2"]), r.choice([2025, 2026])
        q2 = {"Q1": "Q2", "Q2": "Q3"}[q]
        s1, s2 = r.randint(lo, hi) * 1000, r.randint(lo, hi) * 1000
        user = (f"How much did {reg} revenue grow from {q} to {q2} {y}, in percent?" if held else r.choice([
            f"Compare {reg} sales between {q} and {q2} {y} and tell me the growth rate.",
            f"What's the quarter-over-quarter sales growth for {reg} from {q} to {q2} {y}?"]))
        expr = f"({s2} - {s1}) / {s1} * 100"
        val = round(safe_eval(expr), 2)
        f1 = {"region": reg, "quarter": q, "year": y}
        f2 = {"region": reg, "quarter": q2, "year": y}
        both = [{"region": reg, "quarter": q, "year": y, "revenue": s1},
                {"region": reg, "quarter": q2, "year": y, "revenue": s2}]
        # step 0 also accepts one whole-year query (region + year, no quarter filter),
        # which returns both rows and skips step 1; graded in eval/harness.py
        alt = {"spec": {"table": {"equals_any": ["sales"]},
                        "filters": {"filters": {"region": reg, "year": y}, "forbid": ["quarter"]}},
               "result": {"rows": both}, "skip": 1}
        steps = [("query_database", {"table": "sales", "filters": f1},
                  {"table": {"equals_any": ["sales"]}, "filters": {"filters": f1}},
                  {"rows": [{"region": reg, "quarter": q, "year": y, "revenue": s1}]}, alt),
                 ("query_database", {"table": "sales", "filters": f2},
                  {"table": {"equals_any": ["sales"]}, "filters": {"filters": f2}},
                  {"rows": [{"region": reg, "quarter": q2, "year": y, "revenue": s2}]})]
        # third step: calculate
        steps.append(("calculate", {"expression": expr}, {"expression": {"numeric": safe_eval(expr)}},
                      {"result": val}))
        return user, steps, f"{reg} revenue went from {s1} in {q} to {s2} in {q2} {y}, a growth rate of {val}%.", [f"{val:g}"]
    role_en, _, g_en, g_zh = r.choice(P["roles"])
    city = r.choice(P["cities"])[0]
    n = r.randint(3, 12)
    n = r.choice([5, 10, 15, 20, 25])  # 40% of these is a whole number
    user = (f"I plan to apply to 40% of the {role_en} openings in {city}. How many is that?" if held else r.choice([
        f"Search {role_en} jobs in {city}, then calculate how many I can apply to if I do 40% of them.",
        f"Find {role_en} listings in {city} and work out what 40% of the total is."]))
    expr = f"{n} * 0.4"
    val = round(safe_eval(expr), 2)
    steps = [("search_jobs", {"query": role_en, "location": city},
              {"query": {"groups": [g_en, g_zh]}, "location": {"equals_any": [city]}},
              {"total_results": n, "results": [f"{role_en} #{i+1}" for i in range(min(n, 3))]}),
             ("calculate", {"expression": expr}, {"expression": {"numeric": safe_eval(expr)}},
              {"result": val})]
    return user, steps, f"I found {n} {role_en} listings in {city}. 40% of them is {val:g}.", [f"{val:g}"]


def multistep_training_rows(r, P):
    """One scenario -> one row per decision point after the first call."""
    user, steps, final, _ = multistep_scenario(r, P)
    msgs = base_msgs(user)
    rows = []
    for i, (name, args, _, result, *_alt) in enumerate(steps):
        call = {"role": "assistant", "content": "", "tool_calls": [tc(name, args)]}
        if i > 0:
            rows.append(msgs + [call])
        msgs = msgs + [call, {"role": "tool", "content": json.dumps(result)}]
    rows.append(msgs + [{"role": "assistant", "content": final}])
    return rows


# ------------------------------------------------------------------ assembly
TRAIN_MIX = {"single": 350, "args": 250, "no_tool": 150, "ambiguous": 100, "recovery": 100, "multistep": 50}
TEST_MIX = {"single": 60, "args": 40, "no_tool": 30, "ambiguous": 25, "recovery": 25, "multistep": 20}


def build_train(r, mix, pool="train"):
    P = POOLS[pool]
    rows, seen = [], set()  # exact duplicates dropped across all categories
    for cat, n in mix.items():
        got, tries = [], 0
        while len(got) < n and tries < n * 50:
            tries += 1
            if cat in ("single", "args"):
                g = r.choice(GEN_SINGLE if cat == "single" else GEN_ARGS)
                text, exp = g(r, P, held=False)
                cand = [base_msgs(text) + [tool_target(exp)]]
            elif cat in ("no_tool", "ambiguous"):
                u, a = (gen_no_tool if cat == "no_tool" else gen_ambiguous)(r, pool)
                cand = [base_msgs(u) + [{"role": "assistant", "content": a}]]
            elif cat == "recovery":
                msgs, exp = gen_recovery(r, P, held=False)
                tgt = tool_target(exp) if exp["tool"] else {"role": "assistant", "content": exp["reply"]}
                cand = [msgs + [tgt]]
            else:
                cand = multistep_training_rows(r, P)
            for m in cand:
                key = json.dumps(m, ensure_ascii=False)
                if key not in seen:  # exact duplicates are dropped
                    seen.add(key)
                    got.append(m)
        rows += [{"messages": m, "tools": TOOLS, "category": cat} for m in got[:n]]
    r.shuffle(rows)
    return rows


def build_test(r, mix, exclude=frozenset()):
    """Unique test prompts only; any user message seen in training is regenerated."""
    P = POOLS["test"]
    rows, seen = [], set()
    for cat, n in mix.items():
        i = tries = 0
        while i < n and tries < n * 200:
            tries += 1
            held = i % 2 == 0
            split = "ood" if held else "iid_template"
            if cat in ("single", "args"):
                g = (GEN_SINGLE if cat == "single" else GEN_ARGS)[i % (5 if cat == "single" else 4)]
                text, exp = g(r, P, held)
                msgs, expect = base_msgs(text), {"tool": exp["tool"], "spec": exp["spec"]}
            elif cat in ("no_tool", "ambiguous"):
                u, _ = (gen_no_tool if cat == "no_tool" else gen_ambiguous)(r, "test")
                msgs, expect = base_msgs(u), {"tool": None}
                split = "test_pool"
            elif cat == "recovery":
                unseen = i % 3 == 2
                msgs, exp = gen_recovery(r, P, held, unseen=unseen)
                expect = {"tool": exp["tool"], "spec": exp.get("spec", {})}
                if unseen:
                    split = "unseen_error"
            else:
                user, steps, _, keys = multistep_scenario(r, P, held)
                msgs = base_msgs(user)
                expect = {"steps": [{"tool": s[0], "spec": s[2], "result": s[3],
                                     **({"alt": s[4]} if len(s) > 4 else {})} for s in steps],
                          "answer_contains": keys}
            key = json.dumps(msgs[1:], ensure_ascii=False)
            if key in seen or msgs[1]["content"] in exclude:
                continue
            seen.add(key)
            rows.append({"messages": msgs, "tools": TOOLS,
                         "meta": {"id": f"{cat}-{i:03d}", "category": cat, "split": split, "expect": expect}})
            i += 1
        if i < n:
            print(f"warning: test category {cat} only has {i} unique prompts (wanted {n})")
    return rows


def validate_rows(rows):
    for row in rows:
        # only the final assistant turn is a training target; earlier turns in
        # recovery rows are deliberately wrong attempts
        last = row["messages"][-1]
        if last["role"] == "assistant":
            for call in last.get("tool_calls", []):
                c = {"name": call["function"]["name"], "arguments": call["function"]["arguments"]}
                errs = validate_call(c)
                assert not errs, (c, errs)
        meta = row.get("meta")
        if meta and meta["expect"].get("tool") is not None and "spec" in meta["expect"]:
            assert meta["expect"]["tool"] in [t["function"]["name"] for t in TOOLS]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--scale", type=float, default=1.0, help="multiply train mix (0.1 -> 100 rows)")
    ap.add_argument("--max-tokens", type=int, default=1024)
    a = ap.parse_args()
    r = random.Random(a.seed)
    out = Path(a.out)
    out.mkdir(exist_ok=True)
    mix = {k: max(1, round(v * a.scale)) for k, v in TRAIN_MIX.items()}
    train = build_train(r, mix)
    valid = build_train(random.Random(a.seed + 1), {k: max(1, round(v / 10)) for k, v in TRAIN_MIX.items()})
    tr_users = {m["content"] for row in train + valid for m in row["messages"] if m["role"] == "user"}
    test = build_test(random.Random(a.seed + 2), TEST_MIX, exclude=tr_users)
    for rows in (train, valid, test):
        validate_rows(rows)
    # drop training rows that would be truncated at --max-seq-length 1024
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("mlx-community/Qwen3-8B-4bit")

    def n_tokens(row):
        return len(tok.apply_chat_template(row["messages"], tools=TOOLS, tokenize=True))

    for name, rows in (("train", train), ("valid", valid)):
        before = len(rows)
        rows[:] = [x for x in rows if n_tokens(x) <= a.max_tokens]
        print(f"{name}: dropped {before - len(rows)} rows longer than {a.max_tokens} tokens")
    # self-check: every test spec is satisfied by its own reference arguments is covered in tests/
    for name, rows in (("train", train), ("valid", valid), ("test", test)):
        with open(out / f"{name}.jsonl", "w") as f:
            for row in rows:
                f.write(json.dumps({k: v for k, v in row.items() if k != "category"}, ensure_ascii=False) + "\n")
        print(name, len(rows))
    # leakage check: no test user message appears in train
    tr_users = {m["content"] for row in train for m in row["messages"] if m["role"] == "user"}
    te_users = [m["content"] for row in test for m in row["messages"] if m["role"] == "user"]
    leak = [u for u in te_users if u in tr_users]
    print("exact user-message overlap train/test:", len(leak))
    # review sample
    rv = random.Random(0).sample(train, min(100, len(train)))
    with open(out / "review_sample.md", "w") as f:
        f.write("# Review sample (100 random training rows)\n\nMark each row OK / FIX in the last column of review_log.csv.\n\n")
        for i, row in enumerate(rv):
            f.write(f"## {i:03d} · {row['category']}\n\n")
            for m in row["messages"][1:]:
                if m.get("tool_calls"):
                    fn = m["tool_calls"][0]["function"]
                    f.write(f"- **assistant → {fn['name']}** `{json.dumps(fn['arguments'], ensure_ascii=False)}`\n")
                else:
                    f.write(f"- **{m['role']}**: {m['content']}\n")
            f.write("\n")


if __name__ == "__main__":
    main()
