import streamlit as st
from predictor import HybridPredictor

# Load the model once using st.cache_resource
@st.cache_resource
def load_predictor():
    return HybridPredictor()

predictor = load_predictor()

st.title("Phishing Email Detector")

st.write("Enter the email content below to classify it as phishing or legitimate.")

email_text = st.text_area("Email Content", height=300)

if st.button("Classify Email"):
    if email_text:
        with st.spinner("Analyzing email..."):
            result = predictor.predict_email(email_text)
        
        st.subheader("Analysis Result")
        
        if result["Final Prediction"] == "Phishing":
            st.error(f"Prediction: {result['Final Prediction']}")
        else:
            st.success(f"Prediction: {result['Final Prediction']}")
            
        st.info(f"Decision Tier: {result['Decision Tier']}")
        st.warning(f"XGBoost Phishing Probability: {result['XGBoost Phishing Probability']}")
        if result['Decision Tier'] == 'Tier 2 (Llama-3)':
            st.info(f"LLM Phishing Probability: {result['LLM Phishing Probability']}")
        
        if result["Final Prediction"] == "Phishing":
            st.subheader("XAI Explanation")
            st.write(result["XAI Explanation"])

    else:
        st.warning("Please enter some email content to analyze.")
