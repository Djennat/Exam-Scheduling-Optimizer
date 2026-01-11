-- Nettoyage des tables existantes
DROP TABLE IF EXISTS examens, inscriptions, professeurs, etudiants, modules, formations, lieu_examen, departements CASCADE;

-- Création des tables
CREATE TABLE departements (id SERIAL PRIMARY KEY, nom VARCHAR(100));
CREATE TABLE formations (id SERIAL PRIMARY KEY, nom VARCHAR(100), dept_id INT REFERENCES departements(id));
CREATE TABLE modules (id SERIAL PRIMARY KEY, nom VARCHAR(100), credits INT, formation_id INT REFERENCES formations(id));
CREATE TABLE etudiants (id SERIAL PRIMARY KEY, nom VARCHAR(100), prenom VARCHAR(100), formation_id INT REFERENCES formations(id), promo VARCHAR(50));
CREATE TABLE professeurs (id SERIAL PRIMARY KEY, nom VARCHAR(100), dept_id INT REFERENCES departements(id), specialite VARCHAR(100));
CREATE TABLE inscriptions (etudiant_id INT REFERENCES etudiants(id), module_id INT REFERENCES modules(id), PRIMARY KEY(etudiant_id, module_id));
CREATE TABLE lieu_examen (id SERIAL PRIMARY KEY, nom VARCHAR(100), capacite INT, type VARCHAR(50));

-- Contrainte critique (Salles <= 20)
ALTER TABLE lieu_examen ADD CONSTRAINT check_capacite CHECK (type != 'salle' OR capacite <= 20);

CREATE TABLE examens (
    id SERIAL PRIMARY KEY,
    module_id INT REFERENCES modules(id),
    prof_id INT REFERENCES professeurs(id),
    salle_id INT REFERENCES lieu_examen(id),
    date_heure TIMESTAMP,
    duree_minutes INT DEFAULT 90
);

-- Index pour la performance (Objectif < 45s)
CREATE INDEX idx_exam_date ON examens(date_heure);
CREATE INDEX idx_ins_mod ON inscriptions(module_id);

-- ALGORITHME PL/pgSQL
CREATE OR REPLACE PROCEDURE generer_planning_automatique()
LANGUAGE plpgsql AS $$
DECLARE
    r_mod RECORD;
    v_salle_id INT;
    v_prof_id INT;
    v_date TIMESTAMP := '2026-01-12 09:00:00';
BEGIN
    DELETE FROM examens; -- On réinitialise
    FOR r_mod IN SELECT id FROM modules LOOP
        -- Trouver salle libre
        SELECT id INTO v_salle_id FROM lieu_examen l
        WHERE NOT EXISTS (SELECT 1 FROM examens WHERE salle_id = l.id AND date_heure = v_date) LIMIT 1;
        -- Trouver prof libre (Max 3/jour)
        SELECT p.id INTO v_prof_id FROM professeurs p
        WHERE (SELECT COUNT(*) FROM examens WHERE prof_id = p.id AND date_heure::date = v_date::date) < 3
        AND NOT EXISTS (SELECT 1 FROM examens WHERE prof_id = p.id AND date_heure = v_date) LIMIT 1;

        IF v_salle_id IS NOT NULL AND v_prof_id IS NOT NULL THEN
            INSERT INTO examens (module_id, prof_id, salle_id, date_heure) VALUES (r_mod.id, v_prof_id, v_salle_id, v_date);
        END IF;

        IF v_date::time = '09:00:00' THEN v_date := v_date + interval '5 hours';
        ELSE v_date := (v_date + interval '1 day')::date + interval '9 hours'; END IF;
    END LOOP;
END; $$;