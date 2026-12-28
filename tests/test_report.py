from src.engine import Moteur
from src.models import load_config
from src.report import construire_rapport, envoyer, export_csv


def rejouer():
    m = Moteur(load_config(), "data/mesures.csv")
    m.tout()
    return m


def test_export():
    assert len(export_csv(rejouer().alertes.journal).splitlines()) == 8


def test_piece_jointe():
    message = construire_rapport(rejouer())
    assert [p.get_filename() for p in message.iter_attachments()] == ["journal.csv"]


def test_serveur_arrete():
    ok, _ = envoyer(construire_rapport(rejouer()), "localhost", 1)
    assert ok is False