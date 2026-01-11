import psycopg2
from psycopg2.extras import execute_values
import random

# --- CONFIGURATION ---
DB_CONFIG = {
    "dbname": "gestion_examens",
    "user": "postgres",
    "password": "1234", 
    "host": "localhost",
    "port": "5432"
}

def generate():
    conn = None
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        print(" Connexion à PostgreSQL réussie !")

        # 1. Nettoyage complet
        print(" Nettoyage de la base de données...")
        cur.execute("TRUNCATE departements, formations, etudiants, modules, inscriptions, professeurs, lieu_examen, examens RESTART IDENTITY CASCADE;")

        # 2. Insertion des 7 Départements
        depts = ['Informatique', 'Mathématiques', 'Physique', 'Chimie', 'Biologie', 'Gestion', 'Lettres']
        cur.executemany("INSERT INTO departements (nom) VALUES (%s)", [(d,) for d in depts])
        print(f" {len(depts)} départements créés.")

        # 3. Insertion de 200 Formations
        formations_data = []
        for i in range(1, 201):
            dept_id = (i % 7) + 1
            formations_data.append((f"Formation {i}", dept_id))
        execute_values(cur, "INSERT INTO formations (nom, dept_id) VALUES %s", formations_data)
        print(" 200 formations créées.")

        # 4. Insertion des Modules (8 par formation)
        modules_data = []
        for f_id in range(1, 201):
            for m in range(1, 9):
                modules_data.append((f"Module {f_id}.{m}", f_id))
        execute_values(cur, "INSERT INTO modules (nom, formation_id) VALUES %s", modules_data)
        print(f" {len(modules_data)} modules créés.")

        # 5. Insertion de 13 000 Étudiants
        etudiants_data = []
        for i in range(1, 13001):
            f_id = random.randint(1, 200)
            etudiants_data.append((f"Nom_{i}", f"Prenom_{i}", f_id, "2025"))
        execute_values(cur, "INSERT INTO etudiants (nom, prenom, formation_id, promo) VALUES %s", etudiants_data)
        print(" 13 000 étudiants créés.")

        # 6. Insertion des Inscriptions (Correction du bug de texte ici)
        print(" Génération des inscriptions massives...")
        cur.execute("""
            INSERT INTO inscriptions (etudiant_id, module_id)
            SELECT e.id, m.id
            FROM etudiants e
            JOIN modules m ON e.formation_id = m.formation_id
        """)
        
        # 7. Insertion des Professeurs
        profs_data = []
        for i in range(1, 51):
            dept_id = (i % 7) + 1
            profs_data.append((f"Prof {i}", dept_id, "Spécialité " + str(i)))
        execute_values(cur, "INSERT INTO professeurs (nom, dept_id, specialite) VALUES %s", profs_data)

        # 8. Insertion des Salles
        salles_data = [
            ('Amphi A', 250, 'Amphi', 'Bloc A'),
            ('Amphi B', 150, 'Amphi', 'Bloc A'),
            ('Salle 101', 20, 'Salle', 'Bloc B'),
            ('Salle 102', 20, 'Salle', 'Bloc B'),
            ('Salle 201', 20, 'Salle', 'Bloc C')
        ]
        execute_values(cur, "INSERT INTO lieu_examen (nom, capacite, type, batiment) VALUES %s", salles_data)

        conn.commit()
        print(" DATASET GÉNÉRÉ AVEC SUCCÈS !")

    except Exception as e:
        print(f"Erreur : {e}")
        if conn: conn.rollback()
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    generate()