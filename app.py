import streamlit as st
import pandas as pd
import plotly.express as px

#  PAGE CONFIG 
st.set_page_config(
    page_title="Financial AI Chatbot",
    page_icon="💬",
    layout="wide"
)

# LOAD DATA 
@st.cache_data
def load_data():
    df = pd.read_csv("all_companies_financial_data.csv")
    df.rename(columns={
        'Total Revenue ($M)': 'Total Revenue',
        'Net Income ($M)': 'Net Income',
        'Total Assets ($M)': 'Total Assets',
        'Total Liabilities ($M)': 'Total Liabilities',
        'Cash Flow from Operating Activities ($M)': 'Cash Flow'
    }, inplace=True)
    return df

df = load_data()
companies = sorted(df['Company'].unique())
years = sorted(df['Fiscal Year'].unique())

# HELPER FUNCTIONS 
def get_metric(company, year, metric):
    result = df[(df['Company'] == company) & (df['Fiscal Year'] == year)]
    if result.empty:
        return None
    return result[metric].iloc[0]

def format_money(value):
    if value is None:
        return "Data not available"
    return f"${value:,.1f} Million"

def get_profit_margin(company, year):
    revenue = get_metric(company, year, 'Total Revenue')
    net_income = get_metric(company, year, 'Net Income')
    if revenue is None or net_income is None:
        return None
    return (net_income / revenue) * 100

def get_yoy_growth(company, metric, year):
    company_years = sorted(df[df['Company'] == company]['Fiscal Year'].unique())
    if year not in company_years:
        return "Data not available"
    idx = company_years.index(year)
    if idx == 0:
        return "No previous year data available to compare"
    prev_year = company_years[idx - 1]
    curr_val = get_metric(company, year, metric)
    prev_val = get_metric(company, prev_year, metric)
    if curr_val is None or prev_val is None or prev_val == 0:
        return "Data not available"
    growth = ((curr_val - prev_val) / prev_val) * 100
    direction = "increased" if growth > 0 else "decreased"
    return f"{direction} by {abs(growth):.1f}% (from {prev_year} to {year})"

def compare_companies(metric, company_list, year):
    values = {}
    for company in company_list:
        if metric == 'Profit Margin':
            val = get_profit_margin(company, year)
        else:
            val = get_metric(company, year, metric)
        if val is None:
            return f"Data not available for {company} in {year}"
        values[company] = val

    sorted_companies = sorted(values.items(), key=lambda x: x[1], reverse=True)
    lines = [f"**{metric} comparison for {year}:**"]
    for name, val in sorted_companies:
        if metric == 'Profit Margin':
            lines.append(f"- {name}: {val:.1f}%")
        else:
            lines.append(f"- {name}: ${val:,.1f}M")
    winner = sorted_companies[0][0]
    lines.append(f"\n**{winner}** leads in {metric.lower()} for {year}.")
    return "\n".join(lines)

# QUERY PARSER 
def find_in_query(query, options):
    found = [opt for opt in options if opt.lower() in query]
    return found

def extract_year(query):
    for y in years:
        if str(y) in query:
            return y
    return years[-1]  # default to latest year

def chatbot_response(user_query):
    query = user_query.lower().strip()
    matched_companies = find_in_query(query, companies)
    year = extract_year(query)

    is_compare = "compare" in query or " vs " in query or "versus" in query
    is_growth = "growth" in query or "grew" in query or "grow" in query
    is_margin = "margin" in query
    is_revenue = "revenue" in query or "sales" in query
    is_income = "net income" in query or "profit" in query and not is_margin
    is_assets = "assets" in query
    is_liabilities = "liabilities" in query
    is_cashflow = "cash flow" in query or "cash" in query

    # Comparison queries
    if is_compare and len(matched_companies) >= 2:
        if is_margin:
            return compare_companies('Profit Margin', matched_companies, year)
        elif is_income:
            return compare_companies('Net Income', matched_companies, year)
        elif is_assets:
            return compare_companies('Total Assets', matched_companies, year)
        elif is_cashflow:
            return compare_companies('Cash Flow', matched_companies, year)
        else:
            return compare_companies('Total Revenue', matched_companies, year)

    if not matched_companies:
        return ("I couldn't find a company in your question. "
                f"I have data for: **{', '.join(companies)}**.\n\n"
                "Try something like *'What is Apple's revenue in 2025?'*")

    company = matched_companies[0]

    if is_growth:
        metric = 'Net Income' if is_income else 'Total Revenue'
        return f"{company}'s {metric.lower()} {get_yoy_growth(company, metric, year)}"

    if is_margin:
        margin = get_profit_margin(company, year)
        if margin is None:
            return "Data not available"
        return f"{company}'s profit margin in {year} is approximately **{margin:.1f}%**"

    if is_revenue:
        return f"{company}'s revenue in {year} is **{format_money(get_metric(company, year, 'Total Revenue'))}**"

    if is_income:
        return f"{company}'s net income in {year} is **{format_money(get_metric(company, year, 'Net Income'))}**"

    if is_assets:
        return f"{company}'s total assets in {year} are **{format_money(get_metric(company, year, 'Total Assets'))}**"

    if is_liabilities:
        return f"{company}'s total liabilities in {year} are **{format_money(get_metric(company, year, 'Total Liabilities'))}**"

    if is_cashflow:
        return f"{company}'s cash flow from operations in {year} is **{format_money(get_metric(company, year, 'Cash Flow'))}**"

    # Fallback: give a mini summary for the company
    rev = format_money(get_metric(company, year, 'Total Revenue'))
    ni = format_money(get_metric(company, year, 'Net Income'))
    return (f"Here's a quick snapshot of **{company}** in {year}:\n\n"
            f"- Revenue: {rev}\n- Net Income: {ni}\n\n"
            "You can also ask about growth, profit margin, assets, liabilities, or cash flow.")

#  SIDEBAR 
with st.sidebar:
    st.header(" About this Bot")
    st.markdown(
        "This AI chatbot answers questions about the financial performance "
        f"of **{', '.join(companies)}** ({min(years)}–{max(years)})."
    )
    st.divider()
    st.subheader("Try asking:")
    example_questions = [
        "What is Apple's revenue in 2025?",
        "Compare Microsoft and Tesla net income in 2025",
        "How has Tesla's revenue grown?",
        "What is Microsoft's profit margin?",
        "What are Apple's total assets in 2024?",
    ]
    for q in example_questions:
        if st.button(q, use_container_width=True):
            st.session_state.pending_query = q

    st.divider()
    st.subheader(" Revenue Overview")
    fig = px.bar(
        df, x="Fiscal Year", y="Total Revenue", color="Company",
        barmode="group", labels={"Total Revenue": "Revenue ($M)"}
    )
    fig.update_layout(height=300, margin=dict(l=10, r=10, t=30, b=10))
    st.plotly_chart(fig, use_container_width=True)

    with st.expander("View raw data"):
        st.dataframe(df, use_container_width=True, hide_index=True)

#  MAIN CHAT UI 
st.title(" Financial AI Chatbot")
st.caption(f"Ask me anything about {', '.join(companies)}'s financials ({min(years)}–{max(years)})")

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content":
            "Hi! 👋 I can answer questions about revenue, net income, profit margin, "
            "assets, liabilities, and cash flow for Microsoft, Apple, and Tesla. "
            "Try one of the example questions in the sidebar, or type your own!"}
    ]

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Handle sidebar example button clicks
prompt = None
if "pending_query" in st.session_state:
    prompt = st.session_state.pending_query
    del st.session_state.pending_query

# Handle typed input
typed_prompt = st.chat_input("Ask about revenue, net income, growth, comparisons...")
if typed_prompt:
    prompt = typed_prompt

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        response = chatbot_response(prompt)
        st.markdown(response)

    st.session_state.messages.append({"role": "assistant", "content": response})
    st.rerun()
