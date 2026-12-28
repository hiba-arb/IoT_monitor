from src.generator import ecrire, generer
from src.models import load_config


def test_300_mesures_reproductibles():
    config = load_config()
    premiere = generer(config)
    assert len(premiere) == 300
    assert generer(config) == premiere


def test_ecriture(tmp_path):
    chemin = tmp_path / "essai.csv"
    ecrire(chemin, generer(load_config()))
    assert len(chemin.read_text(encoding="utf-8").splitlines()) == 301