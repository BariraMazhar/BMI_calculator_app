
import os
import streamlit as st
from groq import Groq

# -------------------------------------------------------
# PAGE CONFIGURATION
# -------------------------------------------------------
st.set_page_config(
    page_title="BMI Calculator",
    page_icon="⚕️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title(" BMI Calculator App ")
st.caption("Check your Body Mass Index (BMI) and get AI-powered insights.")

# -------------------------------------------------------
# SESSION STATE
# -------------------------------------------------------
if "last_bmi" not in st.session_state:
    st.session_state["last_bmi"] = None

# -------------------------------------------------------
# HELPER FUNCTIONS
# -------------------------------------------------------
def create_groq_client():
    """Create Groq LLM client."""
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return None, "GROQ_API_KEY is missing. Set it in Colab secrets."
    try:
        client = Groq(api_key=api_key)
        return client, None
    except Exception as e:
        return None, str(e)

def calculate_bmi(weight_kg, height_cm):
    """Calculate BMI given weight (kg) and height (cm)."""
    height_m = height_cm / 100
    bmi = weight_kg / (height_m ** 2)
    return round(bmi, 2)

def categorize_bmi(bmi):
    """Return the BMI category and color."""
    if bmi < 18.5:
        return "Underweight", "blue"
    elif 18.5 <= bmi < 25:
        return "Normal weight", "green"
    elif 25 <= bmi < 30:
        return "Overweight", "orange"
    else:
        return "Obesity", "red"

# -------------------------------------------------------
# SIDEBAR: BMI TABLE
# -------------------------------------------------------
with st.sidebar:
    st.header("📊 BMI Reference Table")
    st.markdown("""
| BMI Range | Category |
|----------|-----------|
| < 18.5 | Underweight |
| 18.5 – 24.9 | Normal weight |
| 25 – 29.9 | Overweight |
| ≥ 30 | Obesity |
""")

# -------------------------------------------------------
# TABS FOR UI
# -------------------------------------------------------
tab1, tab2 = st.tabs([" BMI Calculator", " AI Explanation"])

# -------------------------------------------------------
# TAB 1: BMI CALCULATOR
# -------------------------------------------------------
with tab1:
    st.subheader("1️⃣ Enter Details")

    col1, col2 = st.columns(2)
    with col1:
        weight = st.number_input("Weight (kg)", min_value=1.0, value=60.0, step=0.1)
    with col2:
        height = st.number_input("Height (cm)", min_value=50.0, value=170.0, step=0.1)

    if st.button("✅ Calculate BMI"):
        bmi_value = calculate_bmi(weight, height)
        category, color = categorize_bmi(bmi_value)

        st.markdown("---")
        st.subheader("📌 Your BMI Result")

        st.markdown(
            f"""
            <div style='padding:15px; border-radius:12px; background-color:#f7f7f7; border-left:8px solid {color};'>
                <h3 style='margin:0;'>Your BMI: <b>{bmi_value}</b></h3>
                <p style='font-size:18px; color:{color};'><b>{category}</b></p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.session_state["last_bmi"] = {
            "weight": weight,
            "height": height,
            "bmi": bmi_value,
            "category": category,
        }

# -------------------------------------------------------
# TAB 2: AI EXPLANATION
# -------------------------------------------------------
with tab2:
    st.subheader("2️⃣ Ask AI to Explain Your BMI")

    if st.session_state["last_bmi"] is None:
        st.info("Calculate your BMI first in the previous tab.")
    else:
        data = st.session_state["last_bmi"]
        default_prompt = (
            f"My weight is {data['weight']} kg and height is {data['height']} cm. "
            f"My BMI is {data['bmi']} and the category is '{data['category']}'. "
            "Explain what this means for my health in simple language."
        )

        user_prompt = st.text_area(
            "Customize your question (optional):",
            value=default_prompt,
            height=140
        )

        if st.button(" Explain My BMI with AI"):
            client, err = create_groq_client()
            if err:
                st.error(f"❌ {err}")
            else:
                with st.spinner("Asking Groq AI..."):
                    try:
                        response = client.chat.completions.create(
                            messages=[{"role": "user", "content": user_prompt}],
                            model="llama-3.3-70b-versatile"
                        )
                        explanation = response.choices[0].message.content
                        st.subheader("AI Explanation")
                        st.write(explanation)
                    except Exception as e:
                        st.error(f"Error contacting Groq API: {e}")

st.caption("Designed with clear UI, friendly messages, and AI-powered insights.")
