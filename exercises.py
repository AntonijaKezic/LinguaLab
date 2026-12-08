"""Primjeri edukativnih zadataka za hrvatski jezik.

Sadržaj je demonstracijski, nije standardiziran ni klinički validiran.
Svaki zadatak sadrži stabilan ID, područje, razinu, odgovore i objašnjenje.
"""

EXERCISES = {
    "Rimovanje": [
        {
            "id": "r01", "level": "Početna", "type": "choice",
            "prompt": "Koji se par riječi rimuje?",
            "options": ["soba – roba", "soba – knjiga", "soba – stol"],
            "answer": "soba – roba",
            "explanation": "Riječi „soba” i „roba” završavaju jednakim glasovnim nizom „-oba”."
        },
        {
            "id": "r02", "level": "Početna", "type": "choice",
            "prompt": "Koja se riječ rimuje s riječi „mama”?",
            "options": ["tama", "kuća", "more"],
            "answer": "tama",
            "explanation": "Riječi „mama” i „tama” imaju jednak završetak „-ama”."
        },
        {
            "id": "r03", "level": "Početna", "type": "choice",
            "prompt": "Koji se par riječi rimuje?",
            "options": ["ruka – muka", "ruka – prozor", "ruka – cvijet"],
            "answer": "ruka – muka",
            "explanation": "Obje riječi završavaju glasovnim nizom „-uka”."
        },
        {
            "id": "r04", "level": "Srednja", "type": "choice",
            "prompt": "Koja se riječ rimuje s riječi „grana”?",
            "options": ["brana", "trava", "zvono"],
            "answer": "brana",
            "explanation": "Riječi „grana” i „brana” imaju jednak završetak „-rana”."
        },
        {
            "id": "r05", "level": "Srednja", "type": "choice",
            "prompt": "Koji se par riječi rimuje?",
            "options": ["more – gore", "more – kuća", "more – ptica"],
            "answer": "more – gore",
            "explanation": "Riječi „more” i „gore” imaju jednak završni glasovni niz."
        },
        {
            "id": "r06", "level": "Srednja", "type": "choice",
            "prompt": "Koja se riječ ne rimuje s ostalima?",
            "options": ["kosa", "rosa", "prozor"],
            "answer": "prozor",
            "explanation": "„Kosa” i „rosa” rimuju se, dok „prozor” ima drukčiji završetak."
        },
        {
            "id": "r07", "level": "Napredna", "type": "choice",
            "prompt": "Koja se riječ rimuje s riječi „balon”?",
            "options": ["salon", "balet", "barka"],
            "answer": "salon",
            "explanation": "Riječi „balon” i „salon” završavaju jednakim nizom „-alon”."
        },
        {
            "id": "r08", "level": "Napredna", "type": "choice",
            "prompt": "U kojem paru završeci zvuče jednako?",
            "options": ["svijeća – sreća", "svijeća – stolica", "svijeća – sunce"],
            "answer": "svijeća – sreća",
            "explanation": "Riječi „svijeća” i „sreća” dijele rimu u završnom dijelu riječi."
        },
    ],
    "Slogovna svjesnost": [
        {
            "id": "s01", "level": "Početna", "type": "choice",
            "prompt": "Koliko slogova ima riječ „ma-ma”?",
            "options": ["1", "2", "3"],
            "answer": "2",
            "explanation": "Riječ „mama” rastavlja se na dva sloga: ma-ma."
        },
        {
            "id": "s02", "level": "Početna", "type": "choice",
            "prompt": "Koliko slogova ima riječ „ku-ća”?",
            "options": ["1", "2", "3"],
            "answer": "2",
            "explanation": "Riječ „kuća” ima dva sloga: ku-ća."
        },
        {
            "id": "s03", "level": "Početna", "type": "choice",
            "prompt": "Koja je riječ pravilno rastavljena na slogove?",
            "options": ["vo-da", "v-oda", "vod-a"],
            "answer": "vo-da",
            "explanation": "Riječ „voda” sastoji se od slogova vo-da."
        },
        {
            "id": "s04", "level": "Srednja", "type": "choice",
            "prompt": "Koliko slogova ima riječ „te-le-vi-zor”?",
            "options": ["2", "3", "4"],
            "answer": "4",
            "explanation": "Riječ se rastavlja na četiri sloga: te-le-vi-zor."
        },
        {
            "id": "s05", "level": "Srednja", "type": "choice",
            "prompt": "Koji je prvi slog riječi „jabuka” (ja-bu-ka)?",
            "options": ["ja", "bu", "ka"],
            "answer": "ja",
            "explanation": "Prvi slog u riječi „jabuka” jest „ja”."
        },
        {
            "id": "s06", "level": "Srednja", "type": "choice",
            "prompt": "Koji je posljednji slog riječi „olovka” (o-lov-ka)?",
            "options": ["o", "lov", "ka"],
            "answer": "ka",
            "explanation": "Posljednji slog u riječi „olovka” jest „ka”."
        },
        {
            "id": "s07", "level": "Napredna", "type": "choice",
            "prompt": "Koliko slogova ima riječ „računalo” (ra-ču-na-lo)?",
            "options": ["3", "4", "5"],
            "answer": "4",
            "explanation": "Riječ „računalo” ima četiri sloga: ra-ču-na-lo."
        },
        {
            "id": "s08", "level": "Napredna", "type": "choice",
            "prompt": "Koji niz slogova tvori riječ „leptir”?",
            "options": ["lep-tir", "le-pti-r", "l-ep-tir"],
            "answer": "lep-tir",
            "explanation": "Riječ „leptir” rastavlja se na dva sloga: lep-tir."
        },
    ],
    "Fonemska svjesnost": [
        {
            "id": "f01", "level": "Početna", "type": "choice",
            "prompt": "Kojim glasom počinje riječ „more”?",
            "options": ["/m/", "/s/", "/r/"],
            "answer": "/m/",
            "explanation": "Prvi glas u riječi „more” jest /m/."
        },
        {
            "id": "f02", "level": "Početna", "type": "choice",
            "prompt": "Koja riječ počinje glasom /s/?",
            "options": ["sunce", "riba", "more"],
            "answer": "sunce",
            "explanation": "Riječ „sunce” počinje glasom /s/."
        },
        {
            "id": "f03", "level": "Početna", "type": "choice",
            "prompt": "Koja riječ nastaje povezivanjem glasova v-u-k?",
            "options": ["vuk", "luk", "vlak"],
            "answer": "vuk",
            "explanation": "Glasovi /v/, /u/ i /k/ zajedno tvore riječ „vuk”."
        },
        {
            "id": "f04", "level": "Srednja", "type": "choice",
            "prompt": "Kojim glasom završava riječ „nos”?",
            "options": ["/s/", "/n/", "/o/"],
            "answer": "/s/",
            "explanation": "Posljednji glas u riječi „nos” jest /s/."
        },
        {
            "id": "f05", "level": "Srednja", "type": "choice",
            "prompt": "Koja riječ počinje istim glasom kao „ruka”?",
            "options": ["riba", "more", "soba"],
            "answer": "riba",
            "explanation": "Riječi „ruka” i „riba” počinju glasom /r/."
        },
        {
            "id": "f06", "level": "Srednja", "type": "choice",
            "prompt": "Koji glas čuješ na početku riječi „šuma”?",
            "options": ["/š/", "/s/", "/ž/"],
            "answer": "/š/",
            "explanation": "Riječ „šuma” počinje glasom /š/."
        },
        {
            "id": "f07", "level": "Napredna", "type": "choice",
            "prompt": "Koja riječ nastaje povezivanjem glasova k-o-s-a?",
            "options": ["kosa", "koza", "kasa"],
            "answer": "kosa",
            "explanation": "Glasovi /k/, /o/, /s/ i /a/ tvore riječ „kosa”."
        },
        {
            "id": "f08", "level": "Napredna", "type": "choice",
            "prompt": "Koja riječ ima glas /m/ na kraju?",
            "options": ["dim", "more", "ruka"],
            "answer": "dim",
            "explanation": "Riječ „dim” završava glasom /m/."
        },
    ],
}

LEVELS = ["Početna", "Srednja", "Napredna"]
CATEGORY_ORDER = ["Rimovanje", "Slogovna svjesnost", "Fonemska svjesnost"]

def get_tasks(level="Sve razine", categories=None):
    """Vrati kopiju zadataka filtriranih prema razini i područjima."""
    selected_categories = categories or CATEGORY_ORDER
    result = {}
    for category in CATEGORY_ORDER:
        if category not in selected_categories:
            continue
        tasks = EXERCISES.get(category, [])
        if level != "Sve razine":
            tasks = [task for task in tasks if task["level"] == level]
        result[category] = [dict(task) for task in tasks]
    return result
