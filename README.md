# LinguaLab – edukativna platforma za jezičnu svjesnost

**LinguaLab** je Python aplikacija namijenjena podršci logopedima u organizaciji, provedbi i praćenju edukativnih aktivnosti za razvoj jezične svjesnosti.

Aplikacija obuhvaća tri područja: rimovanje, slogovnu svjesnost i fonemsku svjesnost. Omogućuje evidentiranje ispitanika, provedbu zadataka, automatsko bodovanje, analizu rezultata i izradu PDF izvještaja.

> **Napomena:** LinguaLab je edukativni prototip. Ne zamjenjuje stručnu logopedsku procjenu, dijagnostiku ni individualizirani terapijski plan.

## Glavne funkcionalnosti

- Korisničko sučelje na hrvatskom jeziku.
- Organizacija i evidencija profila ispitanika.
- Tri područja jezične svjesnosti: rimovanje, slogovna i fonemska svjesnost.
- 24 demonstracijska zadatka raspoređena u tri područja.
- Tri razine težine: početna, srednja i napredna.
- Odabir područja i razine prije provedbe ispitivanja.
- Automatsko bodovanje i objašnjenja odgovora.
- Pohrana podataka u SQLite bazu.
- Evidencija pokušaja, rezultata po područjima i pojedinačnih odgovora.
- Pregled povijesti ispitivanja i praćenje napretka.
- Grafički prikaz rezultata i analiza uspješnosti.
- Lokalno generirane, determinističke edukativne preporuke.
- Izrada PDF izvještaja.
- Zasebna FastAPI komponenta s krajnjim točkama i automatskom API dokumentacijom.
- pytest testovi za provjeru bodovanja i rada baze podataka.

## Tehnologije

| Tehnologija | Namjena |
|---|---|
| Python | Glavni programski jezik |
| Streamlit | Korisničko sučelje |
| SQLite | Lokalna pohrana podataka |
| FastAPI | REST API komponenta |
| Pydantic | Validacija API podataka |
| ReportLab | Generiranje PDF izvještaja |
| pytest | Automatizirano testiranje |

## Arhitektura projekta

Aplikacija je organizirana u zasebne module:

- `app.py` – glavno Streamlit korisničko sučelje.
- `database.py` – upravljanje SQLite bazom i podacima.
- `exercises.py` – demonstracijski zadaci i njihove karakteristike.
- `scoring.py` – logika bodovanja.
- `ai_feedback.py` – lokalne edukativne preporuke.
- `pdf_report.py` – generiranje PDF izvještaja.
- `api.py` – FastAPI aplikacija i REST krajnje točke.
- `tests/` – automatizirani testovi.

**Napomena o API-ju:** FastAPI je zasebna komponenta projekta. Streamlit aplikacija koristi funkcije za izravan pristup bazi podataka; FastAPI služi kao zasebno dostupno API sučelje. Projekt ne zahtijeva vanjski OpenAI API ključ niti plaćene AI usluge.

## Pokretanje aplikacije na Windowsu

Preduvjet je instaliran Python 3.13.

Otvori mapu projekta u VS Codeu i pokreni PowerShell terminal.

### 1. Kreiranje virtualnog okruženja

```powershell
py -3.13 -m venv .venv
```

### 2. Aktivacija virtualnog okruženja

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Instalacija ovisnosti

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Pokretanje aplikacije

```powershell
streamlit run app.py
```

Streamlit će ispisati lokalnu adresu aplikacije, najčešće:

`http://localhost:8501`

Ako PowerShell blokira aktivaciju virtualnog okruženja, može se koristiti izravno Python iz virtualnog okruženja:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

## Pokretanje testova

Za pokretanje automatiziranih testova:

```powershell
pytest -q
```

Testovi obuhvaćaju provjeru logike bodovanja i rada baze podataka.

## Pokretanje FastAPI komponente

FastAPI se može pokrenuti zasebno u drugom terminalu, uz aktivirano virtualno okruženje:

```powershell
uvicorn api:app --reload
```

Dostupne adrese:

- Provjera rada API-ja: `http://127.0.0.1:8000/health`
- Automatska API dokumentacija: `http://127.0.0.1:8000/docs`

## Privatnost i pohrana podataka

LinguaLab koristi lokalnu SQLite bazu za pohranu profila ispitanika, rezultata i pojedinačnih odgovora.

Lokalna baza i povjerljive konfiguracijske datoteke isključene su iz Git verzioniranja putem `.gitignore` datoteke.

U javni GitHub repozitorij ne treba postavljati stvarne osobne podatke ispitanika, lokalne baze ni tajne pristupne podatke.

## Dizajn korisničkog sučelja

Vizualni identitet razvijen je primjenom CRAP načela:

- **Kontrast (Contrast)** – naglašavanje važnih elemenata i poboljšanje čitljivosti.
- **Ponavljanje (Repetition)** – dosljedna uporaba boja, tipografije i komponenti.
- **Poravnanje (Alignment)** – strukturiran raspored elemenata.
- **Blizina (Proximity)** – grupiranje povezanih informacija.

U dizajnu interakcije primijenjena su i sljedeća načela: vidljivost, mogućnosti korištenja i oznake, ograničenja, povezanost kontrole i učinka, povratna informacija, dosljednost i mentalni modeli.

## Ograničenja i budući razvoj

- Demonstracijski zadaci i kriteriji bodovanja zahtijevaju stručnu validaciju.
- Rezultati nisu namijenjeni samostalnom postavljanju dijagnoze.
- Trenutačna verzija nema potpunu višekorisničku autentifikaciju i sustav ovlasti.
- Potrebna su daljnja testiranja uporabljivosti i stručna evaluacija sadržaja.
- Budući razvoj može obuhvatiti proširenje biblioteke zadataka, dodatne analitičke mogućnosti i unapređenje API komponente.

---

**LinguaLab**  
Edukativna platforma za jezičnu svjesnost  
Python · Streamlit · SQLite · FastAPI · ReportLab · pytest