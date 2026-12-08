# LinguaLab

**LinguaLab** is an educational web application for practicing and assessing phonological awareness through interactive language exercises.

🌐 **[Try LinguaLab](https://lingualab.streamlit.app/)**

## About the project

LinguaLab provides a simple environment for conducting exercises in phonological awareness, tracking assessment results, and generating reports.

The project was developed as a student project and demonstrates the use of Python, Streamlit, SQLite, and automated testing in a practical application.

## Features

- Interactive exercises in rhyming, syllable awareness, and phonemic awareness
- Three difficulty levels: beginner, intermediate, and advanced
- Custom exercise creation and editing
- Support for multiple task types
- Automatic scoring and assessment summaries
- Local rule-based recommendations
- PDF report generation
- SQLite database for storing students, exercises, and assessment results
- Separate FastAPI demonstration API

## Tech stack

- **Python**
- **Streamlit** – web application interface
- **SQLite** – database
- **FastAPI** – demonstration API
- **ReportLab** – PDF report generation
- **pytest** – automated testing

## Run locally

1. Clone the repository:

   ```bash
   git clone https://github.com/AntonijaKezic/LinguaLab.git
   cd LinguaLab
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the application:

   ```bash
   streamlit run app.py
   ```

## Run tests

```bash
python -m pytest -q
```

## Project links

- **Live application:** https://lingualab.streamlit.app/
- **GitHub repository:** https://github.com/AntonijaKezic/LinguaLab

## Note

LinguaLab is an educational project and its reports are intended for informational purposes. They do not represent a clinical diagnosis or professional assessment.
