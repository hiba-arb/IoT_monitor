from src.analytics import fenetres, stats_fenetre
from src.models import load_config
from src.validator import Validateur


def test_zero_compte():
    s = stats_fenetre([0.0, 10.0])
    assert (s["n"], s["min"], s["moyenne"]) == (2, 0.0, 5.0)


def test_absence_ignoree():
    s = stats_fenetre([None, 10.0, 20.0])
    assert (s["n"], s["moyenne"]) == (2, 15.0)


def test_fenetre_vide():
    s = stats_fenetre([None] * 10)
    assert s["moyenne"] is None and s["min"] is None


def test_fenetre_incomplete():
    v = Validateur(load_config())
    m, _ = v.valider({"sensor_id": "T01", "timestamp": "2026-12-28T10:00:00",
                      "value": "20", "unit": "°C"})
    assert fenetres([m])[0]["complete"] is False


def test_doublon_ne_change_pas_la_moyenne():
    v = Validateur(load_config())
    ligne = {"sensor_id": "T01", "timestamp": "2026-12-28T10:00:00",
             "value": "20", "unit": "°C"}
    recues = [v.valider(ligne)[0], v.valider(ligne)[0]]
    mesures = [m for m in recues if m is not None]
    assert fenetres(mesures)[0]["n"] == 1
    assert fenetres(mesures)[0]["moyenne"] == 20.0