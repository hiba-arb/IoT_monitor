# Surveillance et analyse de données IoT

Rejeu de 300 mesures de 5 capteurs simulés, contrôle des données,
statistiques par fenêtre de 10 (SymPy), alertes par épisode,
tableau de bord, export et rapport par e-mail.

## Installation (Windows)

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt

## Lancement

    python -m src.generator
    streamlit run app.py

## E-mail de test (dans un second terminal, environnement activé)

    python -m aiosmtpd -n -l localhost:1025

## Tests

    pytest --cov=src

## Structure

- `app.py` : tableau de bord
- `src/` : validation, analyse, alertes, rejeu, stockage, rapport
- `tests/` : tests automatiques
- `config.yaml` : seuils et délais
