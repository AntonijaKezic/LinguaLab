# LinguaLab AI – edukativna platforma za jezičnu svjesnost

LinguaLab je portfolio prototip za vježbanje i praćenje zadataka iz rimovanja, slogovne i fonemske svjesnosti. Projekt je razvijen u Pythonu uz Streamlit sučelje, SQLite bazu, analitiku i demonstracijski FastAPI.

> **Napomena:** LinguaLab je edukativni alat za vježbanje jezične svjesnosti i ne zamjenjuje stručnu logopedsku procjenu.

## Funkcionalnosti

- Sučelje u potpunosti na hrvatskom jeziku.
- Dosljedan vizualni identitet bez crvene boje.
- 24 demonstracijska zadatka u tri područja.
- Tri razine težine: početna, srednja i napredna.
- Odabir područja i razine prije ispitivanja.
- Automatsko bodovanje i objašnjenja odgovora.
- SQLite pohrana profila, pokušaja, rezultata po području i pojedinačnih odgovora.
- Migracija postojeće SQLite baze: nova tablica odgovora dodaje se bez brisanja postojećih podataka.
- Povijest pokušaja i graf napretka po profilu.
- Filtriranje rezultata i detaljna analiza pokušaja.
- Excel izvještaj s listovima Rezultati, Po područjima i Odgovori.
- Determinističke hrvatske preporuke; neobvezna OpenAI-kompatibilna integracija.
- FastAPI krajnje točke i automatska dokumentacija.
- pytest testovi bodovanja i rada baze.

## Pokretanje na Windowsu

Otvori mapu projekta u VS Codeu, zatim u PowerShell terminalu:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Ako PowerShell blokira aktivaciju virtualnog okruženja, možeš koristiti:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

Aplikacija će se otvoriti na lokalnoj adresi koju Streamlit ispiše u terminalu.

## Pokretanje testova

```powershell
pytest -q
```

## Pokretanje API-ja

U drugom terminalu, uz aktivirano virtualno okruženje:

```powershell
uvicorn api:app --reload
```

- Provjera rada: `http://127.0.0.1:8000/health`
- Dokumentacija: `http://127.0.0.1:8000/docs`

## Neobvezna AI integracija

Bez API ključa aplikacija koristi lokalne, determinističke preporuke. Za uključivanje AI generiranja:

1. Kopiraj `.env.example` u `.env`.
2. Unesi svoj ključ u `.env`.
3. Postavi varijablu okruženja prije pokretanja aplikacije ili koristi sigurno upravljanje tajnama.

Nemoj nikada spremati stvarni API ključ u GitHub repozitorij. U ovoj demonstraciji API poziv šalje samo agregirane rezultate po području, a ne imena ni pojedinačne odgovore.

## Struktura projekta

```text
LinguaLab_AI_Professional/
├── app.py
├── api.py
├── database.py
├── exercises.py
├── scoring.py
├── ai_feedback.py
├── excel_export.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── .streamlit/
│   └── config.toml
├── data/
├── tests/
│   ├── test_scoring.py
│   └── test_database.py
└── legacy_c/
    └── README.md
```

## Dizajn

Primijenjena su CRAP načela:
- Kontrast – čitljivost teksta i isticanje važnih radnji.
- Ponavljanje – dosljedne boje, tipografija i komponente.
- Poravnanje – zajednička mreža i rubovi sadržaja.
- Blizina – grupiranje povezanih informacija.

U sučelju su vidljivi i primjeri sedam načela dizajna interakcije: vidljivost, mogućnosti korištenja i oznake, ograničenja, povezanost kontrole i učinka, povratna informacija, dosljednost i mentalni modeli.

## Ograničenja i sljedeći razvoj

- Zadaci i pragovi nisu validirani na ciljnoj populaciji.
- Nema korisničke autentifikacije ni višekorisničkih ovlasti.
- AI preporuke su pomoćne i moraju se evaluirati prije ozbiljne uporabe.
- C implementacija izvornog studentskog projekta čuva se zasebno i još nije povezana s Python aplikacijom.
- Za produkcijsku primjenu potrebni su sigurnosni pregled, privatnost, kontrola pristupa, stručna validacija sadržaja i testiranje opterećenja.

## Tehnologije

Python · Streamlit · SQLite · Pandas · OpenPyXL · FastAPI · Pydantic · pytest
