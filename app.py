"""Kafejnīcas „Pupiņa” serveris: REST API un saskarnes faili.

Palaišana: python app.py, pēc tam pārlūkā http://127.0.0.1:5000
"""
import os
import sqlite3
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

# Mape, kurā atrodas šis fails (tajā ir arī shema.sql, sakuma_dati.sql un static/)
MAPE = Path(__file__).resolve().parent
STATIC_MAPE = MAPE / "static"

# Pasūtījuma statusi pareizajā secībā (P1: mainās tikai uz priekšu par vienu soli)
STATUSI = ["jauns", "gatavo", "gatavs", "izsniegts"]

app = Flask(__name__, static_folder=None)
app.config.setdefault("KAFEJNICA_DB", "kafejnica.db")
# JSON atbildēs garumzīmes rāda kā burtus, nevis kā \u kodus
app.json.ensure_ascii = False


# ---------- Datu bāze ----------

def db_cels():
    """Datubāzes faila ceļš. Relatīvu ceļu rēķina no app.py mapes."""
    cels = Path(app.config["KAFEJNICA_DB"])
    if not cels.is_absolute():
        cels = MAPE / cels
    return cels


def izveidot_db(cels):
    """Izveido jaunu datubāzi: vispirms shema.sql, tad sakuma_dati.sql."""
    shema = (MAPE / "shema.sql").read_text(encoding="utf-8")
    dati = (MAPE / "sakuma_dati.sql").read_text(encoding="utf-8")
    db = sqlite3.connect(cels)
    try:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(shema)
        db.executescript(dati)
        db.commit()
    except Exception:
        # Ja izveide neizdevās pusē, nepabeigto failu izdzēš
        db.close()
        os.remove(cels)
        raise
    db.close()


def atvert_db():
    """Atver savienojumu ar datubāzi. Ja faila vēl nav, to vispirms izveido."""
    cels = db_cels()  # ceļu nolasa katru reizi no jauna
    if not cels.exists():
        izveidot_db(cels)
    db = sqlite3.connect(cels)
    db.row_factory = sqlite3.Row  # kolonnas var lasīt pēc nosaukuma
    db.execute("PRAGMA foreign_keys = ON")
    return db


# ---------- Palīgfunkcijas ----------

def kluda(teksts, kods):
    """Kļūdas atbilde: {"kluda": "..."} ar norādīto statusa kodu."""
    return jsonify({"kluda": teksts}), kods


def ir_vesels_skaitlis(vertiba):
    """True, ja vērtība ir vesels skaitlis. True/False neskaitās (Python tos uzskata par int)."""
    return isinstance(vertiba, int) and not isinstance(vertiba, bool)


def nolasit_pasutijumu(db, pasutijuma_id):
    """Nolasa vienu pasūtījumu ar rindām un kopsummu. Ja pasūtījuma nav, atgriež None."""
    p = db.execute(
        "SELECT id, klients, statuss, izveidots FROM pasutijumi WHERE id = ?",
        (pasutijuma_id,),
    ).fetchone()
    if p is None:
        return None
    rindas = db.execute(
        "SELECT e.nosaukums, r.daudzums, r.cena_centi "
        "FROM pasutijuma_rindas r JOIN edieni e ON e.id = r.ediena_id "
        "WHERE r.pasutijuma_id = ? ORDER BY r.id",
        (pasutijuma_id,),
    ).fetchall()
    rindas = [dict(r) for r in rindas]
    # Kopsumma pēc cenas pasūtīšanas brīdī (cena no pasutijuma_rindas)
    kopsumma = sum(r["daudzums"] * r["cena_centi"] for r in rindas)
    return {
        "id": p["id"],
        "klients": p["klients"],
        "statuss": p["statuss"],
        "izveidots": p["izveidots"],
        "rindas": rindas,
        "kopsumma_centi": kopsumma,
    }


# ---------- Saskarnes faili ----------

@app.get("/")
def sakums():
    return send_from_directory(STATIC_MAPE, "index.html")


@app.get("/style.css")
def stils():
    return send_from_directory(STATIC_MAPE, "style.css")


@app.get("/app.js")
def skripts():
    return send_from_directory(STATIC_MAPE, "app.js")


# ---------- REST API ----------

@app.get("/api/edieni")
def edienkarte():
    """Ēdienkarte: tikai pieejamie ēdieni, pēc kategorijas un cenas."""
    db = atvert_db()
    try:
        rindas = db.execute(
            "SELECT id, nosaukums, kategorija, cena_centi FROM edieni "
            "WHERE pieejams = 1 ORDER BY kategorija, cena_centi"
        ).fetchall()
    finally:
        db.close()
    return jsonify([dict(r) for r in rindas]), 200


@app.post("/api/pasutijumi")
def izveidot_pasutijumu():
    """Izveido jaunu pasūtījumu. Kļūdaini dati → 400, veiksmīgi → 201."""
    # 1. Pieprasījumam jābūt JSON objektam
    dati = request.get_json(silent=True)
    if not isinstance(dati, dict):
        return kluda("Pieprasījumam jābūt JSON objektam", 400)

    # 2.–4. Klienta vārds: teksts, pēc atstarpju noņemšanas nav tukšs un ≤ 40 rakstzīmes
    klients = dati.get("klients")
    if not isinstance(klients, str):
        return kluda("Jānorāda klienta vārds", 400)
    klients = klients.strip()
    if not klients:
        return kluda("Klienta vārds nedrīkst būt tukšs", 400)
    if len(klients) > 40:
        return kluda("Klienta vārds nedrīkst būt garāks par 40 rakstzīmēm", 400)

    # 5. Rindām jābūt sarakstam ar vismaz vienu rindu
    rindas = dati.get("rindas")
    if not isinstance(rindas, list) or len(rindas) == 0:
        return kluda("Pasūtījumā jābūt vismaz vienai rindai", 400)

    # 6.–8. Katra rinda: ediena_id un daudzums ir veseli skaitļi, daudzums 1–10.
    # P2: vienāda ēdiena rindas uzreiz saskaita kopā.
    apvienots = {}  # {ediena_id: kopējais daudzums}
    for rinda in rindas:
        if not isinstance(rinda, dict) or "ediena_id" not in rinda or "daudzums" not in rinda:
            return kluda("Nederīga pasūtījuma rinda", 400)
        ediena_id = rinda["ediena_id"]
        daudzums = rinda["daudzums"]
        if not ir_vesels_skaitlis(ediena_id):
            return kluda("Nederīgs ēdiena numurs", 400)
        if not ir_vesels_skaitlis(daudzums) or not 1 <= daudzums <= 10:
            return kluda("Daudzumam jābūt veselam skaitlim no 1 līdz 10", 400)
        apvienots[ediena_id] = apvienots.get(ediena_id, 0) + daudzums

    # 9. P2: arī apvienotajam daudzumam jābūt 1–10
    for daudzums in apvienots.values():
        if daudzums > 10:
            return kluda("Viena ēdiena kopējais daudzums nedrīkst pārsniegt 10", 400)

    db = atvert_db()
    try:
        # 10.–11. Katrs ēdiens eksistē un ir pieejams (P3). Cenu atceras saglabāšanai.
        cenas = {}
        for ediena_id in apvienots:
            e = db.execute(
                "SELECT nosaukums, cena_centi, pieejams FROM edieni WHERE id = ?",
                (ediena_id,),
            ).fetchone()
            if e is None:
                return kluda(f"Ēdiens Nr. {ediena_id} neeksistē", 400)
            if e["pieejams"] != 1:
                return kluda(f"Ēdiens „{e['nosaukums']}” šobrīd nav pieejams", 400)
            cenas[ediena_id] = e["cena_centi"]

        # P4: visas pārbaudes jau izdevušās. Saglabā vienā transakcijā:
        # ja kaut kas neizdodas, `with db` atsauc visu (ne pasūtījums, ne rindas nepaliek).
        with db:
            kursors = db.execute("INSERT INTO pasutijumi (klients) VALUES (?)", (klients,))
            pasutijuma_id = kursors.lastrowid
            for ediena_id, daudzums in apvienots.items():
                db.execute(
                    "INSERT INTO pasutijuma_rindas (pasutijuma_id, ediena_id, daudzums, cena_centi) "
                    "VALUES (?, ?, ?, ?)",
                    (pasutijuma_id, ediena_id, daudzums, cenas[ediena_id]),
                )

        pasutijums = nolasit_pasutijumu(db, pasutijuma_id)
    finally:
        db.close()

    return jsonify({
        "id": pasutijums["id"],
        "klients": pasutijums["klients"],
        "statuss": pasutijums["statuss"],
        "kopsumma_centi": pasutijums["kopsumma_centi"],
    }), 201


@app.get("/api/pasutijumi/<int:pasutijuma_id>")
def skatit_pasutijumu(pasutijuma_id):
    """Viens pasūtījums ar rindām. Atrasts → 200, nav → 404."""
    db = atvert_db()
    try:
        pasutijums = nolasit_pasutijumu(db, pasutijuma_id)
    finally:
        db.close()
    if pasutijums is None:
        return kluda(f"Pasūtījums Nr. {pasutijuma_id} nav atrasts", 404)
    return jsonify(pasutijums), 200


@app.patch("/api/pasutijumi/<int:pasutijuma_id>")
def mainit_statusu(pasutijuma_id):
    """Maina pasūtījuma statusu tikai uz nākamo soli (P1)."""
    db = atvert_db()
    try:
        # 1. Pasūtījumam jāeksistē → citādi 404
        p = db.execute(
            "SELECT statuss FROM pasutijumi WHERE id = ?", (pasutijuma_id,)
        ).fetchone()
        if p is None:
            return kluda(f"Pasūtījums Nr. {pasutijuma_id} nav atrasts", 404)

        # 2. Jaunajam statusam jābūt atļautam → citādi 400
        dati = request.get_json(silent=True)
        jauns = dati.get("statuss") if isinstance(dati, dict) else None
        if jauns not in STATUSI:
            return kluda("Nederīgs statuss. Atļautie: " + ", ".join(STATUSI), 400)

        # 3. Tikai viens solis uz priekšu → citādi 400
        pasreizejais = STATUSI.index(p["statuss"])
        if STATUSI.index(jauns) != pasreizejais + 1:
            if pasreizejais + 1 < len(STATUSI):
                return kluda(
                    f"Statusu var mainīt tikai uz nākamo: {STATUSI[pasreizejais + 1]}", 400)
            return kluda("Pasūtījums jau ir izsniegts, statusu vairs nevar mainīt", 400)

        # 4. Saglabā un atgriež visu pasūtījumu → 200
        with db:
            db.execute(
                "UPDATE pasutijumi SET statuss = ? WHERE id = ?", (jauns, pasutijuma_id)
            )
        pasutijums = nolasit_pasutijumu(db, pasutijuma_id)
    finally:
        db.close()
    return jsonify(pasutijums), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
