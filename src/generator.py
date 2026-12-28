import csv
import random
from datetime import datetime, timedelta

from src.models import load_config

BASES = {"T01": 22, "T02": 22, "T03": 3, "H01": 50, "H02": 50}
DEBUT = datetime(2026, 12, 28, 10, 0, 0)


def generer(config, graine=42):
    rng = random.Random(graine)  
    lignes = []
    for i in range(60):
        heure = (DEBUT + timedelta(seconds=10 * i)).isoformat()
        for nom, c in config["capteurs"].items():
            valeur = round(BASES[nom] + rng.uniform(-0.5, 0.5), 1)
            if nom == "T01" and 15 <= i < 20:
                valeur = 33.0   
            if nom == "T02" and i == 25:
                valeur = 29.0   
            if nom == "T03" and i == 30:
                valeur = 0.0   
            if nom == "H01" and i in (40, 41):
                valeur = None  
            if nom == "H02" and 45 <= i < 48:
                valeur = 75.0  
            lignes.append([nom, heure, valeur, c["unite"]])
    return lignes


def ecrire(chemin, lignes):
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["sensor_id", "timestamp", "value", "unit"])
        writer.writerows(lignes)


if __name__ == "__main__":
    mesures = generer(load_config())
    ecrire("data/mesures.csv", mesures)

   
    limite = (DEBUT + timedelta(seconds=200)).isoformat()
    ecrire("data/silence.csv",
           [m for m in mesures if m[0] != "H02" or m[1] <= limite])

    t = "2026-12-28T10:00:"
    ecrire("data/erreurs.csv", [
        ["T01", t + "00", 22.0, "°C"],   
        ["T01", t + "00", 22.0, "°C"],    
        ["T01", t + "00", 25.0, "°C"],    
        ["T01", t + "10", 22.1, "°C"],   
        ["T01", t + "05", 22.0, "°C"],    
        ["X99", t + "00", 22.0, "°C"],   
        ["T02", t + "00", 22.0, "%"],    
        ["T02", t + "10", "abc", "°C"],   
    ])
    print(len(mesures), "mesures générées")