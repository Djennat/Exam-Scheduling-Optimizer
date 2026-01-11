import pandas as pd
import psycopg2
from psycopg2.extras import RealDictCursor

# --- CONFIGURATION CONNEXION ---
def get_db_connection():
    return psycopg2.connect(
        dbname="gestion_examens",
        user="postgres",
        password="1234", 
        host="localhost",
        port="5432"
    )

def inject_bootstrap():
    return """
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@4.6.2/dist/css/bootstrap.min.css">
    <style>
        .stButton>button { width: 100%; border-radius: 5px; }
        .card { box-shadow: 0 4px 8px 0 rgba(0,0,0,0.1); border: none; margin-bottom: 20px;}
        .metric-card { padding: 15px; border-radius: 10px; color: white; text-align: center; min-height: 120px;}
        .metric-value { font-size: 2.2rem; font-weight: bold; margin-bottom: 5px;}
        .metric-label { font-size: 0.9rem; opacity: 0.9; text-transform: uppercase;}
    </style>
    """


def get_admin_dashboard_stats():
    """Récupère les statistiques réelles pour les cartes KPI [cite: 10, 31]"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cur.execute("SELECT COUNT(*) as total FROM inscriptions")
        total_ins = cur.fetchone()['total']
        
       
        cur.execute("SELECT COUNT(DISTINCT salle_id) as used, (SELECT COUNT(*) FROM lieu_examen) as total FROM examens")
        rooms = cur.fetchone()
        rooms_display = f"{rooms['used']}/{rooms['total']}" if rooms['total'] > 0 else "0/0"
       
        cur.execute("""
            SELECT COUNT(*) FROM (
                SELECT etudiant_id FROM inscriptions i 
                JOIN examens e ON i.module_id = e.module_id 
                GROUP BY etudiant_id, e.date_heure::date HAVING COUNT(*) > 1
            ) as conflicts
        """)
        conflicts = cur.fetchone()['count']
        conflict_rate = f"{(conflicts/total_ins)*100:.1f}%" if total_ins > 0 else "0.0%"

        return {
            "total_inscriptions": total_ins,
            "rooms_occupied": rooms_display,
            "conflict_rate": conflict_rate,
            "pending_validations": 2 # Valeur statique pour la démo [cite: 10]
        }
    finally:
        cur.close()
        conn.close()

def get_all_professors():
    """Récupère la liste des professeurs pour Quick Actions [cite: 10, 15]"""
    conn = get_db_connection()
    df = pd.read_sql("""
        SELECT p.nom as "Nom", p.specialite as "Spécialité", d.nom as "Département" 
        FROM professeurs p 
        JOIN departements d ON p.dept_id = d.id
    """, conn)
    conn.close()
    return df

def get_all_rooms():
    """Récupère les salles pour le bouton Manage Rooms [cite: 15, 21]"""
    conn = get_db_connection()
    df = pd.read_sql("SELECT nom, capacite, type, batiment FROM lieu_examen", conn)
    conn.close()
    return df

def run_optimization_procedure():
    """Exécute l'algorithme PL/pgSQL [cite: 28, 30]"""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("CALL generer_planning_automatique();")
    conn.commit()
    cur.close()
    conn.close()
def get_student_schedule(student_id):
    """Récupère l'emploi du temps réel de l'étudiant depuis la base de données"""
    conn = get_db_connection()
    # Cette requête joint les inscriptions, les modules et les examens générés
    query = """
        SELECT 
            e.date_heure::date as "Date", 
            e.date_heure::time as "Heure", 
            m.nom as "Module", 
            l.nom as "Salle",
            l.batiment as "Bloc"
        FROM inscriptions i
        JOIN modules m ON i.module_id = m.id
        JOIN examens e ON m.id = e.module_id
        JOIN lieu_examen l ON e.salle_id = l.id
        WHERE i.etudiant_id = %s
        ORDER BY e.date_heure ASC
    """
    try:
        df = pd.read_sql(query, conn, params=(student_id,))
        return df
    finally:
        conn.close()
def get_dept_stats(dept_name):
    """Récupère les chiffres clés d'un département"""
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    try:
        query = """
            SELECT 
                (SELECT COUNT(e.id) FROM etudiants e 
                 JOIN formations f ON e.formation_id = f.id 
                 JOIN departements d ON f.dept_id = d.id WHERE d.nom = %s) as students,
                (SELECT COUNT(m.id) FROM modules m 
                 JOIN formations f ON m.formation_id = f.id 
                 JOIN departements d ON f.dept_id = d.id WHERE d.nom = %s) as modules,
                (SELECT COUNT(p.id) FROM professeurs p 
                 JOIN departements d ON p.dept_id = d.id WHERE d.nom = %s) as profs
        """
        cur.execute(query, (dept_name, dept_name, dept_name))
        return cur.fetchone()
    finally:
        cur.close()
        conn.close()

def get_prof_workload(dept_name):
    """Récupère la charge de travail des profs avec le statut OK/Overload"""
    conn = get_db_connection()
    query = """
        SELECT 
            p.nom as "Professor", 
            p.specialite as "Specialty", 
            COUNT(ex.id) as "Exams Supervised"
        FROM professeurs p
        LEFT JOIN examens ex ON p.id = ex.prof_id
        JOIN departements d ON p.dept_id = d.id
        WHERE d.nom = %s
        GROUP BY p.nom, p.specialite
    """
    df = pd.read_sql(query, conn, params=(dept_name,))
    # Application de la règle métier : Max 3 examens
    df['Status'] = df['Exams Supervised'].apply(
        lambda x: ' Overload' if x > 3 else 'OK'
    )
    conn.close()
    return df