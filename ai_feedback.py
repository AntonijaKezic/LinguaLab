"""Lokalne, determinističke edukativne preporuke za LinguaLab.

Modul ne koristi internet, vanjske API-je, API ključeve ni plaćene usluge.
"""
from __future__ import annotations

PASS_MARK = 70

# Više varijanti po području omogućuje korisniku da zatraži drugi lokalni prijedlog.
# Varijante su unaprijed pripremljene i ne šalju podatke izvan računala.
PRACTICE_IDEAS = {
    "Rimovanje": {
        "practice": [
            "Odaberite poznatu riječ, primjerice „pas”, pa zajedno pronađite riječi koje završavaju slično. Izgovarajte parove naglas i provjerite zvuče li završeci jednako.",
            "Igrajte igru „Što se rimuje?”. Ponudite dvije riječi, a zatim odaberite onu koja se rimuje s početnom riječju. Nakon toga pokušajte sami smisliti novi par.",
            "Složite kartice sa slikama u parove koji se rimuju. Najprije koristite očite primjere, a zatim postupno uključujte manje poznate riječi.",
        ],
        "maintain": [
            "Smislite kratke, šaljive stihove u kojima se ponavljaju rime. Pokušajte pronaći više različitih riječi koje se rimuju s istom početnom riječi.",
            "Igrajte igru rimovanja u krugu: svaka osoba dodaje novu riječ koja se rimuje s prethodnom. Ako zapne, zajedno izgovorite završetke riječi.",
            "Čitajte kratke pjesmice i zastanite prije završne riječi stiha. Predložite riječ koja bi se mogla rimovati, a zatim usporedite s izvornim stihom.",
        ],
    },
    "Slogovna svjesnost": {
        "practice": [
            "Pljeskajte slogove u imenima osoba, životinja i predmeta. Zatim izgovorite slogove polako i spojite ih u cijelu riječ.",
            "Razdijelite poznate riječi na slogove uz kuckanje prstom po stolu. Počnite s kraćim riječima, a zatim prijeđite na dulje.",
            "Odaberite nekoliko slika i izgovorite naziv svake slike slog po slog. Prebrojite slogove i usporedite koje riječi imaju jednak broj slogova.",
        ],
        "maintain": [
            "Igrajte igru razvrstavanja riječi prema broju slogova. Za svaku riječ izgovorite slogove, označite ih pljeskom i smjestite riječ u odgovarajuću skupinu.",
            "U svakodnevnim situacijama odaberite nekoliko predmeta i rastavite njihove nazive na slogove. Zatim pokušajte izgovoriti slogove obrnutim redoslijedom pa provjerite kako zvuče.",
            "Smišljajte nizove riječi s dva, tri ili više slogova. Izgovorite svaki slog jasno, a zatim ih spojite u jednu cjelovitu riječ.",
        ],
    },
    "Fonemska svjesnost": {
        "practice": [
            "Izdvajajte prvi glas u kratkim, poznatim riječima. Zatim pokušajte prepoznati i posljednji glas, uz polagano izgovaranje riječi.",
            "Odaberite jednostavne riječi i izgovorite ih glas po glas, a zatim spojite glasove u cijelu riječ. Počnite s riječima od dva ili tri glasa.",
            "Igrajte igru „Koja riječ počinje ovim glasom?”. Izgovorite glas, a zatim pronađite predmete ili slike čiji nazivi počinju tim glasom.",
        ],
        "maintain": [
            "Uspoređujte riječi koje se razlikuju samo po jednom glasu. Jasno izgovorite početne glasove i poslušajte kako se mijenja značenje riječi.",
            "Igrajte igru dodavanja ili uklanjanja početnog glasa u jednostavnim riječima. Izgovorite riječ polako i pratite kako se mijenja kada promijenite jedan glas.",
            "Slušajte kratke riječi i odredite prvi, srednji ili posljednji glas. Zatim sastavite novu riječ spajanjem pojedinačno izgovorenih glasova.",
        ],
    },
}


def _normalize(category_results):
    """Prihvaća rječnik područje -> rezultat ili listu rezultata iz baze."""
    if isinstance(category_results, list):
        category_results = {row["category"]: row for row in category_results}
    normalized = []
    for category, values in (category_results or {}).items():
        score = float(values.get("score", 0) or 0)
        maximum = float(values.get("max_score", 0) or 0)
        raw_percentage = values.get("percentage")
        percentage = float(raw_percentage) if raw_percentage is not None else (score / maximum * 100 if maximum else 0)
        normalized.append({
            "category": str(category),
            "score": score,
            "max_score": maximum,
            "percentage": round(max(0.0, min(100.0, percentage)), 1),
        })
    return sorted(normalized, key=lambda item: (item["percentage"], item["category"]))


def generate_local_recommendations(category_results, variant=0):
    """Vraća strukturirane lokalne preporuke; variant bira alternativni savjet."""
    rows = _normalize(category_results)
    recommendations = []
    for row in rows:
        category = row["category"]
        group = PRACTICE_IDEAS.get(category)
        if group:
            kind = "practice" if row["percentage"] < PASS_MARK else "maintain"
            choices = group[kind]
            advice = choices[int(variant) % len(choices)]
        elif row["percentage"] < PASS_MARK:
            advice = "Ponovite nekoliko zadataka iz ovog područja. Započnite jednostavnijim primjerima, izgovarajte ih polako i postupno prijeđite na zahtjevnije primjere."
        else:
            advice = "Održavajte vještinu kratkim i raznovrsnim aktivnostima. Povremeno isprobajte nove primjere i objasnite kako ste došli do odgovora."
        recommendations.append({**row, "advice": advice})
    return {
        "source": "Lokalne preporuke",
        "is_ai": False,
        "recommendations": recommendations,
        "variant": int(variant),
    }


def deterministic_feedback(category_results):
    """Tekstualna lokalna verzija za Excel izvještaj."""
    result = generate_local_recommendations(category_results, variant=0)
    if not result["recommendations"]:
        return "Nema dovoljno podataka za preporuku."
    lines = ["Preporuke za daljnje vježbanje:"]
    for item in result["recommendations"]:
        score = item["score"]
        maximum = item["max_score"]
        lines.append(f"• {item['category']} ({score:g}/{maximum:g}; {item['percentage']:.1f}%): {item['advice']}")
    lines.append("Preporuke su edukativne i ne predstavljaju dijagnozu ni stručnu procjenu.")
    return "\n".join(lines)


def generate_feedback(category_results):
    """Kompatibilnost sa starijim dijelovima aplikacije; nema mrežnih poziva."""
    return deterministic_feedback(category_results)
