#  Système d'Optimisation du Planning des Examens

Ce projet est une application complète de gestion et d'optimisation des plannings d'examens universitaires, capable de gérer plus de **130 000 inscriptions** avec des contraintes de ressources (salles/professeurs).

##  Fonctionnalités
- **Admin (Vice-Doyen) :** Algorithme d'optimisation PL/pgSQL, KPIs en temps réel, gestion des salles.
- **Chef de Département :** Monitoring de la charge de travail des professeurs (Limite : 3 examens).
- **Étudiant :** Consultation personnalisée de l'emploi du temps par ID.

##  Installation
1. **Base de données :** Créez une base nommée `gestion_examens` dans PostgreSQL et exécutez le script `database_setup.sql`.
2. **Installation des dépendances :**
   ```bash
   pip install -r requirements.txt

##  Génération des données :
python generate_data.py

##  Lancement de l'application :
streamlit run Home.py

Performance
Volume : ~130,000 inscriptions.

Temps d'optimisation : < 45 secondes (Objectif atteint via procédures stockées SQL).


---

### 3. Plan détaillé du Rapport Professionnel (10-15 pages)

Voici la structure que vous devez suivre pour votre rapport Word/PDF :

#### **Page de Garde**
* Titre : Système Intelligent de Planification d'Examens à Grande Échelle.
* Nom, Prénom, Master 1 AI, Année Universitaire 2025-2026.

#### **I. Introduction**
* Problématique : Gérer 13 000 étudiants et éviter les conflits horaires/salles.
* Objectifs : Automatisation, respect des contraintes, performance.

#### **II. Architecture du Système**
* **Backend :** PostgreSQL (Puissance de calcul relationnel).
* **Logiciel :** Python (Interface Streamlit) pour la visualisation.
* **Algorithme :** Utilisation de procédures stockées (PL/pgSQL) pour minimiser les échanges réseau et maximiser la vitesse.

#### **IV. Algorithme d'Optimisation**
* Explication de la logique :
    1.  Parcours des modules par formation.
    2.  Vérification de la disponibilité des salles (Capacité < 100%).
    3.  Vérification de la charge des professeurs (Max 3/jour).
    4.  Évitement des conflits étudiants (Max 1 examen/jour).

#### **V. Résultats et Tests de Performance**
* **Capture d'écran du Dashboard Admin** (montrant les 130 240 inscriptions).
* **Benchmark :** Temps d'exécution exact enregistré (ex: 22 secondes).
* **Analyse des contraintes :** Preuve que l'Overload des professeurs est détecté (Page Chef Dept).

#### **VI. Conclusion**
* Synthèse du projet et perspectives (ex: ajout d'une IA pour la prédiction des absences).

lien vers  rapport : 
https://docs.google.com/document/d/1V2F4JQHPEf739YwhdpDl9KIPcIcz5EbxhfKgEd6eSe4/edit?usp=sharing