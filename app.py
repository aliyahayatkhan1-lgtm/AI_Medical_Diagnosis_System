import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

st.set_page_config(
    page_title="AI Medical Diagnosis System",
    page_icon="🏥",
    layout="wide"
)

# --------------------------
# DATABASE
# --------------------------

conn = sqlite3.connect("database.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS patients(
id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT,
age INTEGER,
gender TEXT,
disease TEXT
)
""")

conn.commit()

# --------------------------
# HEADER
# --------------------------

st.markdown("""
<div style='text-align:center;
padding:20px;
background:linear-gradient(90deg,#0f4c81,#1e88e5);
border-radius:10px;
color:white;'>

<h1>🏥 AI-Powered Medical Diagnosis System</h1>
<h4>Healthcare Analytics & Disease Prediction Dashboard</h4>

</div>
""", unsafe_allow_html=True)
st.markdown("---")

# --------------------------
# SIDEBAR
# --------------------------

st.sidebar.header("Patient Details")

name = st.sidebar.text_input("Patient Name")
age = st.sidebar.number_input("Age", 1, 100)
gender = st.sidebar.selectbox(
    "Gender",
    ["Male", "Female", "Other"]
)

# --------------------------
# LOAD DATA
# --------------------------

df = pd.read_csv("diseases.csv")

all_symptoms = set()

for row in df["Symptoms"].dropna():

    symptoms_list = str(row).split(",")

    for symptom in symptoms_list:
        all_symptoms.add(symptom.strip())

all_symptoms = sorted(list(all_symptoms))

# --------------------------
# SYMPTOM SELECTION
# --------------------------

st.subheader("Select Symptoms")

selected = st.multiselect(
    "Choose Symptoms",
    all_symptoms
)

# --------------------------
# DIAGNOSIS
# --------------------------

if st.button("🔍 Predict Disease"):

    best_match = None
    best_score = 0

    for _, row in df.iterrows():

        disease_symptoms = [
            x.strip()
            for x in row["Symptoms"].split(",")
        ]

        score = len(
            set(selected) &
            set(disease_symptoms)
        )

        if score > best_score:
            best_score = score
            best_match = row

    if best_match is not None:

        confidence = (
            best_score /
            len(best_match["Symptoms"].split(","))
        ) * 100

        st.success(
            f"Predicted Disease: {best_match['Disease']}"
        )

        st.info(
            f"Confidence: {confidence:.2f}%"
        )

        st.write(
            "👨‍⚕ Recommended Doctor:",
            best_match["Doctor"]
        )

        st.write(
            "💊 Suggested Medicine:",
            best_match["Medicine"]
        )

        cursor.execute("""
        INSERT INTO patients
        (name,age,gender,disease)
        VALUES(?,?,?,?)
        """,
        (
            name,
            age,
            gender,
            best_match["Disease"]
        ))

        conn.commit()

# --------------------------
# BMI CALCULATOR
# --------------------------

st.markdown("---")
st.subheader("📊 BMI Calculator")

col1, col2 = st.columns(2)

with col1:
    weight = st.number_input(
        "Weight (kg)",
        min_value=1.0
    )

with col2:
    height = st.number_input(
        "Height (m)",
        min_value=0.5
    )

if st.button("Calculate BMI"):

    bmi = weight/(height**2)

    st.metric(
        "BMI",
        round(bmi,2)
    )

# --------------------------
# ANALYTICS
# --------------------------

st.markdown("---")
st.subheader("📈 Patient Analytics")

history = pd.read_sql(
    "SELECT * FROM patients",
    conn
)

if not history.empty:

    fig = px.histogram(
        history,
        x="disease",
        title="Disease Distribution"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# --------------------------
# PATIENT HISTORY
# --------------------------

st.markdown("---")
st.subheader("📋 Patient Records")

st.dataframe(history)