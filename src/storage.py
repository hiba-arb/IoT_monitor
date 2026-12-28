import sqlite3
from contextlib import closing


def sauvegarder(moteur, chemin="iot.db"):
    with closing(sqlite3.connect(chemin)) as db, db:
        db.executescript("""
            DROP TABLE IF EXISTS mesures;
            DROP TABLE IF EXISTS rejets;
            DROP TABLE IF EXISTS alertes;
            CREATE TABLE mesures (capteur TEXT, heure TEXT, valeur REAL,
                                  unite TEXT, UNIQUE (capteur, heure));
            CREATE TABLE rejets (ligne INTEGER, motif TEXT);
            CREATE TABLE alertes (id INTEGER PRIMARY KEY, capteur TEXT,
                                  type TEXT, debut TEXT, fin TEXT, valeur REAL);
        """)
        db.executemany("INSERT INTO mesures VALUES (?,?,?,?)",
                       [(m.sensor_id, m.timestamp.isoformat(), m.value, m.unit)
                        for m in moteur.mesures])
        db.executemany("INSERT INTO rejets VALUES (?,?)", moteur.rejets)
        db.executemany("INSERT INTO alertes VALUES (?,?,?,?,?,?)",
                       [(a.id, a.sensor_id, a.type, a.start.isoformat(),
                         a.end.isoformat() if a.end else None, a.trigger_value)
                        for a in moteur.alertes.journal])