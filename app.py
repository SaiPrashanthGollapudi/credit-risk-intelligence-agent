import streamlit as st
import pandas as pd
import joblib

# Load the trained model
model = joblib.load("models/logistic_model.pkl")

st.title("Credit Risk AI Assistant")

# User Inputs
years_in_job = st.number_input("Years in Job", value=5)
age = st.number_input("Age", min_value=21, max_value=60, value=30)
monthly_income = st.number_input("Monthly Income", value=50000)
loan_amount = st.number_input("Loan Amount", value=500000)
bureau_score = st.number_input("Bureau Score", value=750)
existing_emi = st.number_input("Existing EMI", value=10000)
delinquencies = st.number_input("Delinquencies", value=0)

# Derived Feature
foir = (existing_emi / monthly_income) * 100

# Predict Button
if st.button("Predict Credit Risk"):
    input_data = pd.DataFrame([{
        "years_in_job": years_in_job,
        "age": age,
        "monthly_income": monthly_income,
        "loan_amount": loan_amount,
        "bureau_score": bureau_score,
        "existing_emi": existing_emi,
        "delinquencies": delinquencies,
        "foir": foir
    }])

    # Prediction
    prediction = model.predict(input_data)

    # Probabilities
    probabilities = model.predict_proba(input_data)

    predicted_class = prediction[0]
    pd_probability = probabilities[0][1]

    st.subheader("Prediction Result")
    st.write(f"Probability of Default: {pd_probability:.2%}")

    if predicted_class == 1:
        st.error("🔴 High Risk Customer")
    else:
        st.success("🟢 Low Risk Customer")
