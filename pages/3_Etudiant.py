import streamlit as st
import data_manager as dm

st.set_page_config(layout="centered")
st.markdown(dm.inject_bootstrap(), unsafe_allow_html=True)

st.title(" My Schedule")
student_id = st.text_input("Enter ID")

if student_id:
    df = dm.get_student_schedule(student_id)
    if not df.empty:
        st.table(df)
    else: st.error("No schedule found.")