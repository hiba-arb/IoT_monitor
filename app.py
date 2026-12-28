import pandas as pd
import plotly.express as px
import streamlit as st

from src.analytics import fenetres
from src.engine import Moteur
from src.models import load_config

st.set_page_config(page_title="Surveillance IoT", layout="wide")
st.title("Surveillance IoT")

config = load_config()
source = st.sidebar.selectbox(
    "Fichier à rejouer",
    ["data/mesures.csv", "data/silence.csv", "data/erreurs.csv"])

if st.session_state.get("source") != source:
    st.session_state.source = source
    st.session_state.moteur = Moteur(config, source)
moteur = st.session_state.moteur

b1, b2, b3, b4, b5 = st.columns(5)
if b1.button("Une mesure"):
    moteur.pas()
if b2.button("Avancer de 50"):
    for _ in range(50):
        moteur.pas()
if b3.button("Tout rejouer"):
    moteur.tout()
if b4.button("+30 s sans données"):
    moteur.avancer(30)
if b5.button("Réinitialiser"):
    moteur.reinitialiser()

st.progress(moteur.position / len(moteur.lignes))
ouvertes = moteur.alertes.ouvertes
c1, c2, c3 = st.columns(3)
c1.metric("Mesures acceptées", len(moteur.mesures))
c2.metric("Rejetées", len(moteur.rejets))
c3.metric("Alertes ouvertes", len(ouvertes))

for colonne, nom in zip(st.columns(5), config["capteurs"]):
    genres = [g for (capteur, g) in ouvertes if capteur == nom]
    if "silence" in genres:
        colonne.warning(f"{nom} : silencieux")
    elif genres:
        colonne.error(f"{nom} : alerte")
    elif any(m.sensor_id == nom for m in moteur.mesures):
        colonne.success(f"{nom} : normal")
    else:
        colonne.info(f"{nom} : en attente")

if moteur.mesures:
    unite = st.radio("Unité", ["°C", "%"], horizontal=True)
    donnees = pd.DataFrame(
        [(m.sensor_id, m.timestamp, m.value) for m in moteur.mesures
         if m.unit == unite],
        columns=["capteur", "heure", "valeur"])

    st.subheader("1. Évolution des valeurs")
    if not donnees.empty:
        fig = px.line(donnees, x="heure", y="valeur", color="capteur",
                      labels={"valeur": unite})
        seuils = {(c["bas"], c["haut"]) for c in config["capteurs"].values()
                  if c["unite"] == unite}
        for niveau in {v for paire in seuils for v in paire}:
            fig.add_hline(y=niveau, line_dash="dot")
        st.plotly_chart(fig)

    st.subheader("2. Moyenne par fenêtre de 10 mesures")
    stats = pd.DataFrame(fenetres(moteur.mesures, config["taille_fenetre"]))
    choix = [n for n, c in config["capteurs"].items() if c["unite"] == unite]
    stats = stats[stats["capteur"].isin(choix)]
    if not stats.empty:
        st.plotly_chart(px.bar(stats, x="fenetre", y="moyenne",
                               color="capteur", barmode="group",
                               labels={"moyenne": unite}))
        st.dataframe(stats.drop(columns="formule"), hide_index=True)
        formules = stats["formule"].dropna()
        if not formules.empty:
            st.caption("Calcul formel (SymPy) : moyenne de la dernière fenêtre")
            st.latex(formules.iloc[-1])

st.subheader("Journal des alertes")
journal = pd.DataFrame(
    [{"capteur": a.sensor_id, "type": a.type, "début": a.start, "fin": a.end,
      "valeur": a.trigger_value, "état": a.status}
     for a in moteur.alertes.journal])
if journal.empty:
    st.write("Aucune alerte.")
else:
    filtre = st.multiselect("Filtrer par capteur", list(config["capteurs"]))
    if filtre:
        journal = journal[journal["capteur"].isin(filtre)]
    st.dataframe(journal, hide_index=True)

if moteur.rejets:
    st.subheader("Mesures rejetées")
    st.dataframe(pd.DataFrame(moteur.rejets, columns=["ligne", "motif"]),
                 hide_index=True)

from src.report import construire_rapport, envoyer, export_csv, export_json

st.subheader("Export et rapport")
e1, e2, e3 = st.columns(3)
e1.download_button("Export CSV", export_csv(moteur.alertes.journal),
                   "journal.csv", "text/csv")
e2.download_button("Export JSON", export_json(moteur.alertes.journal),
                   "journal.json", "application/json")
manuel = e3.button("Envoyer le rapport")

automatique = (moteur.termine
               and st.session_state.get("envoye") is not moteur.alertes)
if manuel or automatique:
    if moteur.termine:
        st.session_state.envoye = moteur.alertes  
    ok, texte = envoyer(construire_rapport(moteur))
    (st.success if ok else st.error)(texte)