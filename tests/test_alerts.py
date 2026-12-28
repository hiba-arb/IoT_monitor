from datetime import datetime, timedelta

from src.alerts import GestionAlertes
from src.models import Mesure, load_config

T0 = datetime(2026, 12, 28, 10, 0, 0)


def jouer(*valeurs):
    g = GestionAlertes(load_config())
    g.demarrer(T0)
    for i, v in enumerate(valeurs):
        g.traiter(Mesure("T01", T0 + timedelta(seconds=10 * i), v, "°C"))
    return g


def genre(g, nom):
    return [a for a in g.journal if a.type == nom]


def test_une_alerte_par_episode():
    assert len(genre(jouer(29, 31, 32, 33), "seuil haut")) == 1


def test_retour_puis_nouvel_episode():
    a = genre(jouer(29, 31, 28, 31), "seuil haut")
    assert [x.status for x in a] == ["fermée", "ouverte"]


def test_egal_au_seuil():
    assert genre(jouer(29, 30), "seuil haut") == []


def test_variation():
    assert len(genre(jouer(20, 27), "variation")) == 1


def test_absence_ne_ferme_pas():
    assert genre(jouer(31, None), "seuil haut")[0].end is None


def test_silence_et_retour():
    g = jouer(20)
    g.verifier_silence(T0 + timedelta(seconds=29))
    assert g.journal == []
    g.verifier_silence(T0 + timedelta(seconds=30))
    alerte = [a for a in g.journal if a.sensor_id == "T01"][0]
    assert alerte.type == "silence"
    g.traiter(Mesure("T01", T0 + timedelta(seconds=40), 20, "°C"))
    assert alerte.status == "fermée"