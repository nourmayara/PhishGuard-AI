# PhishGuard V8 — Cloud Ready

Prototype académique, modèle Random Forest inchangé. Ne pas utiliser pour certifier la sécurité d’un lien. Les URL ne sont pas visitées. Historique temporaire par session, limité à 200 analyses.

## Local (Python 3.11)

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python -m streamlit run app.py
```

## Docker

```sh
docker build -t phishguard .
docker run --rm -p 8080:8080 phishguard
```
Ouvrir http://localhost:8080.

## Google Cloud Run
Créer un projet avec facturation activée, installer Google Cloud CLI, puis depuis ce dossier :

```sh
gcloud auth login
gcloud config set project PROJECT_ID
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com
gcloud run deploy phishguard --source . --region europe-west1 --port 8080 --memory 2Gi --cpu 1 --min-instances 0 --max-instances 2 --timeout 300 --allow-unauthenticated
```
Remplacer PROJECT_ID. L’accès est public avec cette commande ; retirer --allow-unauthenticated pour un accès contrôlé. Configurer une alerte de budget (elle ne plafonne pas les dépenses). Les builds et le stockage peuvent être facturés. Vérifier l’URL du service et tester les quatre pages.

## Limites
Les métriques archivées correspondent au même fichier modèle (SHA-256 vérifié). Le test externe LegitPhish présente 100 % de faux positifs. SHAP est optionnel. Le modèle a été exporté avec scikit-learn 1.6.1 et Python 3.9.23 ; le conteneur utilise Python 3.11, à valider par test réel. Aucun déploiement cloud effectué.
