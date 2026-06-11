import streamlit as st
import sqlite3
from datetime import date

# ---------------- DATABASE ----------------

conn = sqlite3.connect("health.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS patients(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    dob TEXT,
    email TEXT,
    glucose REAL,
    haemoglobin REAL,
    cholesterol REAL,
    remarks TEXT
)
""")
conn.commit()

# ---------------- PREDICTION ----------------

def predict(glucose, haemoglobin, cholesterol):

    if glucose > 140:
        return "High Risk of Diabetes"

    elif cholesterol > 240:
        return "High Cholesterol Risk"

    elif haemoglobin < 12:
        return "Possible Anemia"

    else:
        return "Healthy"

# ---------------- UI ----------------

st.title("Health Prediction Application")

menu = st.sidebar.selectbox(
    "Select Option",
    ["Add Patient", "View Patients", "Update Patient"]
)

# ---------------- CREATE ----------------

if menu == "Add Patient":

    st.subheader("Add New Patient")

    name = st.text_input("Full Name")
    dob = st.date_input("Date of Birth")
    email = st.text_input("Email Address")

    glucose = st.number_input("Glucose", min_value=0.0)
    haemoglobin = st.number_input("Haemoglobin", min_value=0.0)
    cholesterol = st.number_input("Cholesterol", min_value=0.0)

    if st.button("Save Patient"):

        if not name:
            st.error("Name is required")

        elif "@" not in email:
            st.error("Invalid Email Address")

        elif dob > date.today():
            st.error("Date of Birth cannot be future date")

        else:

            remarks = predict(
                glucose,
                haemoglobin,
                cholesterol
            )

            cursor.execute("""
            INSERT INTO patients
            (
                name,
                dob,
                email,
                glucose,
                haemoglobin,
                cholesterol,
                remarks
            )
            VALUES(?,?,?,?,?,?,?)
            """,
            (
                name,
                str(dob),
                email,
                glucose,
                haemoglobin,
                cholesterol,
                remarks
            ))

            conn.commit()

            st.success("Patient Added Successfully")
            st.write("Prediction:", remarks)

# ---------------- READ + DELETE ----------------

elif menu == "View Patients":

    st.subheader("Patient Records")

    cursor.execute("SELECT * FROM patients")
    records = cursor.fetchall()

    if records:

        for row in records:

            st.write("ID:", row[0])
            st.write("Name:", row[1])
            st.write("DOB:", row[2])
            st.write("Email:", row[3])
            st.write("Glucose:", row[4])
            st.write("Haemoglobin:", row[5])
            st.write("Cholesterol:", row[6])
            st.write("Remarks:", row[7])

            if st.button(
                f"Delete Patient {row[0]}",
                key=f"delete_{row[0]}"
            ):
                cursor.execute(
                    "DELETE FROM patients WHERE id=?",
                    (row[0],)
                )
                conn.commit()
                st.success("Record Deleted")
                st.rerun()

            st.markdown("---")

    else:
        st.info("No patient records found")

# ---------------- UPDATE ----------------

elif menu == "Update Patient":

    st.subheader("Update Patient")

    patient_id = st.number_input(
        "Enter Patient ID",
        min_value=1,
        step=1
    )

    if st.button("Load Patient"):

        cursor.execute(
            "SELECT * FROM patients WHERE id=?",
            (patient_id,)
        )

        patient = cursor.fetchone()

        if patient:
            st.session_state.patient = patient
        else:
            st.error("Patient not found")

    if "patient" in st.session_state:

        patient = st.session_state.patient

        name = st.text_input(
            "Full Name",
            value=patient[1]
        )

        email = st.text_input(
            "Email",
            value=patient[3]
        )

        glucose = st.number_input(
            "Glucose",
            value=float(patient[4])
        )

        haemoglobin = st.number_input(
            "Haemoglobin",
            value=float(patient[5])
        )

        cholesterol = st.number_input(
            "Cholesterol",
            value=float(patient[6])
        )

        if st.button("Update Record"):

            remarks = predict(
                glucose,
                haemoglobin,
                cholesterol
            )

            cursor.execute("""
            UPDATE patients
            SET
                name=?,
                email=?,
                glucose=?,
                haemoglobin=?,
                cholesterol=?,
                remarks=?
            WHERE id=?
            """,
            (
                name,
                email,
                glucose,
                haemoglobin,
                cholesterol,
                remarks,
                patient[0]
            ))

            conn.commit()

            st.success("Patient Updated Successfully")