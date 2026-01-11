import streamlit as st
import data_manager as dm

# Configuration de la page
st.set_page_config(page_title="Chef de Département", layout="wide")
st.markdown(dm.inject_bootstrap(), unsafe_allow_html=True)

# --- VERROU DE SÉCURITÉ ---
# Vérification de la connexion
if 'logged_in' not in st.session_state or not st.session_state['logged_in']:
    st.warning(" Veuillez vous connecter sur la page d'accueil (Home) pour accéder à ce tableau de bord.")
    st.stop()

# Vérification du rôle spécifique
if st.session_state.get('role') != "Chef de Département":
    st.error(" Accès refusé. Cette section est réservée aux Chefs de Département.")
    if st.button("Retour à l'accueil"):
        st.switch_page("Home.py")
    st.stop()

# --- INTERFACE CHEF DE DÉPARTEMENT ---

dept = st.sidebar.selectbox(
    "Select Department", 
    ["Informatique", "Mathématiques", "Physique", "Biologie", "Chimie", "Gestion", "Lettres"]
)

st.title(f" Dashboard: {dept}")
st.markdown("---")

stats = dm.get_dept_stats(dept)
kpi1, kpi2, kpi3 = st.columns(3)

with kpi1:
    st.write("Students Enrolled")
    st.header(f"{stats['students']:,}")

with kpi2:
    st.write("Modules Managed")
    st.header(f"{stats['modules']}")

with kpi3:
    st.write("Professors Active")
    st.header(f"{stats['profs']}")

st.write("") # Espacement

st.subheader(" Professor Workload Monitor")
st.caption("Check for overload (> 3 exams).")

df_profs = dm.get_prof_workload(dept)

def color_status(val):
    if 'Overload' in str(val):
        return 'color: #ff4b4b; font-weight: bold'
    return 'color: #28a745; font-weight: bold'

if not df_profs.empty:
    # Affichage du tableau stylisé
    st.dataframe(
        df_profs.style.applymap(color_status, subset=['Status']),
        use_container_width=True,
        hide_index=True
    )
else:
    st.info(f"Aucune donnée de planification trouvée pour le département {dept}.")

# --- SECTION 3: VALIDATION ---
st.write("")
st.subheader(" Validation")
with st.expander("Review Pending Schedule Approvals"):
    st.write("Le planning pour ce département est en attente de validation finale par le Vice-Doyen.")
    if st.button("Envoyer une notification de surcharge"):
        st.toast(f"Notifications envoyées aux professeurs en surcharge ({dept})")