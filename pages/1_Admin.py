import streamlit as st
import data_manager as dm
import time

st.set_page_config(page_title="Vice-Dean Dashboard", layout="wide")
st.markdown(dm.inject_bootstrap(), unsafe_allow_html=True)

# Vérification du rôle admin
if st.session_state.get('role') != "Admin (Vice-Dean)":
    st.warning("Accès réservé au Vice-Doyen.")
    st.stop()

st.title(" Vice-Dean Dashboard")
st.markdown("---")

stats = dm.get_admin_dashboard_stats()
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f'<div class="card metric-card" style="background-color: #007bff;"><div class="metric-value">{stats["total_inscriptions"]:,}</div><div class="metric-label">Total Inscriptions</div></div>', unsafe_allow_html=True)
with c2:
    st.markdown(f'<div class="card metric-card" style="background-color: #17a2b8;"><div class="metric-value">{stats["rooms_occupied"]}</div><div class="metric-label">Rooms Occupied</div></div>', unsafe_allow_html=True)
with c3:
    st.markdown(f'<div class="card metric-card" style="background-color: #28a745;"><div class="metric-value">{stats["conflict_rate"]}</div><div class="metric-label">Conflict Rate</div></div>', unsafe_allow_html=True)
with c4:
    st.markdown(f'<div class="card metric-card" style="background-color: #ffc107;"><div class="metric-value">{stats["pending_validations"]}</div><div class="metric-label">Pending Validations</div></div>', unsafe_allow_html=True)

st.subheader("⚙️ Schedule Optimization Engine")
col_engine, col_const = st.columns([1.5, 1])

with col_engine:
    st.info("Click below to run the optimization algorithm for the 2026 session.")
    if st.button("🚀 Generate Schedule"):
        with st.spinner("Exécution de l'algorithme PL/pgSQL..."):
            dm.run_optimization_procedure()
            st.success(" Schedule Generated Successfully!")
            st.balloons()

with col_const:
    st.write("**Algorithm Status:** :green[Idle]")
    st.write("**Constraints Active:**")
    st.markdown("- Max 1 exam per student/day ")
    st.markdown("- Professors: Max 3 exams/day ")
    st.markdown("- Room Capacity < 100% ")

# --- QUICK ACTIONS ---
st.subheader(" Quick Actions")
qa1, qa2, qa3 = st.columns(3)

if qa1.button(" Manage Rooms"):
    st.session_state['view_mode'] = 'rooms'
if qa2.button(" View Professor List"):
    st.session_state['view_mode'] = 'profs'
if qa3.button(" Export to PDF"):
    st.toast("Exportation PDF en cours de préparation...")

# --- AFFICHAGE DES TABLES ---
mode = st.session_state.get('view_mode')
if mode == 'profs':
    st.write("### Liste des Professeurs")
    st.dataframe(dm.get_all_professors(), use_container_width=True)
    if st.button("Fermer"): st.session_state['view_mode'] = None; st.rerun()

elif mode == 'rooms':
    st.write("### Gestion des Salles")
    st.data_editor(dm.get_all_rooms(), use_container_width=True)
    if st.button("Fermer"): st.session_state['view_mode'] = None; st.rerun()