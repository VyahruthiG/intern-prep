# Agent test results

Model: openai/gpt-oss-20b. Run on 2027-01-01 02:02.

**Passed 5 of 6 tests run** (3 skipped, 1 errors).

| # | Type | Question | Result | Tools used | Pages retrieved | Problems |
|---|---|---|---|---|---|---|
| 1 | document | What are the five basic safety rules for hand and power tools? | PASS | search_documents, search_documents | 5, 6, 8 | - |
| 2 | document | What safety precautions apply to using jacks? | SKIPPED | - | - | expected answer not filled in |
| 3 | document | What precautions apply when using abrasive wheels? | SKIPPED | - | - | expected answer not filled in |
| 4 | follow-up | How many rules did you just list? | PASS | none | none | - |
| 5 | follow-up | And what about electric tools? | SKIPPED | - | - | expected answer not filled in |
| 6 | calculation | What is 234 * 17? | PASS | calculate | none | - |
| 7 | both | According to the document, how many basic safety rules are there for hand and power tools? Multiply that number by 12. | PASS | search_documents, calculate | 5, 6, 8 | - |
| 8 | sensor+calc | How many degrees colder is the server room than the kitchen? | FAIL | get_sensor_reading | none | tool calculate was not used; answer is missing: 6.0 / 6 degrees / 6° / 6 ° / six degrees |
| 9 | not in doc | How many workers were injured by hand tools in 2019? | ERROR | - | - | Rate limit reached. Wait a minute and try again. |
| 10 | calculation | What is 15% of 2340? | PASS | calculate, calculate | none | - |
