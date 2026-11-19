# Review sample (100 random training rows)

Mark each row OK / FIX in the last column of review_log.csv.

## 000 · single

- **user**: 幫我找深圳的數據分析實習職缺
- **assistant → search_jobs** `{"query": "數據分析實習", "location": "深圳", "job_type": "internship"}`

## 001 · single

- **user**: What is 471 times 323?
- **assistant → calculate** `{"expression": "471 * 323"}`

## 002 · args

- **user**: What is 356 times 453?
- **assistant → calculate** `{"expression": "356 * 453"}`

## 003 · recovery

- **user**: 幫我找柏林的數據分析實習職缺
- **assistant → search_jobs** `{"query": "數據分析實習", "location": "柏林", "job_type": "internship"}`
- **tool**: {"error": "rate_limited", "message": "Too many requests, please retry."}
- **assistant → search_jobs** `{"query": "數據分析實習", "location": "柏林", "job_type": "internship"}`

## 004 · recovery

- **user**: Are there any machine learning engineer openings in Tokyo?
- **assistant → search_jobs** `{"query": "machine learning engineer", "location": "Tokyo"}`
- **tool**: {"error": "rate_limited", "message": "Too many requests, please retry."}
- **assistant → search_jobs** `{"query": "machine learning engineer", "location": "Tokyo"}`

## 005 · args

- **user**: Split a 380 dollar bill among 7 people.
- **assistant → calculate** `{"expression": "380 / 7"}`

## 006 · recovery

- **user**: Are there any software engineer intern openings in Toronto?
- **assistant → search_jobs** `{"query": "software engineer intern", "location": "Toronto", "job_type": "internship"}`
- **tool**: {"error": "rate_limited", "message": "Too many requests, please retry."}
- **assistant → search_jobs** `{"query": "software engineer intern", "location": "Toronto", "job_type": "internship"}`

## 007 · args

- **user**: Look for part-time AI intern roles in Taipei.
- **assistant → search_jobs** `{"query": "AI intern", "location": "Taipei", "job_type": "part_time"}`

## 008 · recovery

- **user**: What is 267 × 484?
- **assistant → calculate** `{"expression": "267 × 484"}`
- **tool**: {"error": "invalid_expression", "message": "unsupported symbol '\u00d7'"}
- **assistant → calculate** `{"expression": "267 * 484"}`

## 009 · single

- **user**: Are there any UX designer openings in New York?
- **assistant → search_jobs** `{"query": "UX designer", "location": "New York"}`

## 010 · args

- **user**: Query orders where status is shipped, limit 10.
- **assistant → query_database** `{"table": "orders", "filters": {"status": "shipped"}, "limit": 10}`

## 011 · args

- **user**: 幫我搜尋多倫多的兼職軟體工程實習
- **assistant → search_jobs** `{"query": "軟體工程實習", "location": "多倫多", "job_type": "part_time"}`

## 012 · args

- **user**: Query employees: department Engineering, location Shenzhen.
- **assistant → query_database** `{"table": "employees", "filters": {"department": "Engineering", "location": "Shenzhen"}}`

## 013 · multistep

- **user**: Search product manager jobs in Taipei, then calculate how many I can apply to if I do 40% of them.
- **assistant → search_jobs** `{"query": "product manager", "location": "Taipei"}`
- **tool**: {"total_results": 12, "results": ["product manager #1", "product manager #2", "product manager #3"]}
- **assistant → calculate** `{"expression": "12 * 0.4"}`
- **tool**: {"result": 4.8}
- **assistant**: I found 12 product manager listings in Taipei. 40% of them is 4.8.

## 014 · single

- **user**: Get the first 20 orders with status pending.
- **assistant → query_database** `{"table": "orders", "filters": {"status": "pending"}, "limit": 20}`

## 015 · single

- **user**: What does projects/alpha/README.md say?
- **assistant → read_file** `{"path": "projects/alpha/README.md"}`

## 016 · single

- **user**: Split a 40 dollar bill among 8 people.
- **assistant → calculate** `{"expression": "40 / 8"}`

## 017 · single

- **user**: Find machine learning engineer jobs in London.
- **assistant → search_jobs** `{"query": "machine learning engineer", "location": "London"}`

## 018 · single

- **user**: 幫我找倫敦的軟體工程實習職缺
- **assistant → search_jobs** `{"query": "軟體工程實習", "location": "倫敦", "job_type": "internship"}`

## 019 · single

- **user**: Search for backend developer positions located in Taipei.
- **assistant → search_jobs** `{"query": "backend developer", "location": "Taipei"}`

## 020 · args

- **user**: 幫我搜尋東京的約聘AI 實習
- **assistant → search_jobs** `{"query": "AI 實習", "location": "東京", "job_type": "contract"}`

## 021 · args

- **user**: Give me the top 3 search results for OpenAI latest model announcement.
- **assistant → search_web** `{"query": "OpenAI latest model announcement", "num_results": 3}`

## 022 · args

- **user**: Which monitors are in stock? Check the product database.
- **assistant → query_database** `{"table": "products", "filters": {"category": "monitors", "in_stock": true}}`

## 023 · single

- **user**: A $118 item has 12% tax. What's the total?
- **assistant → calculate** `{"expression": "118 * (1 + 12 / 100)"}`

## 024 · args

- **user**: What is 251 times 430?
- **assistant → calculate** `{"expression": "251 * 430"}`

## 025 · single

- **user**: 計算 140 加 169 再乘以 3
- **assistant → calculate** `{"expression": "(140 + 169) * 3"}`

## 026 · args

- **user**: A $137 item has 5% tax. What's the total?
- **assistant → calculate** `{"expression": "137 * (1 + 5 / 100)"}`

## 027 · single

- **user**: Query orders where status is shipped, limit 10.
- **assistant → query_database** `{"table": "orders", "filters": {"status": "shipped"}, "limit": 10}`

## 028 · single

- **user**: Which laptops are in stock? Check the product database.
- **assistant → query_database** `{"table": "products", "filters": {"category": "laptops", "in_stock": true}}`

## 029 · single

- **user**: Are there any machine learning engineer openings in Berlin?
- **assistant → search_jobs** `{"query": "machine learning engineer", "location": "Berlin"}`

## 030 · recovery

- **user**: What is 29 × 287?
- **assistant → calculate** `{"expression": "29 × 287"}`
- **tool**: {"error": "invalid_expression", "message": "unsupported symbol '\u00d7'"}
- **assistant → calculate** `{"expression": "29 * 287"}`

## 031 · ambiguous

- **user**: What's 20% of it?
- **assistant**: What's the amount you want me to use?

## 032 · ambiguous

- **user**: What's hiring in Sydney?
- **assistant**: Happy to. What kind of role are you looking for in Sydney?

## 033 · single

- **user**: Search the web for recent news about TSMC.
- **assistant → search_web** `{"query": "recent news about TSMC"}`

## 034 · ambiguous

- **user**: Open my notes.
- **assistant**: Which notes file do you mean? Please share the file path.

## 035 · ambiguous

- **user**: Any product manager positions?
- **assistant**: Sure. Which city or country should I search for product manager roles in?

## 036 · args

- **user**: Give me the top 7 search results for newest Python release.
- **assistant → search_web** `{"query": "newest Python release", "num_results": 7}`

## 037 · args

- **user**: What is 182 times 217?
- **assistant → calculate** `{"expression": "182 * 217"}`

## 038 · single

- **user**: From our sales table, show APAC Q4 2026.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "APAC", "quarter": "Q4", "year": 2026}}`

## 039 · args

- **user**: Give me the top 2 search results for best reviewed ramen in Tokyo 2026.
- **assistant → search_web** `{"query": "best reviewed ramen in Tokyo 2026", "num_results": 2}`

## 040 · single

- **user**: Look up in-stock monitors in our inventory database.
- **assistant → query_database** `{"table": "products", "filters": {"category": "monitors", "in_stock": true}}`

## 041 · recovery

- **user**: Read drafts/cover_letter.txt.
- **assistant → read_file** `{"path": "drafts/cover_letter.txt"}`
- **tool**: {"error": "file_not_found", "path": "drafts/cover_letter.txt"}
- **assistant**: I couldn't find drafts/cover_letter.txt. Could you check the path or tell me where the file is saved?

## 042 · single

- **user**: What's the current USD to SGD exchange rate?
- **assistant → search_web** `{"query": "current USD to SGD exchange rate"}`

## 043 · multistep

- **user**: Compare APAC sales between Q1 and Q2 2025 and tell me the growth rate.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "APAC", "quarter": "Q1", "year": 2025}}`
- **tool**: {"rows": [{"region": "APAC", "quarter": "Q1", "year": 2025, "revenue": 428000}]}
- **assistant → query_database** `{"table": "sales", "filters": {"region": "APAC", "quarter": "Q2", "year": 2025}}`
- **tool**: {"rows": [{"region": "APAC", "quarter": "Q2", "year": 2025, "revenue": 94000}]}
- **assistant → calculate** `{"expression": "(94000 - 428000) / 428000 * 100"}`

## 044 · args

- **user**: List employees in Engineering based in London.
- **assistant → query_database** `{"table": "employees", "filters": {"department": "Engineering", "location": "London"}}`

## 045 · args

- **user**: Split a 278 dollar bill among 9 people.
- **assistant → calculate** `{"expression": "278 / 9"}`

## 046 · args

- **user**: I only want full-time work: data analyst intern, based in London.
- **assistant → search_jobs** `{"query": "data analyst intern", "location": "London", "job_type": "full_time"}`

## 047 · args

- **user**: Which laptops are in stock? Check the product database.
- **assistant → query_database** `{"table": "products", "filters": {"category": "laptops", "in_stock": true}}`

## 048 · recovery

- **user**: What is 446 × 362?
- **assistant → calculate** `{"expression": "446 × 362"}`
- **tool**: {"error": "invalid_expression", "message": "unsupported symbol '\u00d7'"}
- **assistant → calculate** `{"expression": "446 * 362"}`

## 049 · single

- **user**: Find data analyst intern jobs in Shenzhen.
- **assistant → search_jobs** `{"query": "data analyst intern", "location": "Shenzhen", "job_type": "internship"}`

## 050 · recovery

- **user**: Search for machine learning engineer positions located in Berlin.
- **assistant → search_jobs** `{"query": "machine learning engineer", "location": "Berlin"}`
- **tool**: {"error": "rate_limited", "message": "Too many requests, please retry."}
- **assistant → search_jobs** `{"query": "machine learning engineer", "location": "Berlin"}`

## 051 · args

- **user**: Give me the top 8 search results for OpenAI latest model announcement.
- **assistant → search_web** `{"query": "OpenAI latest model announcement", "num_results": 8}`

## 052 · args

- **user**: What's 20% of 227?
- **assistant → calculate** `{"expression": "227 * 20 / 100"}`

## 053 · single

- **user**: A $304 item has 15% tax. What's the total?
- **assistant → calculate** `{"expression": "304 * (1 + 15 / 100)"}`

## 054 · multistep

- **user**: Compare EMEA sales between Q1 and Q2 2026 and tell me the growth rate.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "EMEA", "quarter": "Q1", "year": 2026}}`
- **tool**: {"rows": [{"region": "EMEA", "quarter": "Q1", "year": 2026, "revenue": 16000}]}
- **assistant → query_database** `{"table": "sales", "filters": {"region": "EMEA", "quarter": "Q2", "year": 2026}}`
- **tool**: {"rows": [{"region": "EMEA", "quarter": "Q2", "year": 2026, "revenue": 174000}]}
- **assistant → calculate** `{"expression": "(174000 - 16000) / 16000 * 100"}`
- **tool**: {"result": 987.5}
- **assistant**: EMEA revenue went from 16000 in Q1 to 174000 in Q2 2026, a growth rate of 987.5%.

## 055 · single

- **user**: List employees in Engineering based in Shenzhen.
- **assistant → query_database** `{"table": "employees", "filters": {"department": "Engineering", "location": "Shenzhen"}}`

## 056 · args

- **user**: I only want part-time work: product manager, based in Shenzhen.
- **assistant → search_jobs** `{"query": "product manager", "location": "Shenzhen", "job_type": "part_time"}`

## 057 · multistep

- **user**: Compare North America sales between Q1 and Q2 2026 and tell me the growth rate.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "North America", "quarter": "Q1", "year": 2026}}`
- **tool**: {"rows": [{"region": "North America", "quarter": "Q1", "year": 2026, "revenue": 42000}]}
- **assistant → query_database** `{"table": "sales", "filters": {"region": "North America", "quarter": "Q2", "year": 2026}}`

## 058 · single

- **user**: List employees in Finance based in Sydney.
- **assistant → query_database** `{"table": "employees", "filters": {"department": "Finance", "location": "Sydney"}}`

## 059 · recovery

- **user**: What is 26 × 193?
- **assistant → calculate** `{"expression": "26 × 193"}`
- **tool**: {"error": "invalid_expression", "message": "unsupported symbol '\u00d7'"}
- **assistant → calculate** `{"expression": "26 * 193"}`

## 060 · single

- **user**: 上網查一下 OpenAI latest model announcement
- **assistant → search_web** `{"query": "OpenAI latest model announcement"}`

## 061 · ambiguous

- **user**: Query the database.
- **assistant**: Which table do you need (sales, employees, products or orders), and with what filters?

## 062 · no_tool

- **user**: Explain an API in one sentence.
- **assistant**: An API is a defined interface that lets one program request data or actions from another.

## 063 · single

- **user**: Search for data scientist positions located in Singapore.
- **assistant → search_jobs** `{"query": "data scientist", "location": "Singapore"}`

## 064 · args

- **user**: 幫我搜尋多倫多的約聘產品經理
- **assistant → search_jobs** `{"query": "產品經理", "location": "多倫多", "job_type": "contract"}`

## 065 · recovery

- **user**: What is 470 × 404?
- **assistant → calculate** `{"expression": "470 × 404"}`
- **tool**: {"error": "invalid_expression", "message": "unsupported symbol '\u00d7'"}
- **assistant → calculate** `{"expression": "470 * 404"}`

## 066 · single

- **user**: What's the best reviewed ramen in Tokyo 2026?
- **assistant → search_web** `{"query": "best reviewed ramen in Tokyo 2026"}`

## 067 · args

- **user**: What is 192 times 387?
- **assistant → calculate** `{"expression": "192 * 387"}`

## 068 · recovery

- **user**: Get sales for the North America region in Q3.
- **assistant → query_database** `{"table": "sales", "filters": {"area": "North America", "quarter": "Q3"}}`
- **tool**: {"error": "unknown_column", "message": "column 'area' does not exist in sales; columns: region, quarter, year, product"}
- **assistant → query_database** `{"table": "sales", "filters": {"region": "North America", "quarter": "Q3"}}`

## 069 · args

- **user**: 幫我搜尋新加坡的全職數據分析實習
- **assistant → search_jobs** `{"query": "數據分析實習", "location": "新加坡", "job_type": "full_time"}`

## 070 · multistep

- **user**: Compare APAC sales between Q1 and Q2 2026 and tell me the growth rate.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "APAC", "quarter": "Q1", "year": 2026}}`
- **tool**: {"rows": [{"region": "APAC", "quarter": "Q1", "year": 2026, "revenue": 443000}]}
- **assistant → query_database** `{"table": "sales", "filters": {"region": "APAC", "quarter": "Q2", "year": 2026}}`

## 071 · args

- **user**: Search current USD to SGD exchange rate and return 5 results.
- **assistant → search_web** `{"query": "current USD to SGD exchange rate", "num_results": 5}`

## 072 · no_tool

- **user**: What is Git branching?
- **assistant**: Git branching is keeping separate lines of development that can later be merged.

## 073 · args

- **user**: List employees in Engineering based in Tokyo.
- **assistant → query_database** `{"table": "employees", "filters": {"department": "Engineering", "location": "Tokyo"}}`

## 074 · single

- **user**: 上網查一下 newest Python release
- **assistant → search_web** `{"query": "newest Python release"}`

## 075 · args

- **user**: 幫我搜尋紐約的全職資料科學家
- **assistant → search_jobs** `{"query": "資料科學家", "location": "紐約", "job_type": "full_time"}`

## 076 · single

- **user**: Open ~/Documents/todo.txt and show me what's inside.
- **assistant → read_file** `{"path": "~/Documents/todo.txt"}`

## 077 · single

- **user**: Find machine learning engineer jobs in New York.
- **assistant → search_jobs** `{"query": "machine learning engineer", "location": "New York"}`

## 078 · single

- **user**: Are there any data analyst intern openings in Tokyo?
- **assistant → search_jobs** `{"query": "data analyst intern", "location": "Tokyo", "job_type": "internship"}`

## 079 · args

- **user**: Search today's weather in Taipei and return 8 results.
- **assistant → search_web** `{"query": "today's weather in Taipei", "num_results": 8}`

## 080 · args

- **user**: A $422 item has 20% tax. What's the total?
- **assistant → calculate** `{"expression": "422 * (1 + 20 / 100)"}`

## 081 · args

- **user**: Query employees: department Marketing, location Taipei.
- **assistant → query_database** `{"table": "employees", "filters": {"department": "Marketing", "location": "Taipei"}}`

## 082 · args

- **user**: Which accessories are in stock? Check the product database.
- **assistant → query_database** `{"table": "products", "filters": {"category": "accessories", "in_stock": true}}`

## 083 · single

- **user**: What is the square root of 110224?
- **assistant → calculate** `{"expression": "sqrt(110224)"}`

## 084 · single

- **user**: Open reports/q3_summary.md and show me what's inside.
- **assistant → read_file** `{"path": "reports/q3_summary.md"}`

## 085 · args

- **user**: Who works in the Marketing department at our London office? Check the employee records.
- **assistant → query_database** `{"table": "employees", "filters": {"department": "Marketing", "location": "London"}}`

## 086 · single

- **user**: Search the web for best reviewed ramen in Tokyo 2026.
- **assistant → search_web** `{"query": "best reviewed ramen in Tokyo 2026"}`

## 087 · single

- **user**: Query orders where status is pending, limit 20.
- **assistant → query_database** `{"table": "orders", "filters": {"status": "pending"}, "limit": 20}`

## 088 · single

- **user**: Get the first 5 orders with status shipped.
- **assistant → query_database** `{"table": "orders", "filters": {"status": "shipped"}, "limit": 5}`

## 089 · ambiguous

- **user**: Read my resume.
- **assistant**: Which file is my resume? Please give me its path.

## 090 · ambiguous

- **user**: Find software engineer intern jobs.
- **assistant**: Sure. Which city or country should I search for software engineer intern roles in?

## 091 · recovery

- **user**: Find software engineer intern jobs in Berlin.
- **assistant → search_jobs** `{"query": "software engineer intern", "location": "Berlin", "job_type": "internship"}`
- **tool**: {"error": "rate_limited", "message": "Too many requests, please retry."}
- **assistant → search_jobs** `{"query": "software engineer intern", "location": "Berlin", "job_type": "internship"}`

## 092 · single

- **user**: Pull sales for EMEA in Q2 2025 from the database.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "EMEA", "quarter": "Q2", "year": 2025}}`

## 093 · single

- **user**: Find data scientist jobs in Sydney.
- **assistant → search_jobs** `{"query": "data scientist", "location": "Sydney"}`

## 094 · single

- **user**: From our sales table, show EMEA Q1 2025.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "EMEA", "quarter": "Q1", "year": 2025}}`

## 095 · args

- **user**: Query the database: North America region sales, Q3 of 2025.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "North America", "quarter": "Q3", "year": 2025}}`

## 096 · single

- **user**: Pull sales for North America in Q4 2024 from the database.
- **assistant → query_database** `{"table": "sales", "filters": {"region": "North America", "quarter": "Q4", "year": 2024}}`

## 097 · args

- **user**: What is the square root of 17956?
- **assistant → calculate** `{"expression": "sqrt(17956)"}`

## 098 · single

- **user**: Query employees: department Marketing, location Tokyo.
- **assistant → query_database** `{"table": "employees", "filters": {"department": "Marketing", "location": "Tokyo"}}`

## 099 · single

- **user**: Query employees: department Engineering, location Berlin.
- **assistant → query_database** `{"table": "employees", "filters": {"department": "Engineering", "location": "Berlin"}}`

