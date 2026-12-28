import sqlite3

from src.engine import Moteur
from src.models import load_config
from src.storage import sauvegarder


def rejouer(chemin="data/mesures.csv"):
    m = Moteur(load_config(), chemin)
    m.tout()
    return m


def test_rejeu_complet():
    m = rejouer()
    assert (len(m.mesures), len(m.alertes.journal)) == (300, 7)
    m.avancer(30)
    assert len(m.alertes.journal) == 12


def test_reproductible():
    m = rejouer()
    avant = list(m.alertes.journal)
    m.reinitialiser()
    m.tout()
    assert m.alertes.journal == avant


def test_silence():
    m = rejouer("data/silence.csv")
    assert len(m.alertes.journal) == 5


def test_sauvegarde(tmp_path):
    chemin = tmp_path / "test.db"
    m = rejouer()
    sauvegarder(m, chemin)
    sauvegarder(m, chemin)     
    db = sqlite3.connect(chemin)
    assert db.execute("SELECT COUNT(*) FROM mesures").fetchone()[0] == 300
    db.close()