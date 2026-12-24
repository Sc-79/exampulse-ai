import streamlit as st
import requests
import pandas as pd
import plotly.express as px

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="ExamPulse AI", layout="wide")
st.title("🎯 ExamPulse AI — Exam Question & Topic Predictor")
st.caption("Upload past 5 years' exam PDFs to discover high-probability topics and model questions.")

with st.sidebar:
    st.header("1. Upload Past Paper (PDF)")
    year = st.number_input("Exam Year", min_value=2010, max_value=2026, value=2025)
    uploaded_file = st.file_uploader("Choose PDF file", type=["pdf"])

    if st.button("Process & Index PDF"):
        if uploaded_file:
            with st.spinner("Extracting and indexing questions..."):
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                data = {"year": year}
                res = requests.post(f"{API_URL}/upload-pdf", files=files, data=data)
                if res.status_code == 200:
                    st.success(f"Indexed {res.json()['indexed_in_db']} questions for {year}!")
                else:
                    st.error(res.text)
        else:
            st.warning("Please upload a PDF file first.")

st.header("2. Generate Prediction Report")
exam_name = st.text_input("Target Exam Name", value="GATE CS")

if st.button("Analyze & Predict High-Probability Topics"):
    with st.spinner("AI Agent is analyzing recurring concepts..."):
        res = requests.post(f"{API_URL}/predict", params={"exam_name": exam_name})
        if res.status_code == 200:
            report = res.json()
            st.metric("Total Questions Analyzed", report["total_questions_analyzed"])

            col1, col2 = st.columns([3, 2])
            with col1:
                st.subheader("Top High-Probability Topics")
                df = pd.DataFrame(report["top_predicted_topics"])
                fig = px.bar(
                    df,
                    x="weightage_score",
                    y="topic",
                    color="trend",
                    orientation="h",
                    title="Topic Priority Score (0-100)",
                )
                st.plotly_chart(fig, use_container_width=True)

            with col2:
                st.subheader("Study Strategy")
                st.info(report["study_strategy"])

            st.subheader("Predicted Model Questions")
            for idx, q in enumerate(report["predicted_questions"], 1):
                st.markdown(f"**{idx}.** {q}")
        else:
            st.error(res.text)