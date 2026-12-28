import csv
import io
import json
import os
import smtplib
from email.message import EmailMessage

from src.analytics import stats_fenetre

CHAMPS = ["id", "capteur", "type", "debut", "fin", "valeur", "etat"]


def lignes_journal(alertes):
    return [{"id": a.id, "capteur": a.sensor_id, "type": a.type,
             "debut": a.start.isoformat(),
             "fin": a.end.isoformat() if a.end else "",
             "valeur": a.trigger_value, "etat": a.status} for a in alertes]


def export_csv(alertes):
    sortie = io.StringIO()
    writer = csv.DictWriter(sortie, fieldnames=CHAMPS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(lignes_journal(alertes))
    return sortie.getvalue()


def export_json(alertes):
    return json.dumps(lignes_journal(alertes), ensure_ascii=False, indent=2)


def construire_rapport(moteur, destinataire="utilisateur@exemple.com"):
    texte = ["Rapport de surveillance IoT", ""]
    heures = [m.timestamp for m in moteur.mesures]
    if heures:
        texte.append(f"Période : {min(heures)} à {max(heures)}")
    texte.append(f"Acceptées : {len(moteur.mesures)}")
    texte.append(f"Rejetées : {len(moteur.rejets)}")
    texte.append(f"Alertes : {len(moteur.alertes.journal)}")
    texte.append("")
    for nom in moteur.config["capteurs"]:
        s = stats_fenetre([m.value for m in moteur.mesures if m.sensor_id == nom])
        texte.append(f"{nom} : min={s['min']} max={s['max']} moyenne={s['moyenne']}")

    message = EmailMessage()
    message["Subject"] = "Rapport de surveillance IoT"
    message["From"] = "surveillance@exemple.com"
    message["To"] = destinataire
    message.set_content("\n".join(texte))
    message.add_attachment(export_csv(moteur.alertes.journal),
                           subtype="csv", filename="journal.csv")
    return message


def envoyer(message, hote=None, port=None):
    hote = hote or os.getenv("SMTP_HOST", "localhost")
    port = port or int(os.getenv("SMTP_PORT", "1025"))
    try:
        with smtplib.SMTP(hote, port, timeout=5) as serveur:
            serveur.send_message(message)
        return True, "Rapport envoyé"
    except (OSError, smtplib.SMTPException) as erreur:
        return False, f"Échec de l'envoi : {erreur}"