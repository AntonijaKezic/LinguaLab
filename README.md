# LinguaLab

LinguaLab je Python aplikacija za izradu, provedbu i praćenje edukativnih zadataka iz jezične svjesnosti. Namijenjena je kao pomoćni alat u logopedskom radu.

Obuhvaća tri područja: rimovanje, slogovnu i fonemsku svjesnost.

> LinguaLab je edukativni prototip i ne zamjenjuje stručnu logopedsku procjenu.

## Funkcionalnosti

- Evidencija profila ispitanika.
- 24 ugrađena zadatka u tri područja i tri razine težine.
- Izrada, uređivanje i ponovno korištenje vlastitih testova.
- Četiri vrste zadataka: višestruki izbor, upis odgovora, povezivanje parova i otvoreni odgovor.
- Automatsko bodovanje i ručno vrednovanje otvorenih zadataka.
- Pohrana rezultata i pregled napretka.
- Lokalne edukativne preporuke prema rezultatima.
- Izrada PDF izvještaja.

## Tehnologije

Python · Streamlit · SQLite · Pandas · Altair · FastAPI · ReportLab · pytest

## Struktura projekta

- `app.py` – korisničko sučelje.
- `database.py` – rad s SQLite bazom.
- `exercises.py` – ugrađeni zadaci.
- `scoring.py` – bodovanje zadataka.
- `recommendations.py` – lokalne edukativne preporuke.
- `pdf_report.py` – izrada PDF izvještaja.
- `api.py` – zaseban demonstracijski REST API.
- `tests/` – automatizirani testovi.

FastAPI komponenta pokreće se zasebno i nije povezana sa Streamlit sučeljem.

## Pokretanje

Potrebni su Python 3.13 i PowerShell.

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

## Testiranje

```powershell
pytest -q
```

## REST API (neobavezno)

```powershell
uvicorn api:app --reload
```

Dokumentacija: `http://127.0.0.1:8000/docs`

## Ograničenja

Ugrađeni zadaci nisu standardizirani ni klinički validirani. Rezultati služe edukativnom praćenju i ne predstavljaju dijagnostičku procjenu.