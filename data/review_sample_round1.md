# Review sample (100 random training rows)

Mark each row OK / FIX in the last column of review_log.csv.

## 000 · single

- **user**: Search for data analyst intern positions located in London.
- **assistant → search_jobs** `{"query": "data analyst intern", "location": "London", "job_type": "internship"}`

## 001 · single

- **user**: Find backend developer jobs in Shenzhen.
- **assistant → search_jobs** `{"query": "backend developer", "location": "Shenzhen"}`

## 002 · single

- **user**: A $481 item has 8% tax. What's the total?
- **assistant → calculate** `{"expression": "481 * (1 + 8 / 100)"}`

## 003 · single

- **user**: Are there any machine learning engineer openings in Tokyo?
- **assistant → search_jobs** `{"query": "machine learning engineer", "location": "Tokyo"}`

## 004 · single

- **user**: A $288 item has 18% tax. What's the total?
- **assistant → calculate** `{"expression": "288 * (1 + 18 / 100)"}`

## 005 · no_tool

- **user**: Give me a short slogan about the ocean.
- **assistant**: "Make room for the ocean."

## 006 · args

- **user**: Look for contract data scientist roles in Shenzhen.
- **assistant → search_jobs** `{"query": "data scientist", "location": "Shenzhen", "job_type": "contract"}`

## 007 · ambiguous

- **user**: Search jobs in Tokyo.
- **assistant**: Happy to. What kind of role are you looking for in Tokyo?

## 008 · no_tool

- **user**: 用一句話描寫exams
- **assistant**: exams總是讓人慢下來。

## 009 · args

- **user**: Query employees: department Engineering, location Taipei.
- **assistant → query_database** `{"table": "employees", "filters": {"department": "Engineering", "location": "Taipei"}}`

## 010 · single

- **user**: 上網查一下 recent news about TSMC
- **assistant → search_web** `{"query": "recent news about TSMC"}`

## 011 · single

- **user**: 幫我找台北的軟體工程實習職缺
- **assistant → search_jobs** `{"query": "軟體工程實習", "location": "台北", "job_type": "internship"}`

## 012 · no_tool

- **user**: 用一句話解釋 an API
- **assistant**: An API is a defined interface that lets one program request data or actions from another.

## 013 · single

- **user**: Search for machine learning engineer positions located in Tokyo.
- **assistant → search_jobs** `{"query": "machine learning engineer", "location": "Tokyo"}`

## 014 · single

- **user**: What is the square root of 71289?
- **assistant → calculate** `{"expression": "sqrt(71289)"}`

## 015 · args

- **user**: Give me the top 7 search results for best reviewed ramen in Tokyo 2026.
- **assistant → search_web** `{"query": "best reviewed ramen in Tokyo 2026", "num_results": 7}`

## 016 · single

- **user**: From our sales table, show APAC Q4 2026.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "APAC", "quarter": "Q4", "year": 2026}}`

## 017 · args

- **user**: List employees in Marketing based in New York.
- **assistant → query_database** `{"table": "employees", "filters": {"department": "Marketing", "location": "New York"}}`

## 018 · single

- **user**: Query products in category accessories that are in stock.
- **assistant → query_database** `{"table": "products", "filters": {"category": "accessories", "in_stock": true}}`

## 019 · single

- **user**: Query products in category monitors that are in stock.
- **assistant → query_database** `{"table": "products", "filters": {"category": "monitors", "in_stock": true}}`

## 020 · single

- **user**: Pull sales for APAC in Q1 2026 from the database.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "APAC", "quarter": "Q1", "year": 2026}}`

## 021 · no_tool

- **user**: Suggest a title for a blog post about the moon.
- **assistant**: "Notes on the moon"

## 022 · single

- **user**: What is 471 times 323?
- **assistant → calculate** `{"expression": "471 * 323"}`

## 023 · recovery

- **user**: 幫我找新加坡的UX 設計師職缺
- **assistant → search_jobs** `{"query": "UX 設計師", "location": "新加坡"}`
- **tool**: {"error": "rate_limited", "message": "Too many requests, please retry."}
- **assistant → search_jobs** `{"query": "UX 設計師", "location": "新加坡"}`

## 024 · multistep

- **user**: What's the quarter-over-quarter sales growth for EMEA from Q1 to Q2 2025?
- **assistant → query_database** `{"table": "sales", "filters": {"region": "EMEA", "quarter": "Q1", "year": 2025}}`
- **tool**: {"rows": [{"region": "EMEA", "quarter": "Q1", "year": 2025, "revenue": 70000}]}
- **assistant → query_database** `{"table": "sales", "filters": {"region": "EMEA", "quarter": "Q2", "year": 2025}}`
- **tool**: {"rows": [{"region": "EMEA", "quarter": "Q2", "year": 2025, "revenue": 246000}]}
- **assistant → calculate** `{"expression": "(246000 - 70000) / 70000 * 100"}`
- **tool**: {"result": 251.43}
- **assistant**: EMEA revenue went from 70000 in Q1 to 246000 in Q2 2025, a growth rate of 251.43%.

## 025 · single

- **user**: Query the database: APAC region sales, Q1 of 2024.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "APAC", "quarter": "Q1", "year": 2024}}`

## 026 · multistep

- **user**: What's the quarter-over-quarter sales growth for EMEA from Q2 to Q3 2026?
- **assistant → query_database** `{"table": "sales", "filters": {"region": "EMEA", "quarter": "Q2", "year": 2026}}`
- **tool**: {"rows": [{"region": "EMEA", "quarter": "Q2", "year": 2026, "revenue": 322000}]}
- **assistant → query_database** `{"table": "sales", "filters": {"region": "EMEA", "quarter": "Q3", "year": 2026}}`
- **tool**: {"rows": [{"region": "EMEA", "quarter": "Q3", "year": 2026, "revenue": 57000}]}
- **assistant → calculate** `{"expression": "(57000 - 322000) / 322000 * 100"}`

## 027 · no_tool

- **user**: 用一句話解釋 compound interest
- **assistant**: Compound interest is interest calculated on both the principal and the interest already earned.

## 028 · no_tool

- **user**: Suggest a title for a blog post about exams.
- **assistant**: "Notes on exams"

## 029 · single

- **user**: 幫我讀取 config/settings.yaml
- **assistant → read_file** `{"path": "config/settings.yaml"}`

## 030 · args

- **user**: Give me the top 4 search results for best reviewed ramen in Tokyo 2026.
- **assistant → search_web** `{"query": "best reviewed ramen in Tokyo 2026", "num_results": 4}`

## 031 · ambiguous

- **user**: 倫敦有什麼職缺？
- **assistant**: 好的，請問你想找倫敦的什麼職位？

## 032 · no_tool

- **user**: Suggest a title for a blog post about Monday mornings.
- **assistant**: "Notes on Monday mornings"

## 033 · no_tool

- **user**: 用一句話描寫rain
- **assistant**: rain總是讓人慢下來。

## 034 · args

- **user**: 幫我搜尋東京的兼職後端工程師
- **assistant → search_jobs** `{"query": "後端工程師", "location": "東京", "job_type": "part_time"}`

## 035 · no_tool

- **user**: Can you briefly explain a database index?
- **assistant**: A database index is a structure that lets the database find rows without scanning the whole table.

## 036 · multistep

- **user**: What's the quarter-over-quarter sales growth for APAC from Q2 to Q3 2025?
- **assistant → query_database** `{"table": "sales", "filters": {"region": "APAC", "quarter": "Q2", "year": 2025}}`
- **tool**: {"rows": [{"region": "APAC", "quarter": "Q2", "year": 2025, "revenue": 74000}]}
- **assistant → query_database** `{"table": "sales", "filters": {"region": "APAC", "quarter": "Q3", "year": 2025}}`
- **tool**: {"rows": [{"region": "APAC", "quarter": "Q3", "year": 2025, "revenue": 35000}]}
- **assistant → calculate** `{"expression": "(35000 - 74000) / 74000 * 100"}`
- **tool**: {"result": -52.7}
- **assistant**: APAC revenue went from 74000 in Q2 to 35000 in Q3 2025, a growth rate of -52.7%.

## 037 · recovery

- **user**: Find product manager jobs in Toronto.
- **assistant → search_jobs** `{"query": "product manager", "location": "Toronto"}`
- **tool**: {"error": "rate_limited", "message": "Too many requests, please retry."}
- **assistant → search_jobs** `{"query": "product manager", "location": "Toronto"}`

## 038 · single

- **user**: List employees in Finance based in Sydney.
- **assistant → query_database** `{"table": "employees", "filters": {"department": "Finance", "location": "Sydney"}}`

## 039 · args

- **user**: What is the square root of 160801?
- **assistant → calculate** `{"expression": "sqrt(160801)"}`

## 040 · recovery

- **user**: What is 186 × 72?
- **assistant → calculate** `{"expression": "186 × 72"}`
- **tool**: {"error": "invalid_expression", "message": "unsupported symbol '\u00d7'"}
- **assistant → calculate** `{"expression": "186 * 72"}`

## 041 · ambiguous

- **user**: Convert the price to euros.
- **assistant**: What price, and in which currency is it now?

## 042 · args

- **user**: 幫我搜尋柏林的全職產品經理
- **assistant → search_jobs** `{"query": "產品經理", "location": "柏林", "job_type": "full_time"}`

## 043 · single

- **user**: Query employees: department Marketing, location Tokyo.
- **assistant → query_database** `{"table": "employees", "filters": {"department": "Marketing", "location": "Tokyo"}}`

## 044 · single

- **user**: What's the Singapore MRT new line opening date?
- **assistant → search_web** `{"query": "Singapore MRT new line opening date"}`

## 045 · single

- **user**: 上網查一下 Tesla stock price today
- **assistant → search_web** `{"query": "Tesla stock price today"}`

## 046 · no_tool

- **user**: What is SQL JOIN?
- **assistant**: SQL JOIN is combining rows from two tables based on a related column.

## 047 · ambiguous

- **user**: Read my notes.
- **assistant**: Which file is my notes? Please give me its path.

## 048 · args

- **user**: I only want contract work: data analyst intern, based in Sydney.
- **assistant → search_jobs** `{"query": "data analyst intern", "location": "Sydney", "job_type": "contract"}`

## 049 · single

- **user**: From our sales table, show EMEA Q1 2025.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "EMEA", "quarter": "Q1", "year": 2025}}`

## 050 · multistep

- **user**: Read projects/alpha/README.md, add up the three amounts in it and include 5% tax.
- **assistant → read_file** `{"path": "projects/alpha/README.md"}`
- **tool**: {"content": "amounts: 72, 198, 29"}
- **assistant → calculate** `{"expression": "(72 + 198 + 29) * 1.05"}`
- **tool**: {"result": 313.95}
- **assistant**: The three amounts total 299, and with 5% tax it comes to 313.95.

## 051 · single

- **user**: Query orders where status is shipped, limit 10.
- **assistant → query_database** `{"table": "orders", "filters": {"status": "shipped"}, "limit": 10}`

## 052 · args

- **user**: 計算 218 加 239 再乘以 3
- **assistant → calculate** `{"expression": "(218 + 239) * 3"}`

## 053 · single

- **user**: 幫我讀取 docs/onboarding.md
- **assistant → read_file** `{"path": "docs/onboarding.md"}`

## 054 · single

- **user**: What does research/survey_results.csv say?
- **assistant → read_file** `{"path": "research/survey_results.csv"}`

## 055 · single

- **user**: 幫我找倫敦的資料科學家職缺
- **assistant → search_jobs** `{"query": "資料科學家", "location": "倫敦"}`

## 056 · no_tool

- **user**: What is an embedding?
- **assistant**: An embedding is a vector of numbers that represents an item so similar items end up close together.

## 057 · no_tool

- **user**: Explain a neural network in one sentence.
- **assistant**: A neural network is a model made of layers of weighted connections that learns patterns from data.

## 058 · recovery

- **user**: Search for product manager positions located in Taipei.
- **assistant → search_jobs** `{"query": "product manager", "location": "Taipei"}`
- **tool**: {"error": "rate_limited", "message": "Too many requests, please retry."}
- **assistant → search_jobs** `{"query": "product manager", "location": "Taipei"}`

## 059 · ambiguous

- **user**: Find me a job in Toronto.
- **assistant**: Happy to. What kind of role are you looking for in Toronto?

## 060 · ambiguous

- **user**: Take 20% off the price.
- **assistant**: What's the amount you want me to use?

## 061 · recovery

- **user**: What is 351 × 363?
- **assistant → calculate** `{"expression": "351 × 363"}`
- **tool**: {"error": "invalid_expression", "message": "unsupported symbol '\u00d7'"}
- **assistant → calculate** `{"expression": "351 * 363"}`

## 062 · single

- **user**: What is 419 times 244?
- **assistant → calculate** `{"expression": "419 * 244"}`

## 063 · multistep

- **user**: Search data scientist jobs in New York, then calculate how many I can apply to if I do 40% of them.
- **assistant → search_jobs** `{"query": "data scientist", "location": "New York"}`
- **tool**: {"total_results": 9, "results": ["data scientist #1", "data scientist #2", "data scientist #3"]}
- **assistant → calculate** `{"expression": "9 * 0.4"}`
- **tool**: {"result": 3.6}
- **assistant**: I found 9 data scientist listings in New York. 40% of them is 3.6.

## 064 · args

- **user**: I only want contract work: data scientist, based in Berlin.
- **assistant → search_jobs** `{"query": "data scientist", "location": "Berlin", "job_type": "contract"}`

## 065 · single

- **user**: Can you look up the OpenAI latest model announcement?
- **assistant → search_web** `{"query": "OpenAI latest model announcement"}`

## 066 · single

- **user**: What's the OpenAI latest model announcement?
- **assistant → search_web** `{"query": "OpenAI latest model announcement"}`

## 067 · single

- **user**: Are there any machine learning engineer openings in Shenzhen?
- **assistant → search_jobs** `{"query": "machine learning engineer", "location": "Shenzhen"}`

## 068 · args

- **user**: Query the database: North America region sales, Q4 of 2024.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "North America", "quarter": "Q4", "year": 2024}}`

## 069 · single

- **user**: Search for product manager positions located in London.
- **assistant → search_jobs** `{"query": "product manager", "location": "London"}`

## 070 · single

- **user**: 計算 41 加 172 再乘以 3
- **assistant → calculate** `{"expression": "(41 + 172) * 3"}`

## 071 · args

- **user**: 幫我搜尋多倫多的約聘產品經理
- **assistant → search_jobs** `{"query": "產品經理", "location": "多倫多", "job_type": "contract"}`

## 072 · args

- **user**: Query employees: department Finance, location London.
- **assistant → query_database** `{"table": "employees", "filters": {"department": "Finance", "location": "London"}}`

## 073 · ambiguous

- **user**: 有沒有資料科學家的工作？
- **assistant**: 好的，請問要找哪個城市或國家的職缺？

## 074 · ambiguous

- **user**: 有沒有UX 設計師的工作？
- **assistant**: 好的，請問要找哪個城市或國家的職缺？

## 075 · single

- **user**: Find product manager jobs in Singapore.
- **assistant → search_jobs** `{"query": "product manager", "location": "Singapore"}`

## 076 · args

- **user**: Search current USD to SGD exchange rate and return 8 results.
- **assistant → search_web** `{"query": "current USD to SGD exchange rate", "num_results": 8}`

## 077 · single

- **user**: Find data analyst intern jobs in London.
- **assistant → search_jobs** `{"query": "data analyst intern", "location": "London", "job_type": "internship"}`

## 078 · ambiguous

- **user**: Look for data analyst intern openings.
- **assistant**: Sure. Which city or country should I search for data analyst intern roles in?

## 079 · single

- **user**: Search for backend developer positions located in Taipei.
- **assistant → search_jobs** `{"query": "backend developer", "location": "Taipei"}`

## 080 · multistep

- **user**: What's the quarter-over-quarter sales growth for North America from Q2 to Q3 2025?
- **assistant → query_database** `{"table": "sales", "filters": {"region": "North America", "quarter": "Q2", "year": 2025}}`
- **tool**: {"rows": [{"region": "North America", "quarter": "Q2", "year": 2025, "revenue": 77000}]}
- **assistant → query_database** `{"table": "sales", "filters": {"region": "North America", "quarter": "Q3", "year": 2025}}`
- **tool**: {"rows": [{"region": "North America", "quarter": "Q3", "year": 2025, "revenue": 179000}]}
- **assistant → calculate** `{"expression": "(179000 - 77000) / 77000 * 100"}`

## 081 · single

- **user**: 幫我找深圳的數據分析實習職缺
- **assistant → search_jobs** `{"query": "數據分析實習", "location": "深圳", "job_type": "internship"}`

## 082 · single

- **user**: Find software engineer intern jobs in Taipei.
- **assistant → search_jobs** `{"query": "software engineer intern", "location": "Taipei", "job_type": "internship"}`

## 083 · single

- **user**: Show me 5 shipped orders from the database.
- **assistant → query_database** `{"table": "orders", "filters": {"status": "shipped"}, "limit": 5}`

## 084 · args

- **user**: Give me the top 6 search results for who won the 2026 Australian Open.
- **assistant → search_web** `{"query": "who won the 2026 Australian Open", "num_results": 6}`

## 085 · single

- **user**: What is 258 times 43?
- **assistant → calculate** `{"expression": "258 * 43"}`

## 086 · single

- **user**: Split a 120 dollar bill among 5 people.
- **assistant → calculate** `{"expression": "120 / 5"}`

## 087 · single

- **user**: Query the database: APAC region sales, Q3 of 2024.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "APAC", "quarter": "Q3", "year": 2024}}`

## 088 · no_tool

- **user**: 用一句話解釋 SQL JOIN
- **assistant**: SQL JOIN is combining rows from two tables based on a related column.

## 089 · args

- **user**: I only want contract work: UX designer, based in Berlin.
- **assistant → search_jobs** `{"query": "UX designer", "location": "Berlin", "job_type": "contract"}`

## 090 · ambiguous

- **user**: Any UX designer positions?
- **assistant**: Sure. Which city or country should I search for UX designer roles in?

## 091 · ambiguous

- **user**: Find backend developer jobs.
- **assistant**: Sure. Which city or country should I search for backend developer roles in?

## 092 · single

- **user**: What is the square root of 1089?
- **assistant → calculate** `{"expression": "sqrt(1089)"}`

## 093 · args

- **user**: I only want internship work: UX designer, based in Berlin.
- **assistant → search_jobs** `{"query": "UX designer", "location": "Berlin", "job_type": "internship"}`

## 094 · no_tool

- **user**: Write a haiku about a robot.
- **assistant**: Here's a haiku about a robot:
A robot in the light,
a quiet moment passes,
the day breathes again.

## 095 · args

- **user**: A $444 item has 5% tax. What's the total?
- **assistant → calculate** `{"expression": "444 * (1 + 5 / 100)"}`

## 096 · args

- **user**: 幫我搜尋多倫多的實習機器學習工程師
- **assistant → search_jobs** `{"query": "機器學習工程師", "location": "多倫多", "job_type": "internship"}`

## 097 · args

- **user**: What is 80 times 280?
- **assistant → calculate** `{"expression": "80 * 280"}`

## 098 · recovery

- **user**: Read notes/meeting_0502.txt.
- **assistant → read_file** `{"path": "notes/meeting_0502.txt"}`
- **tool**: {"error": "file_not_found", "path": "notes/meeting_0502.txt"}
- **assistant**: I couldn't find notes/meeting_0502.txt. Could you check the path or tell me where the file is saved?

## 099 · single

- **user**: Split a 261 dollar bill among 8 people.
- **assistant → calculate** `{"expression": "261 / 8"}`

