import streamlit as st
import os
from dotenv import load_dotenv
from tavily import TavilyClient
from google import genai

# ----------------- OPTIONAL LOCAL SUPPORT -----------------
# Safe to keep: ignored on Streamlit Cloud, useful locally
load_dotenv()

# ----------------- LOAD SECRETS -----------------
GEMINI_API_KEY = st.secrets.get("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY")
TAVILY_API_KEY = st.secrets.get("TAVILY_API_KEY") or os.getenv("TAVILY_API_KEY")

if not GEMINI_API_KEY:
    st.error("❌ GEMINI_API_KEY is not set. Add it to Streamlit Secrets or .env")
    st.stop()

if not TAVILY_API_KEY:
    st.error("❌ TAVILY_API_KEY is not set. Add it to Streamlit Secrets or .env")
    st.stop()

# ----------------- INITIALIZE CLIENTS -----------------
client = genai.Client(api_key=GEMINI_API_KEY)
tavily = TavilyClient(api_key=TAVILY_API_KEY)

MODEL_NAME = "models/gemini-2.5-flash"

# ----------------- STREAMLIT CONFIG -----------------
st.set_page_config(
    page_title="Metal Market Intelligence AI",
    page_icon="🔶",
    layout="centered"
)

st.title("🔶 Metal Market Intelligence (GenAI)")
st.caption("Auto-search & summarize last week’s metal market updates")

# ----------------- METALS CONFIG -----------------
AVAILABLE_METALS = [
    "Copper",
    "Zinc",
    "Aluminum",
    "Iron Ore",
    "Steel",
    "Nickel",
    "Lead",
    "Silver"
]

# ----------------- UI -----------------
metals = st.multiselect(
    "Select metals",
    AVAILABLE_METALS,
    default=["Copper"]
)

# ----------------- GEMINI CALL -----------------
def gemini_call(prompt: str) -> str:
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"⚠️ Gemini error: {e}"

# ----------------- MAIN LOGIC -----------------
if st.button("🔍 Generate Last Week Intelligence"):
    all_summaries = ""

    with st.spinner("AI searching latest metal updates (news + LinkedIn posts)..."):
        for metal in metals:
            query = f"""
            {metal} market news mining commodities
            last 7 days demand supply prices
            LinkedIn analyst updates
            """

            results = tavily.search(
                query=query,
                max_results=5,
                include_domains=[
                    "linkedin.com",
                    "reuters.com",
                    "mining.com",
                    "bloomberg.com"
                ]
            )

            combined_articles = ""
            for r in results.get("results", []):
                combined_articles += r.get("content", "") + "\n"

            prompt = f"""
You are a commodities market analyst.

Analyze the following combined articles about {metal} from the past 7 days.

Provide:
1. Overall market sentiment (Bullish / Bearish / Neutral)
2. Key demand drivers
3. Key supply factors
4. Price or cost signals
5. Why this matters for a large mining company

Limit to 150 words.

Articles:
{combined_articles}
"""

            summary = gemini_call(prompt)

            st.subheader(f"🔹 {metal} Summary")
            st.write(summary)

            all_summaries += f"\n### {metal}\n{summary}\n"

    with st.spinner("Generating executive weekly report..."):
        final_prompt = f"""
Create a Weekly Metal Market Intelligence Report using the summaries below.

Include:
1. Executive Summary
2. Metal-wise sentiment
3. Key trends
4. Risks
5. Opportunities for a diversified mining company
6. One-line leadership takeaway

Summaries:
{all_summaries}
"""
        final_report = gemini_call(final_prompt)

    st.divider()
    st.subheader("📊 Weekly Executive Report")
    st.markdown(final_report)

    st.download_button(
        "⬇️ Download Report",
        final_report,
        file_name="weekly_metal_market_report.md"
    )
