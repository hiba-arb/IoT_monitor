from dataclasses import dataclass
from datetime import datetime

import yaml


@dataclass(frozen=True)
class Mesure:
    sensor_id: str
    timestamp: datetime
    value: float | None   
    unit: str


@dataclass
class Alerte:
    sensor_id: str
    type: str
    start: datetime
    end: datetime | None = None
    trigger_value: float | None = None
    id: int | None = None

    @property
    def status(self):
        return "ouverte" if self.end is None else "fermée"


def load_config(path="config.yaml"):
    with open(path, encoding="utf-8") as f:
        config = yaml.safe_load(f)
    if config["taille_fenetre"] <= 0 or config["delai_silence"] <= 0:
        raise ValueError("Fenêtre et délai doivent être positifs")
    for nom, c in config["capteurs"].items():
        if c["bas"] >= c["haut"] or c["delta"] <= 0:
            raise ValueError(f"Réglages incorrects pour {nom}")
    return config