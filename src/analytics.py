import sympy as sp

from src.models import load_config
from src.validator import valider_fichier


def stats_fenetre(valeurs):
    """valeurs : liste de nombres ou None (absent)."""
    valides = [v for v in valeurs if v is not None]  
    n = len(valides)
    if n == 0:
        return {"n": 0, "min": None, "max": None, "moyenne": None, "formule": None}
    xs = sp.symbols(f"x1:{n + 1}")         
    formule = sp.Add(*xs) / n              
    moyenne = float(formule.subs(dict(zip(xs, valides))))
    return {"n": n, "min": min(valides), "max": max(valides),
            "moyenne": round(moyenne, 2), "formule": sp.latex(formule)}


def fenetres(mesures, taille=10):
    par_capteur = {}
    for m in mesures:
        par_capteur.setdefault(m.sensor_id, []).append(m)

    resultats = []
    for capteur, liste in par_capteur.items():
        for i in range(0, len(liste), taille):
            bloc = liste[i:i + taille]
            stats = stats_fenetre([m.value for m in bloc])
            stats.update(capteur=capteur, fenetre=i // taille + 1,
                         complete=len(bloc) == taille)
            resultats.append(stats)
    return resultats


if __name__ == "__main__":
    config = load_config()
    mesures, _ = valider_fichier("data/mesures.csv", config)
    for f in fenetres(mesures, config["taille_fenetre"]):
        print(f["capteur"], f["fenetre"], "n =", f["n"], "min =", f["min"],
              "max =", f["max"], "moy =", f["moyenne"])