import csv
from datetime import timedelta

from src.alerts import GestionAlertes
from src.models import load_config
from src.validator import Validateur


class Moteur:
    def __init__(self, config, chemin):
        self.config = config
        with open(chemin, newline="", encoding="utf-8-sig") as f:
            self.lignes = list(csv.DictReader(f))
        self.reinitialiser()

    def reinitialiser(self):
        self.validateur = Validateur(self.config)
        self.alertes = GestionAlertes(self.config)
        self.mesures, self.rejets = [], []
        self.position = 0
        self.horloge = None

    @property
    def termine(self):
        return self.position >= len(self.lignes)

    def pas(self):
        """Traite une seule ligne."""
        if self.termine:
            return
        ligne = self.lignes[self.position]
        self.position += 1
        mesure, motif = self.validateur.valider(ligne)
        if motif:
            self.rejets.append((self.position + 1, motif))
            return
        if self.horloge is None:
            self.horloge = mesure.timestamp
            self.alertes.demarrer(self.horloge)
        self.horloge = max(self.horloge, mesure.timestamp)
        self.alertes.verifier_silence(self.horloge)
        self.alertes.traiter(mesure)
        self.mesures.append(mesure)

    def tout(self):
        while not self.termine:
            self.pas()

    def avancer(self, secondes):
        """Fait passer le temps sans nouvelle donnée."""
        if self.horloge is not None:
            self.horloge += timedelta(seconds=secondes)
            self.alertes.verifier_silence(self.horloge)


if __name__ == "__main__":
    from src.storage import sauvegarder

    moteur = Moteur(load_config(), "data/silence.csv")
    moteur.tout()
    sauvegarder(moteur)
    print(len(moteur.mesures), "mesures,", len(moteur.rejets), "rejets,",
          len(moteur.alertes.journal), "alertes")