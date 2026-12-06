# Kafejnīca „Pupiņa”

Vienkārša kafejnīcas pasūtījumu tīmekļa lietotne. Klients pārlūkā redz ēdienkarti,
izvēlas ēdienus un nosūta pasūtījumu, pēc tam pēc numura pārbauda tā statusu.
Barista statusu maina ar API (`jauns → gatavo → gatavs → izsniegts`).

Tehnoloģijas: HTML, CSS, JavaScript (`fetch`), Python 3 + Flask, SQLite.
Visas prasības ir failā [prasibas.md](prasibas.md).

## Uzstādīšana

1. Vajadzīgs **Python 3** (pārbaude: `python --version`).
2. Projekta mapē instalē Flask (vienīgā ārējā bibliotēka):
   ```
   python -m pip install -r requirements.txt
   ```

## Palaišana

```
python app.py
```

Pēc tam pārlūkā atver `http://127.0.0.1:5000`. Serveri aptur ar **Ctrl+C**.

Datubāze `kafejnica.db` izveidojas automātiski pirmajā palaišanas reizē
(no `shema.sql` un `sakuma_dati.sql`). Lai sāktu no jauna ar sākuma datiem,
apturi serveri, izdzēs `kafejnica.db` un palaid vēlreiz.

## Testi

```
python testi.py          # visi 26 testi
python testi.py db       # datu bāzes shēma (7)
python testi.py sql      # SQL vaicājumi (3)
python testi.py api      # REST API (13)
python testi.py ui       # saskarnes faili (3)
```

Katrs API tests izmanto savu pagaidu datubāzi, tāpēc `kafejnica.db` dati netiek mainīti.

SQL vaicājumu var izpildīt ar sākuma datiem: `python palaist_sql.py vaicajumi/v1.sql`.

## Failu struktūra

```
mi-pd5-kafejnica/
├── app.py              Flask serveris un REST API
├── static/             saskarne
│   ├── index.html        lapas struktūra
│   ├── style.css         izskats
│   └── app.js            darbība (fetch uz API)
├── shema.sql           datubāzes tabulas
├── sakuma_dati.sql     sākuma dati (8 ēdieni, 5 pasūtījumi)
├── vaicajumi/          SQL vaicājumi v1.sql–v3.sql
├── palaist_sql.py      SQL vaicājuma izpilde ar sākuma datiem
├── testi.py            automātiskie testi
├── requirements.txt    vajadzīgās bibliotēkas (Flask)
├── prasibas.md         lietotnes prasības
└── kafejnica.db        datubāze (izveidojas automātiski, nav Git)
```

## REST API

Visi pieprasījumi un atbildes ir JSON. Kļūdas gadījumā atbilde ir `{"kluda": "..."}`.

| Metode un adrese | Ko dara | Pieprasījuma piemērs | Statusa kodi |
|---|---|---|---|
| `GET /api/edieni` | pieejamo ēdienu saraksts, pēc kategorijas un cenas | – | 200 |
| `POST /api/pasutijumi` | izveido pasūtījumu | `{"klients": "Marta", "rindas": [{"ediena_id": 2, "daudzums": 2}]}` | 201 – izveidots, 400 – kļūdaini dati |
| `GET /api/pasutijumi/<id>` | viens pasūtījums ar rindām un kopsummu | – | 200 – atrasts, 404 – nav |
| `PATCH /api/pasutijumi/<id>` | maina statusu par vienu soli uz priekšu | `{"statuss": "gatavo"}` | 200 – mainīts, 400 – neatļauta maiņa, 404 – nav |

Naudas summas API ir **centos** (piem., `cena_centi: 250` = 2,50 €).
