#  Financial AI Chatbot

An interactive chatbot built with Streamlit that answers questions about the
financial performance of **Microsoft, Apple, and Tesla** (2023–2025).

## Features
- Chat-style interface
- Answers about revenue, net income, profit margin, assets, liabilities, and cash flow
- Company comparisons (e.g. "Compare Microsoft and Apple revenue in 2025")
- Year-over-year growth analysis
- Interactive revenue chart in the sidebar

## Tech Stack
- Python
- Streamlit
- Pandas
- Plotly

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
streamlit live: chatbotpy-gzglpiwd5g7weiduhfjnty
test_results.txt 

```txt

BCG Financial Chatbot - Test Results


Test 1: Query - "What is Microsoft's revenue in 2025?"
Result: Microsoft's revenue in 2025 is $281,724.0 Million
Status: PASS

Test 2: Query - "Compare Apple and Tesla revenue in 2025"
Result: Apple has higher Revenue ($416,161.0M) than Tesla ($94,827.0M)
Status: PASS

Test 3: Query - "What is Apple's profit margin?"
Result: Apple's profit margin is approximately 26.9% (based on 2025 data)
Status: PASS

Test 4: Query - "How has Tesla's revenue growth been?"
Result: Tesla's revenue growth: decreased by 2.9%
Status: PASS

Test 5: Query - "What is the weather today?"
Result: Sorry, I can only provide information on predefined queries...
Status: PASS (Error handling works)


All tests passed!
