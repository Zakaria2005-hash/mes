# 🏭 MES - Pilotage Industriel Connecté

Ce projet est un système de gestion de l'exécution des fabrications (**MES - Manufacturing Execution System**) développé avec **Django** et enrichi par des modules de **Machine Learning**. Il permet de superviser, d'analyser et d'optimiser en temps réel les flux de production, les opérations de maintenance et le suivi des indicateurs de performance industriels.

---

## 🚀 Fonctionnalités Clés

Le projet est structuré en plusieurs applications modulaires :

*   **🏭 Production (`production/`)** : Suivi des ordres de fabrication (OF), gestion des états des machines (en marche, arrêt, panne) et suivi des pièces produites.
*   **📊 Analytics & ML (`analytics/`)** : Calcul des indicateurs de performance industriels (TRG - Taux de Rendement Global, Taux de Disponibilité, Performance) et modèles de **Machine Learning** (fichiers `.pkl`) pour la prédiction ou l'optimisation des processus.
*   **🛠️ Maintenance (`maintenance/`)** : Gestion des interventions (correctives et préventives) et réduction des temps d'arrêt des équipements.
*   **🔐 Accounts (`accounts/`)** : Gestion des utilisateurs avec des rôles spécifiques adaptés à l'usine (Opérateurs, Responsables Maintenance, Managers).

---

## 🛠️ Technologies Utilisées

*   **Framework Web** : Django (Architecture MVT, ORM avancé)
*   **Langage** : Python 3
*   **Base de données** : Oracle / SQL (Gestion rigoureuse des contraintes d'intégrité)
*   **Intelligence Artificielle** : Scikit-learn / Pandas / Joblib (Modèles prédictifs pour le pilotage)
*   **Interface Graphique** : Templates HTML5, CSS3 (Bootstrap), JavaScript (Dashboards dynamiques)

---

## 📦 Structure du Projet

```text
mes_project/
│
├── Pilotage_indus/         # Configuration globale du projet Django
├── production/            # Application de suivi de production
├── analytics/             # Application d'analyses statistiques et ML
├── maintenance/           # Application de gestion de la maintenance
├── accounts/              # Application de gestion des utilisateurs
├── templates/             # Fichiers HTML globaux
├── static/                # Fichiers CSS, JS et Images
├── manage.py              # Script de gestion Django
└── .gitignore             # Fichiers exclus du versionnage (ex: .venv, db.sqlite3)
⚙️ Installation et Configuration
1. Prérequis
Assurez-vous d'avoir installé Python 3 et un gestionnaire de base de données compatible.

2. Cloner le projet
Bash
git clone [https://github.com/VOTRE_USERNAME/mes-pilotage-industriel.git](https://github.com/VOTRE_USERNAME/mes-pilotage-industriel.git)
cd mes-pilotage-industriel
3. Créer et activer l'environnement virtuel
Bash
# Sous Windows (PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1
4. Installer les dépendances
(Créez un fichier requirements.txt si nécessaire avec vos bibliothèques : django, pandas, scikit-learn...)

Bash
pip install -r requirements.txt
5. Appliquer les migrations et lancer le serveur
Bash
python manage.py migrate
python manage.py runserver
Le projet sera accessible sur http://127.0.0.1:8000/.

📈 Perspectives d'Évolution
Connexion directe avec des Automates Programmables Industriels (API) via les protocoles OPC-UA ou Modbus pour la remontée automatique des données de production.

Intégration d'un module de maintenance prédictive basé sur les vibrations ou les températures des machines.


### 💡 Quelques conseils pour le personnaliser sur GitHub :
1. **Remplacez `VOTRE_USERNAME`** dans le lien de clonage par ton vrai pseudo GitHub.
2. Si tu n'as pas encore créé de fichier `requirements.txt`, tu pourras supprimer cette ligne de commande ou générer le fichier plus tard dans ton terminal avec `pip freeze > requirements.txt`. 

Une fois poussé sur GitHub, ce fichier s'affichera magnifiquement en page d'accueil de ton dépôt !
