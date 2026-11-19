# Review sample (100 random training rows)

Mark each row OK / FIX in the last column of review_log.csv.

## 000 · single

- **user**: Query the database: North America region sales, Q4 of 2026.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "North America", "quarter": "Q4", "year": 2026}}`

## 001 · single

- **user**: From our sales table, show EMEA Q3 2025.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "EMEA", "quarter": "Q3", "year": 2025}}`

## 002 · args

- **user**: Search latest Nvidia earnings and return 6 results.
- **assistant → search_web** `{"query": "latest Nvidia earnings", "num_results": 6}`

## 003 · args

- **user**: I only want internship work: AI intern, based in Tokyo.
- **assistant → search_jobs** `{"query": "AI intern", "location": "Tokyo", "job_type": "internship"}`

## 004 · single

- **user**: What is 258 times 43?
- **assistant → calculate** `{"expression": "258 * 43"}`

## 005 · args

- **user**: I only want contract work: machine learning engineer, based in Berlin.
- **assistant → search_jobs** `{"query": "machine learning engineer", "location": "Berlin", "job_type": "contract"}`

## 006 · single

- **user**: 計算 51 加 38 再乘以 3
- **assistant → calculate** `{"expression": "(51 + 38) * 3"}`

## 007 · args

- **user**: Give me the top 7 search results for latest Nvidia earnings.
- **assistant → search_web** `{"query": "latest Nvidia earnings", "num_results": 7}`

## 008 · no_tool

- **user**: Write one sentence describing street food.
- **assistant**: Street food has a way of slowing everything down.

## 009 · no_tool

- **user**: Explain supply and demand in one sentence.
- **assistant**: Supply and demand: the idea that prices settle where the quantity offered meets the quantity wanted.

## 010 · args

- **user**: What is 251 times 430?
- **assistant → calculate** `{"expression": "251 * 430"}`

## 011 · args

- **user**: Search recent news about TSMC and return 7 results.
- **assistant → search_web** `{"query": "recent news about TSMC", "num_results": 7}`

## 012 · no_tool

- **user**: Write a haiku about a quiet morning.
- **assistant**: Here's a haiku about a quiet morning:
A quiet morning in the light,
a quiet moment passes,
the day breathes again.

## 013 · ambiguous

- **user**: Any software engineer intern positions?
- **assistant**: Sure. Which city or country should I search for software engineer intern roles in?

## 014 · args

- **user**: A $250 item has 12% tax. What's the total?
- **assistant → calculate** `{"expression": "250 * (1 + 12 / 100)"}`

## 015 · args

- **user**: What is 356 times 453?
- **assistant → calculate** `{"expression": "356 * 453"}`

## 016 · single

- **user**: Find software engineer intern jobs in Sydney.
- **assistant → search_jobs** `{"query": "software engineer intern", "location": "Sydney", "job_type": "internship"}`

## 017 · single

- **user**: What does ~/Documents/todo.txt say?
- **assistant → read_file** `{"path": "~/Documents/todo.txt"}`

## 018 · args

- **user**: 計算 218 加 239 再乘以 3
- **assistant → calculate** `{"expression": "(218 + 239) * 3"}`

## 019 · ambiguous

- **user**: Find product manager jobs.
- **assistant**: Sure. Which city or country should I search for product manager roles in?

## 020 · no_tool

- **user**: Suggest a title for a blog post about city lights.
- **assistant**: "Notes on city lights"

## 021 · no_tool

- **user**: Write a haiku about rain.
- **assistant**: Here's a haiku about rain:
Rain in the light,
a quiet moment passes,
the day breathes again.

## 022 · multistep

- **user**: Find UX designer listings in Tokyo and work out what 40% of the total is.
- **assistant → search_jobs** `{"query": "UX designer", "location": "Tokyo"}`
- **tool**: {"total_results": 10, "results": ["UX designer #1", "UX designer #2", "UX designer #3"]}
- **assistant → calculate** `{"expression": "10 * 0.4"}`

## 023 · single

- **user**: A $359 item has 15% tax. What's the total?
- **assistant → calculate** `{"expression": "359 * (1 + 15 / 100)"}`

## 024 · no_tool

- **user**: Write one sentence describing friendship.
- **assistant**: Friendship has a way of slowing everything down.

## 025 · no_tool

- **user**: Can you briefly explain a neural network?
- **assistant**: A neural network: a model made of layers of weighted connections that learns patterns from data.

## 026 · multistep

- **user**: Open logs/server_error.log, total the numbers listed there, then add 8% tax.
- **assistant → read_file** `{"path": "logs/server_error.log"}`
- **tool**: {"content": "amounts: 255, 376, 435"}
- **assistant → calculate** `{"expression": "(255 + 376 + 435) * 1.08"}`
- **tool**: {"result": 1151.28}
- **assistant**: The three amounts total 1066, and with 8% tax it comes to 1151.28.

## 027 · no_tool

- **user**: What is Docker?
- **assistant**: Docker: a tool that packages an application with its dependencies into a portable container.

## 028 · no_tool

- **user**: Can you briefly explain an embedding?
- **assistant**: An embedding: a vector of numbers that represents an item so similar items end up close together.

## 029 · args

- **user**: I only want part-time work: UX designer, based in New York.
- **assistant → search_jobs** `{"query": "UX designer", "location": "New York", "job_type": "part_time"}`

## 030 · args

- **user**: What is 303 times 124?
- **assistant → calculate** `{"expression": "303 * 124"}`

## 031 · single

- **user**: What's the Tesla stock price today?
- **assistant → search_web** `{"query": "Tesla stock price today"}`

## 032 · ambiguous

- **user**: Look for UX designer openings.
- **assistant**: Sure. Which city or country should I search for UX designer roles in?

## 033 · single

- **user**: What's the OpenAI latest model announcement?
- **assistant → search_web** `{"query": "OpenAI latest model announcement"}`

## 034 · ambiguous

- **user**: 幫我找倫敦的工作
- **assistant**: 好的，請問你想找倫敦的什麼職位？

## 035 · single

- **user**: 計算 436 加 187 再乘以 3
- **assistant → calculate** `{"expression": "(436 + 187) * 3"}`

## 036 · single

- **user**: 幫我找紐約的數據分析實習職缺
- **assistant → search_jobs** `{"query": "數據分析實習", "location": "紐約", "job_type": "internship"}`

## 037 · no_tool

- **user**: Explain Docker in one sentence.
- **assistant**: Docker: a tool that packages an application with its dependencies into a portable container.

## 038 · no_tool

- **user**: Thanks, that's all for now!
- **assistant**: You're welcome! Let me know if you need anything else.

## 039 · args

- **user**: Search latest Nvidia earnings and return 8 results.
- **assistant → search_web** `{"query": "latest Nvidia earnings", "num_results": 8}`

## 040 · no_tool

- **user**: Explain a neural network in one sentence.
- **assistant**: A neural network: a model made of layers of weighted connections that learns patterns from data.

## 041 · args

- **user**: 計算 441 加 380 再乘以 3
- **assistant → calculate** `{"expression": "(441 + 380) * 3"}`

## 042 · single

- **user**: Can you look up the today's weather in Taipei?
- **assistant → search_web** `{"query": "today's weather in Taipei"}`

## 043 · no_tool

- **user**: Can you briefly explain SQL JOIN?
- **assistant**: SQL JOIN: combining rows from two tables based on a related column.

## 044 · args

- **user**: What is the square root of 210681?
- **assistant → calculate** `{"expression": "sqrt(210681)"}`

## 045 · args

- **user**: 幫我搜尋多倫多的約聘產品經理
- **assistant → search_jobs** `{"query": "產品經理", "location": "多倫多", "job_type": "contract"}`

## 046 · single

- **user**: What's the newest Python release?
- **assistant → search_web** `{"query": "newest Python release"}`

## 047 · recovery

- **user**: Get sales for the North America region in Q2.
- **assistant → query_database** `{"table": "sales", "filters": {"area": "North America", "quarter": "Q2"}}`
- **tool**: {"error": "unknown_column", "message": "column 'area' does not exist in sales; columns: region, quarter, year, product"}
- **assistant → query_database** `{"table": "sales", "filters": {"region": "North America", "quarter": "Q2"}}`

## 048 · args

- **user**: 幫我搜尋倫敦的實習後端工程師
- **assistant → search_jobs** `{"query": "後端工程師", "location": "倫敦", "job_type": "internship"}`

## 049 · single

- **user**: What is the square root of 28224?
- **assistant → calculate** `{"expression": "sqrt(28224)"}`

## 050 · args

- **user**: Give me the top 5 search results for who won the 2026 Australian Open.
- **assistant → search_web** `{"query": "who won the 2026 Australian Open", "num_results": 5}`

## 051 · multistep

- **user**: Find product manager listings in New York and work out what 40% of the total is.
- **assistant → search_jobs** `{"query": "product manager", "location": "New York"}`
- **tool**: {"total_results": 25, "results": ["product manager #1", "product manager #2", "product manager #3"]}
- **assistant → calculate** `{"expression": "25 * 0.4"}`

## 052 · no_tool

- **user**: Write one sentence describing the ocean.
- **assistant**: The ocean has a way of slowing everything down.

## 053 · no_tool

- **user**: Can you briefly explain a p-value?
- **assistant**: A p-value: the probability of seeing data at least this extreme if the null hypothesis were true.

## 054 · single

- **user**: Open docs/onboarding.md and show me what's inside.
- **assistant → read_file** `{"path": "docs/onboarding.md"}`

## 055 · recovery

- **user**: 幫我找多倫多的後端工程師職缺
- **assistant → search_jobs** `{"query": "後端工程師", "location": "多倫多"}`
- **tool**: {"error": "rate_limited", "message": "Too many requests, please retry."}
- **assistant → search_jobs** `{"query": "後端工程師", "location": "多倫多"}`

## 056 · args

- **user**: A $442 item has 25% tax. What's the total?
- **assistant → calculate** `{"expression": "442 * (1 + 25 / 100)"}`

## 057 · ambiguous

- **user**: Search jobs in Toronto.
- **assistant**: Happy to. What kind of role are you looking for in Toronto?

## 058 · args

- **user**: Give me the top 6 search results for best reviewed ramen in Tokyo 2026.
- **assistant → search_web** `{"query": "best reviewed ramen in Tokyo 2026", "num_results": 6}`

## 059 · no_tool

- **user**: Can you briefly explain a database index?
- **assistant**: A database index: a structure that lets the database find rows without scanning the whole table.

## 060 · single

- **user**: Pull sales for North America in Q2 2025 from the database.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "North America", "quarter": "Q2", "year": 2025}}`

## 061 · args

- **user**: Give me the top 3 search results for latest Nvidia earnings.
- **assistant → search_web** `{"query": "latest Nvidia earnings", "num_results": 3}`

## 062 · no_tool

- **user**: What is a Python decorator?
- **assistant**: A Python decorator: a function that wraps another function to add behaviour without changing its code.

## 063 · single

- **user**: What is the square root of 131769?
- **assistant → calculate** `{"expression": "sqrt(131769)"}`

## 064 · single

- **user**: Search the web for OpenAI latest model announcement.
- **assistant → search_web** `{"query": "OpenAI latest model announcement"}`

## 065 · recovery

- **user**: What is 166 × 175?
- **assistant → calculate** `{"expression": "166 × 175"}`
- **tool**: {"error": "invalid_expression", "message": "unsupported symbol '\u00d7'"}
- **assistant → calculate** `{"expression": "166 * 175"}`

## 066 · args

- **user**: Search Singapore MRT new line opening date and return 7 results.
- **assistant → search_web** `{"query": "Singapore MRT new line opening date", "num_results": 7}`

## 067 · args

- **user**: Search latest Nvidia earnings and return 4 results.
- **assistant → search_web** `{"query": "latest Nvidia earnings", "num_results": 4}`

## 068 · ambiguous

- **user**: What's hiring in Sydney?
- **assistant**: Happy to. What kind of role are you looking for in Sydney?

## 069 · args

- **user**: Query orders where status is pending, limit 10.
- **assistant → query_database** `{"table": "orders", "filters": {"status": "pending"}, "limit": 10}`

## 070 · single

- **user**: List employees in Finance based in Tokyo.
- **assistant → query_database** `{"table": "employees", "filters": {"department": "Finance", "location": "Tokyo"}}`

## 071 · args

- **user**: What is the square root of 125316?
- **assistant → calculate** `{"expression": "sqrt(125316)"}`

## 072 · no_tool

- **user**: Suggest a title for a blog post about a rainy weekend.
- **assistant**: "Notes on a rainy weekend"

## 073 · args

- **user**: List employees in Finance based in Shenzhen.
- **assistant → query_database** `{"table": "employees", "filters": {"department": "Finance", "location": "Shenzhen"}}`

## 074 · recovery

- **user**: Get sales for the APAC region in Q4.
- **assistant → query_database** `{"table": "sales", "filters": {"area": "APAC", "quarter": "Q4"}}`
- **tool**: {"error": "unknown_column", "message": "column 'area' does not exist in sales; columns: region, quarter, year, product"}
- **assistant → query_database** `{"table": "sales", "filters": {"region": "APAC", "quarter": "Q4"}}`

## 075 · no_tool

- **user**: Write one sentence describing a lost cat.
- **assistant**: A lost cat has a way of slowing everything down.

## 076 · args

- **user**: 幫我搜尋台北的實習後端工程師
- **assistant → search_jobs** `{"query": "後端工程師", "location": "台北", "job_type": "internship"}`

## 077 · args

- **user**: 幫我搜尋紐約的實習產品經理
- **assistant → search_jobs** `{"query": "產品經理", "location": "紐約", "job_type": "internship"}`

## 078 · ambiguous

- **user**: Any machine learning engineer positions?
- **assistant**: Sure. Which city or country should I search for machine learning engineer roles in?

## 079 · args

- **user**: 計算 366 加 226 再乘以 3
- **assistant → calculate** `{"expression": "(366 + 226) * 3"}`

## 080 · args

- **user**: Give me the top 3 search results for best reviewed ramen in Tokyo 2026.
- **assistant → search_web** `{"query": "best reviewed ramen in Tokyo 2026", "num_results": 3}`

## 081 · args

- **user**: Search best reviewed ramen in Tokyo 2026 and return 6 results.
- **assistant → search_web** `{"query": "best reviewed ramen in Tokyo 2026", "num_results": 6}`

## 082 · ambiguous

- **user**: Search jobs in Taipei.
- **assistant**: Happy to. What kind of role are you looking for in Taipei?

## 083 · no_tool

- **user**: Can you briefly explain an API?
- **assistant**: An API: a defined interface that lets one program request data or actions from another.

## 084 · single

- **user**: Pull sales for APAC in Q1 2026 from the database.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "APAC", "quarter": "Q1", "year": 2026}}`

## 085 · args

- **user**: What is 80 times 280?
- **assistant → calculate** `{"expression": "80 * 280"}`

## 086 · single

- **user**: Open research/survey_results.csv and show me what's inside.
- **assistant → read_file** `{"path": "research/survey_results.csv"}`

## 087 · args

- **user**: A $138 item has 15% tax. What's the total?
- **assistant → calculate** `{"expression": "138 * (1 + 15 / 100)"}`

## 088 · single

- **user**: What does research/survey_results.csv say?
- **assistant → read_file** `{"path": "research/survey_results.csv"}`

## 089 · single

- **user**: What is the square root of 56644?
- **assistant → calculate** `{"expression": "sqrt(56644)"}`

## 090 · args

- **user**: List employees in Marketing based in New York.
- **assistant → query_database** `{"table": "employees", "filters": {"department": "Marketing", "location": "New York"}}`

## 091 · no_tool

- **user**: Can you briefly explain Docker?
- **assistant**: Docker: a tool that packages an application with its dependencies into a portable container.

## 092 · no_tool

- **user**: ok cool
- **assistant**: Great. Anything else?

## 093 · args

- **user**: A $62 item has 25% tax. What's the total?
- **assistant → calculate** `{"expression": "62 * (1 + 25 / 100)"}`

## 094 · multistep

- **user**: Search data analyst intern jobs in London, then calculate how many I can apply to if I do 40% of them.
- **assistant → search_jobs** `{"query": "data analyst intern", "location": "London"}`
- **tool**: {"total_results": 10, "results": ["data analyst intern #1", "data analyst intern #2", "data analyst intern #3"]}
- **assistant → calculate** `{"expression": "10 * 0.4"}`
- **tool**: {"result": 4.0}
- **assistant**: I found 10 data analyst intern listings in London. 40% of them is 4.

## 095 · args

- **user**: From our sales table, show EMEA Q2 2024.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "EMEA", "quarter": "Q2", "year": 2024}}`

## 096 · single

- **user**: Search the web for recent news about TSMC.
- **assistant → search_web** `{"query": "recent news about TSMC"}`

## 097 · args

- **user**: Search today's weather in Taipei and return 3 results.
- **assistant → search_web** `{"query": "today's weather in Taipei", "num_results": 3}`

## 098 · multistep

- **user**: Compare EMEA sales between Q2 and Q3 2025 and tell me the growth rate.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "EMEA", "quarter": "Q2", "year": 2025}}`
- **tool**: {"rows": [{"region": "EMEA", "quarter": "Q2", "year": 2025, "revenue": 439000}]}
- **assistant → query_database** `{"table": "sales", "filters": {"region": "EMEA", "quarter": "Q3", "year": 2025}}`
- **tool**: {"rows": [{"region": "EMEA", "quarter": "Q3", "year": 2025, "revenue": 411000}]}
- **assistant → calculate** `{"expression": "(411000 - 439000) / 439000 * 100"}`

## 099 · ambiguous

- **user**: 倫敦有什麼職缺？
- **assistant**: 好的，請問你想找倫敦的什麼職位？

