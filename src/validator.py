import csv
import math
from datetime import datetime

from src.models import Mesure, load_config


class Validateur:
    def __init__(self, config):
        self.capteurs = config["capteurs"]
        self.vues = {}       
        self.derniere = {}   

    def valider(self, ligne):
        """Retourne (Mesure, None) ou (None, motif du rejet)."""
        nom = (ligne.get("sensor_id") or "").strip()
        unite = (ligne.get("unit") or "").strip()
        texte = (ligne.get("value") or "").strip()

        try:
            heure = datetime.fromisoformat(ligne.get("timestamp") or "")
        except ValueError:
            return None, "horodatage invalide"
        if heure.tzinfo is not None:
            return None, "horodatage invalide"

        valeur = None           
        if texte:
            try:
                valeur = float(texte)
            except ValueError:
                return None, "valeur non numérique"
            if not math.isfinite(valeur):
                return None, "valeur non numérique"

        if nom not in self.capteurs:
            return None, "capteur inconnu"
        if unite != self.capteurs[nom]["unite"]:
            return None, "mauvaise unité"

        cle = (nom, heure)
        if cle in self.vues:     
            if self.vues[cle] == valeur:
                return None, "doublon"
            return None, "doublon en conflit"
        if nom in self.derniere and heure < self.derniere[nom]:
            return None, "hors ordre"

        self.vues[cle] = valeur
        self.derniere[nom] = heure
        return Mesure(nom, heure, valeur, unite), None


def valider_fichier(chemin, config):
    validateur = Validateur(config)
    acceptees, rejets = [], []
    with open(chemin, newline="", encoding="utf-8-sig") as f:
        for numero, ligne in enumerate(csv.DictReader(f), start=2):
            mesure, motif = validateur.valider(ligne)
            if motif:
                rejets.append((numero, motif))
            else:
                acceptees.append(mesure)
    return acceptees, rejets


if __name__ == "__main__":
    config = load_config()
    for chemin in ["data/mesures.csv", "data/erreurs.csv"]:
        acceptees, rejets = valider_fichier(chemin, config)
        print(chemin, "->", len(acceptees), "acceptées,", len(rejets), "rejetées")
        for numero, motif in rejets:
            print("   ligne", numero, ":", motif)