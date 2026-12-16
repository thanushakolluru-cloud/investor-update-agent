"""Streamlit demo UI. Run: streamlit run app.py"""
import streamlit as st

from agent import draft_update, log_reaction
from memory import reflect_lessons

INVESTORS = {
    "Priya Nair": "Northwind Capital",
    "Daniel Brooks": "Lakeview Ventures",
    "Meera Shah": "Orchid Partners",
    "Tom Reyes": "Summit Angels",
}
DEFAULT_METRICS = (
    "MRR $48k (+9% vs last month)\nChurn 2.1% (down from 2.8%)\n"
    "Cash runway 14 months\nHired 2 engineers\nLaunched analytics module\n"
    "Raising next round in Q2"
)

st.set_page_config(page_title="InvestorMemory", page_icon="📈", layout="centered")
st.title("InvestorMemory")
st.caption("An investor update agent that remembers what each investor cares about.")

with st.sidebar:
    st.header("Demo controls")
    use_memory = st.toggle("Use Hindsight memory", value=True)
    st.caption("Turn this off to show the generic 'before' update.")
    if st.button("What has the agent learned?"):
        with st.spinner("Reflecting on all investors..."):
            st.info(reflect_lessons())

st.subheader("1. Draft this month's update")
investor = st.selectbox("Investor", list(INVESTORS))
firm = INVESTORS[investor]
st.caption(f"Firm: {firm}")
month = st.text_input("Month", value="December 2026")
metrics = st.text_area("This month's metrics", value=DEFAULT_METRICS, height=140)

if st.button("Draft update", type="primary"):
    with st.spinner("Recalling this investor and drafting..."):
        draft, memories = draft_update(investor, firm, month, metrics, use_memory)
    st.session_state["draft"] = draft
    st.session_state["memories"] = memories
    st.session_state["last"] = (investor, firm, month)

if "draft" in st.session_state:
    st.markdown("**Draft update**")
    st.write(st.session_state["draft"])
    with st.expander(f"Memories used ({len(st.session_state['memories'])})"):
        for memory in st.session_state["memories"]:
            st.write(f"- {memory}")

    st.subheader("2. Log the investor's reaction (teach the agent)")
    topic = st.text_input("Main topic of this update", value="customer churn")
    reaction = st.text_input("How did the investor react?", value="Replied quickly and asked about churn")
    style_note = st.text_input("Style note", value="Prefers short updates with exact numbers")
    if st.button("Save reaction to memory"):
        last_investor, last_firm, last_month = st.session_state["last"]
        log_reaction(last_investor, last_firm, last_month, topic, reaction, style_note)
        st.success("Saved. The next update will use this lesson.")
