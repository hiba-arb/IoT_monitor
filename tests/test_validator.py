import pytest

from src.models import load_config
from src.validator import Validateur, valider_fichier

CONFIG = load_config()


def ligne(**changements):
    base = {"sensor_id": "T01", "timestamp": "2026-12-28T10:00:10",
            "value": "22", "unit": "°C"}
    return base | changements


@pytest.mark.parametrize("changements, motif", [
    ({"sensor_id": "X99"}, "capteur inconnu"),
    ({"unit": "%"}, "mauvaise unité"),
    ({"value": "abc"}, "valeur non numérique"),
    ({"value": "nan"}, "valeur non numérique"),
    ({"value": "inf"}, "valeur non numérique"),
    ({"timestamp": "hier"}, "horodatage invalide"),
])
def test_rejets(changements, motif):
    assert Validateur(CONFIG).valider(ligne(**changements)) == (None, motif)


def test_doublons():
    v = Validateur(CONFIG)
    v.valider(ligne())
    assert v.valider(ligne())[1] == "doublon"
    assert v.valider(ligne(value="25"))[1] == "doublon en conflit"


def test_hors_ordre():
    v = Validateur(CONFIG)
    v.valider(ligne())
    ancienne = ligne(timestamp="2026-12-28T10:00:00")
    assert v.valider(ancienne)[1] == "hors ordre"


def test_absente_et_zero():
    assert Validateur(CONFIG).valider(ligne(value=""))[0].value is None
    assert Validateur(CONFIG).valider(ligne(value="0"))[0].value == 0.0


def test_fichiers():
    acceptees, rejets = valider_fichier("data/mesures.csv", CONFIG)
    assert (len(acceptees), len(rejets)) == (300, 0)
    acceptees, rejets = valider_fichier("data/erreurs.csv", CONFIG)
    assert (len(acceptees), len(rejets)) == (2, 6)