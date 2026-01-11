import streamlit as st
import data_manager as dm

st.set_page_config(page_title="Num-Exam Login", layout="centered", page_icon="🎓")
st.markdown(dm.inject_bootstrap(), unsafe_allow_html=True)

if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
    st.session_state['role'] = None

st.markdown('<div class="text-center"><h1>🎓 Num-Exam</h1><p class="lead">University Exam Scheduling</p></div>', unsafe_allow_html=True)

if not st.session_state['logged_in']:
    with st.form("login_form"):
        username = st.text_input("Username", placeholder="admin or dep_chef")
        submitted = st.form_submit_button("Access Dashboard")
        if submitted:
            if username in ["admin", "dep_chef"]:
                st.session_state['logged_in'] = True
                st.session_state['role'] = "Admin (Vice-Dean)" if username == "admin" else "Chef de Département"
                st.rerun()
            else: st.error("Invalid Username")
else:
    st.success(f"Role: {st.session_state['role']}")
    if st.button("Logout"):
        st.session_state['logged_in'] = False
        st.rerun()