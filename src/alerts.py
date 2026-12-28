from datetime import timedelta

from src.models import Alerte, load_config
from src.validator import valider_fichier


class GestionAlertes:
    def __init__(self, config):
        self.capteurs = config["capteurs"]
        self.delai = timedelta(seconds=config["delai_silence"])
        self.journal = []
        self.ouvertes = {}        
        self.derniere_vue = {}   
        self.precedente = {}     

    def demarrer(self, debut):
        self.derniere_vue = {nom: debut for nom in self.capteurs}

    def maj(self, capteur, genre, anormal, heure, valeur=None):
        cle = (capteur, genre)
        if anormal and cle not in self.ouvertes:       
            alerte = Alerte(capteur, genre, heure, trigger_value=valeur,
                            id=len(self.journal) + 1)
            self.ouvertes[cle] = alerte
            self.journal.append(alerte)
        elif not anormal and cle in self.ouvertes:     
            self.ouvertes.pop(cle).end = heure

    def verifier_silence(self, maintenant):
        for capteur, vue in self.derniere_vue.items():
            limite = vue + self.delai
            if maintenant >= limite:
                self.maj(capteur, "silence", True, limite)

    def traiter(self, m):
        nom, v, heure = m.sensor_id, m.value, m.timestamp
        self.derniere_vue[nom] = heure
        self.maj(nom, "silence", False, heure)
        if v is None:      
            return
        c = self.capteurs[nom]
        self.maj(nom, "seuil haut", v > c["haut"], heure, v)
        self.maj(nom, "seuil bas", v < c["bas"], heure, v)
        if nom in self.precedente:
            saut = abs(v - self.precedente[nom])
            self.maj(nom, "variation", saut > c["delta"], heure, v)
        self.precedente[nom] = v


if __name__ == "__main__":
    config = load_config()
    for chemin in ["data/mesures.csv", "data/silence.csv"]:
        mesures, _ = valider_fichier(chemin, config)
        gestion = GestionAlertes(config)
        gestion.demarrer(mesures[0].timestamp)
        for m in mesures:
            gestion.verifier_silence(m.timestamp)
            gestion.traiter(m)
        print(chemin, "->", len(gestion.journal), "alertes")
        for a in gestion.journal:
            print("  ", a.sensor_id, a.type, a.start.time(),
                  a.end.time() if a.end else "-", a.status)