import html
from datetime import date

import altair as alt
import pandas as pd
import streamlit as st
from database import (
    init_db, create_student, list_students, save_assessment,
    get_assessments, get_assessment_detail, get_student_progress,
    create_custom_test, update_custom_test, list_custom_tests, get_custom_test, delete_custom_test
)
from exercises import get_tasks, LEVELS, CATEGORY_ORDER
from scoring import score_answers
from recommendations import generate_local_recommendations
from pdf_report import student_report_to_pdf

st.set_page_config(
    page_title="LinguaLab | Jezična svjesnost",
    page_icon="◉",
    layout="wide",
    initial_sidebar_state="expanded",
)
init_db()

# Paleta (bez crvene). Isti tonovi koriste se u sučelju, grafovima i PDF izvještaju.
NAVY, BLUE, TEAL = "#173B57", "#245A70", "#167C69"
INK, MUTED, LINE, TRACK = "#1D2B3A", "#55677A", "#D5DDE6", "#E3EAF1"
TEAL_SOFT, AMBER = "#E5F4F0", "#B7791F"
PASS_MARK = 70  # prag za prikaz statusa i lokalne preporuke
STATUS_OK = f"Čvrsto ({PASS_MARK} % i više)"
STATUS_PRACTICE = f"Za vježbanje (ispod {PASS_MARK} %)"

st.session_state.setdefault("attempt_token", 0)
st.session_state.setdefault("result", None)
st.session_state.setdefault("selected_categories", [CATEGORY_ORDER[0]])

# ───────────────────────────── Stilovi ─────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root{--ink:#1D2B3A;--muted:#55677A;--navy:#173B57;--blue:#245A70;--teal:#167C69;--teal-soft:#E5F4F0;
--amber:#B7791F;--amber-soft:#FDF3E1;--canvas:#F4F7FA;--line:#D5DDE6;--track:#E3EAF1;--white:#FFFFFF;accent-color:#167C69}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;color:var(--ink)}
.stApp{background:var(--canvas)}
[data-testid="stHeader"]{background:rgba(244,247,250,.96)}
[data-testid="stSidebar"]{background:#fff;border-right:1px solid var(--line)}
h1,h2,h3{font-family:'Manrope',sans-serif!important;color:var(--ink);letter-spacing:-.025em}
.block-container{padding-top:2rem;padding-bottom:3rem;max-width:1280px}

/* Kartice: jedan oblik za sve grupe sadržaja (ponavljanje + blizina) */
div[class*="st-key-card_"]{background:#fff!important;border:1px solid var(--line)!important;border-radius:16px!important;box-shadow:0 2px 8px rgba(29,43,58,.035);padding:1rem 1.15rem!important}
div[class*="st-key-card_home_workflow_"]{padding-bottom:1.65rem!important}
.ll-home-workflow-tag{display:inline-block;margin-top:12px}
div[class*="st-key-card_task_ok_"]{border-left:5px solid var(--teal)!important}
div[class*="st-key-card_task_miss_"]{border-left:5px solid var(--amber)!important}
div[class*="st-key-card_"] .ll-section{margin:2px 0 12px}
div[data-testid="stMetric"]{background:#fff;border:1px solid var(--line);border-radius:16px;padding:18px 20px;box-shadow:0 2px 8px rgba(29,43,58,.035)}
div[data-testid="stMetricLabel"]{color:var(--muted)}
div[data-testid="stMetricValue"]{color:var(--navy);font-family:'Manrope',sans-serif}

/* Gumbi: glavna radnja = tamnoplavi gumb; onemogućen gumb je jasno siv */
.stButton>button,.stDownloadButton>button,.stFormSubmitButton>button{min-height:44px;border-radius:10px;font-weight:700;border:1px solid var(--navy)!important;background:var(--navy)!important;color:#fff!important;box-shadow:none!important}
.stButton>button:hover,.stDownloadButton>button:hover,.stFormSubmitButton>button:hover{background:var(--blue)!important;border-color:var(--blue)!important;color:#fff!important}
.stButton>button:disabled{background:#DCE3EA!important;border-color:#DCE3EA!important;color:#5B6B7C!important;cursor:not-allowed}
.stButton>button:focus-visible,.stDownloadButton>button:focus-visible{outline:3px solid #A8DCD0!important;outline-offset:2px}

/* Odabir područja: odabrano = puni zeleni čip (✕ uklanja), neodabrano = isprekidani čip (＋ dodaje) */
div[class*="st-key-chip_on_"] button{background:var(--teal)!important;border:1px solid var(--teal)!important;color:#fff!important;justify-content:flex-start}
div[class*="st-key-chip_on_"] button:hover{background:#0F5E4F!important;border-color:#0F5E4F!important}
div[class*="st-key-chip_on_"] button:disabled{background:var(--teal)!important;border-color:var(--teal)!important;color:#fff!important;opacity:.8}
div[class*="st-key-chip_off_"] button{background:#fff!important;border:1.5px dashed var(--teal)!important;color:var(--teal)!important;justify-content:flex-start}
div[class*="st-key-chip_off_"] button:hover{background:var(--teal-soft)!important;border-style:solid!important;color:#0F5E4F!important}
div[class*="st-key-chip_off_"] button:disabled{background:#fff!important;border-color:#B9C4CF!important;color:#7A8896!important}

input[type=radio],input[type=checkbox]{accent-color:var(--teal)!important}
[data-testid="stProgressBar"]>div>div{background:var(--teal)!important}
div[data-baseweb="select"]>div,div[data-baseweb="input"]>div,div[data-baseweb="textarea"]>div{border-color:var(--line);border-radius:10px}
div[data-baseweb="select"]>div:focus-within,div[data-baseweb="input"]>div:focus-within,div[data-baseweb="textarea"]>div:focus-within{border-color:var(--teal)!important;box-shadow:0 0 0 1px var(--teal)!important}

/* Naslovni blok */
.ll-hero{background:linear-gradient(120deg,#173B57,#245A70);border-radius:20px;padding:30px 34px;color:#fff;margin-bottom:24px}
.ll-hero h1{color:#fff!important;margin:0 0 6px;font-size:2.05rem}
.ll-hero p{color:#E1EDF3;margin:0;font-size:1rem}
.ll-eyebrow{color:#A8DCD0;text-transform:uppercase;letter-spacing:.12em;font-size:.72rem;font-weight:700;margin-bottom:10px}

/* Zaglavlje odjeljka: isti razmaci i veličine na svim stranicama */
.ll-section{margin:26px 0 12px}
.ll-section h3{margin:0;font-size:1.3rem;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.ll-section p{margin:3px 0 0;color:var(--muted);font-size:.92rem}
.ll-label{font-size:.875rem;color:var(--ink);margin:2px 0 6px}
.ll-card{background:#fff;border:1px solid var(--line);border-radius:16px;padding:20px 22px;box-shadow:0 2px 8px rgba(29,43,58,.035)}
.ll-pill{display:inline-block;padding:4px 10px;border-radius:999px;background:var(--teal-soft);color:#0F5E4F;font-size:.75rem;font-weight:700;font-family:'DM Sans',sans-serif;letter-spacing:0}
.ll-muted{color:var(--muted);font-size:.9rem}

/* Povratna informacija uz odgovor: boja + ikona + tekst (nikad samo boja) */
.ll-fb{border-radius:12px;padding:12px 14px;margin:8px 0 6px;font-size:.95rem;line-height:1.5}
.ll-fb div+div{margin-top:2px}
.ll-fb-title{font-weight:700}
.ll-fb-ok{background:var(--teal-soft);border-left:4px solid var(--teal)}
.ll-fb-ok .ll-fb-title{color:#0F5E4F}
.ll-fb-miss{background:var(--amber-soft);border-left:4px solid var(--amber)}
.ll-fb-miss .ll-fb-title{color:#8A5A12}


/* O aplikaciji – dosljedna hijerarhija i razmaci */

.ll-about-number {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 32px;
    height: 32px;
    margin-bottom: 10px;
    border-radius: 8px;
    background: var(--teal-soft);
    color: var(--teal);
    font-weight: 700;
}

.ll-about-title {
    margin-bottom: 6px;
    color: var(--navy);
    font-size: 1.05rem;
    font-weight: 700;
    line-height: 1.35;
}

.ll-about-summary {
    margin: 0 0 8px;
    color: var(--ink);
    font-weight: 600;
    line-height: 1.5;
}

/* Koraci i popisi */

.ll-about-step {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    padding: 10px 0;
    border-bottom: 1px solid var(--line);
}

.ll-about-step:last-child,
.ll-about-principle:last-child,
.ll-about-crap:last-child {
    border-bottom: 0;
}

.ll-about-step > span {
    display: flex;
    flex: 0 0 28px;
    align-items: center;
    justify-content: center;
    height: 28px;
    border-radius: 50%;
    background: var(--teal-soft);
    color: var(--teal);
    font-weight: 700;
}

.ll-about-step b,
.ll-about-principle b,
.ll-about-crap b {
    color: var(--navy);
    font-weight: 700;
}

.ll-about-step small {
    display: block;
    margin-top: 3px;
    color: var(--muted);
    font-size: 0.85rem;
    line-height: 1.45;
}

/* Načela dizajna interakcije */

.ll-about-principle {
    padding: 9px 0;
    border-bottom: 1px solid var(--line);
}

.ll-about-principle p,
.ll-about-crap p {
    margin: 3px 0 0;
    color: var(--muted);
    font-size: 0.9rem;
    line-height: 1.5;
}

/* CRAP načela */

.ll-about-crap {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    padding: 10px 0;
    border-bottom: 1px solid var(--line);
}

.ll-about-crap > span {
    display: flex;
    flex: 0 0 32px;
    align-items: center;
    justify-content: center;
    height: 32px;
    border-radius: 8px;
    background: var(--navy);
    color: #fff;
    font-weight: 700;
}

/* Prilagodba manjim ekranima */

@media (max-width: 640px) {
    .ll-about-step,
    .ll-about-crap {
        gap: 9px;
    }

    .ll-about-title {
        font-size: 1rem;
    }

    .ll-about-principle p,
    .ll-about-crap p {
        font-size: 0.86rem;
    }
}


/* Preporuke: jasna hijerarhija, ponavljanje kartica, poravnanje i blizina */
.ll-rec-card{background:#fff;border:1px solid var(--line);border-radius:14px;padding:18px 20px;margin:0 0 12px;box-shadow:0 2px 7px rgba(29,43,58,.035)}
.ll-rec-top{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:10px}
.ll-rec-name{font-family:'Manrope',sans-serif;font-weight:800;font-size:1.04rem;color:var(--navy)}
.ll-rec-status{font-size:.76rem;font-weight:700;border-radius:999px;padding:5px 10px;background:var(--amber-soft);color:#80520E}
.ll-rec-status.ok{background:var(--teal-soft);color:#0F5E4F}
.ll-rec-score{display:flex;align-items:baseline;gap:9px;margin:4px 0 8px}
.ll-rec-pct{font-family:'Manrope',sans-serif;font-size:1.65rem;font-weight:800;color:var(--navy)}
.ll-rec-points{font-size:.85rem;color:var(--muted)}
.ll-rec-track{height:9px;background:var(--track);border-radius:999px;overflow:hidden;margin-bottom:14px}
.ll-rec-fill{height:100%;border-radius:999px;background:var(--teal)}
.ll-rec-fill.practice{background:var(--amber)}
.ll-rec-label{font-size:.76rem;text-transform:uppercase;letter-spacing:.07em;color:var(--muted);font-weight:700;margin-bottom:5px}
.ll-rec-advice{font-size:.94rem;line-height:1.55;color:var(--ink)}
.ll-rec-source{font-size:.82rem;color:var(--muted);margin:2px 0 12px}

[data-testid="stAlert"]{border-radius:12px}
footer{visibility:hidden}
</style>
""", unsafe_allow_html=True)

# ───────────────────────────── Pomoćne funkcije ─────────────────────────────
def hr_datetime(values):
    parsed = pd.to_datetime(values, errors="coerce")
    return parsed.dt.strftime("%d.%m.%Y. u %H:%M").fillna("")

def fmt_pct(value):
    """Hrvatski zapis postotka: 62,5 % ili 75 %."""
    text = f"{value:.1f}".replace(".", ",")
    if text.endswith(",0"):
        text = text[:-2]
    return f"{text}\u00a0%"

def zadataka(n):
    if n % 10 == 1 and n % 100 != 11:
        return "zadatak"
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return "zadatka"
    return "zadataka"

def hero(eyebrow, title, subtitle):
    st.markdown(
        f'<section class="ll-hero"><div class="ll-eyebrow">{eyebrow}</div>'
        f'<h1>{title}</h1><p>{subtitle}</p></section>',
        unsafe_allow_html=True
    )

def section(title, caption="", pill=""):
    pill_html = f'<span class="ll-pill">{pill}</span>' if pill else ""
    caption_html = f"<p>{caption}</p>" if caption else ""
    st.markdown(f'<div class="ll-section"><h3>{title}{pill_html}</h3>{caption_html}</div>', unsafe_allow_html=True)

def card(key):
    """Obrubljena kartica s ključem, da je možemo dosljedno stilizirati (ponavljanje)."""
    return st.container(border=True, key=f"card_{key}")

def report_download(student, key):
    """PDF izvještaj za jedan profil: sažetak, napredak, područja, odgovori i preporuke."""
    sessions = sorted(get_assessments(student["id"]), key=lambda r: (r["completed_at"], r["id"]))
    name = f"{student['first_name']} {student['last_name']}"
    if not sessions:
        st.button(f"Preuzmi PDF izvještaj: {name}", key=key, disabled=True, width="stretch",
                  help="Izvještaj postaje dostupan nakon prvog ispitivanja.")
        return
    details = [get_assessment_detail(r["id"]) for r in sessions]
    data = student_report_to_pdf(student, sessions, details)
    safe = "".join(c if c.isalnum() else "_" for c in f"{student['last_name']}_{student['first_name']}")
    st.download_button(
        f"Preuzmi PDF izvještaj: {name}", data=data, key=key, width="stretch", type="primary",
        file_name=f"LinguaLab_{safe}.pdf",
        mime="application/pdf",
    )


def current_assessment_download(student_id, session_id):
    """Preuzima PDF izvještaj samo za upravo završeno ispitivanje."""
    students = list_students()
    student = next(
        (s for s in students if s["id"] == student_id),
        None
    )

    detail = get_assessment_detail(session_id)

    if not student or not detail:
        st.error("Nije moguće pronaći podatke ispitivanja.")
        return

    data = student_report_to_pdf(
        student,
        [detail["session"]],
        [detail],
        single_session=True
    )

    safe = "".join(
        c if c.isalnum() else "_"
        for c in f"{student['last_name']}_{student['first_name']}"
    )

    st.download_button(
        "Preuzmi PDF izvještaj ovog ispitivanja",
        data=data,
        file_name=f"LinguaLab_{safe}_ispitivanje_{session_id}.pdf",
        mime="application/pdf",
        key=f"current_report_{session_id}",
        width="stretch",
        type="primary"
    )


def show_chart(chart):
    chart = chart.configure(background="#FFFFFF").configure_view(stroke=None).configure_axis(
        labelColor=INK, titleColor=MUTED, labelFontSize=12, titleFontSize=12,
        domain=False, tickColor=LINE, gridColor=LINE,
    ).configure_legend(
        labelColor=INK, labelFontSize=12, symbolType="square", symbolSize=140,
        orient="bottom", direction="horizontal", title=None, padding=8,
    )
    st.altair_chart(chart.properties(padding={"left": 24, "right": 14, "top": 10, "bottom": 6}), width="stretch", theme=None)

# ───────────────────────────── Grafovi ─────────────────────────────
def percent_bars(rows, caption=True):
    """Vodoravni stupci 0–100 %: pozadinska traka = maksimum, tekst s bodovima desno,
    isprekidana crta = prag od 70 %. rows: [{name, percentage, text}]"""
    if not rows:
        return
    df = pd.DataFrame(rows)
    df["status"] = df["percentage"].apply(lambda v: STATUS_OK if v >= PASS_MARK else STATUS_PRACTICE)
    df["track"] = 100
    x_scale = alt.Scale(domain=[0, 130], nice=False)  # desni prostor rezerviran za oznaku
    y = alt.Y("name:N", sort=list(df["name"]), title=None,
              axis=alt.Axis(labelLimit=260, labelFontSize=13, labelFontWeight=600, ticks=False, labelPadding=10))
    base = alt.Chart(df).encode(y=y)
    track = base.mark_bar(color=TRACK, cornerRadius=8, size=26).encode(
        x=alt.X("track:Q", scale=x_scale, title=None,
                axis=alt.Axis(values=[0, 25, 50, 75, 100], labelExpr="datum.value + ' %'", grid=False)))
    bars = base.mark_bar(cornerRadius=8, size=26).encode(
        x=alt.X("percentage:Q", scale=x_scale),
        color=alt.Color("status:N", legend=alt.Legend(),
                        scale=alt.Scale(domain=[STATUS_OK, STATUS_PRACTICE], range=[TEAL, AMBER])),
        tooltip=[alt.Tooltip("name:N", title="Naziv"), alt.Tooltip("text:N", title="Rezultat")])
    labels = base.mark_text(align="left", dx=10, fontSize=13, fontWeight=700, color=INK).encode(
        x=alt.X("track:Q", scale=x_scale), text="text:N")
    rule = alt.Chart(pd.DataFrame({"x": [PASS_MARK]})).mark_rule(
        strokeDash=[5, 4], color=NAVY, strokeWidth=1.5).encode(x=alt.X("x:Q", scale=x_scale))
    row_h = 44 if len(df) <= 8 else 30
    show_chart(alt.layer(track, bars, rule, labels).properties(height=alt.Step(row_h)))
    if caption:
        st.caption(f"Isprekidana crta označava {PASS_MARK} %. Stupac ispod crte upućuje na područje koje vrijedi dodatno vježbati.")

def category_chart(category_rows):
    rows = [{
        "name": r["category"],
        "percentage": round(r["score"] / max(r["max_score"], 1) * 100, 1),
        "text": f"{r['score']}/{r['max_score']} · {fmt_pct(r['score'] / max(r['max_score'], 1) * 100)}",
    } for r in category_rows]
    percent_bars(rows)

def trend_text(progress):
    if len(progress) < 2:
        return "Napredak će se prikazati kao linija nakon drugog ispitivanja."
    diff = progress[-1]["percentage"] - progress[-2]["percentage"]
    if abs(diff) < 0.05:
        change = "bez promjene u odnosu na prethodni pokušaj"
    else:
        sign = "+" if diff > 0 else "−"
        change = f"{sign}{abs(diff):.1f}".replace(".", ",") + " postotnih bodova u odnosu na prethodni pokušaj"
    return f"Posljednji pokušaj: {fmt_pct(progress[-1]['percentage'])} ({change})."

def progress_chart(progress):
    """Linija napretka kroz pokušaje, s označenim područjem iznad 70 %."""
    df = pd.DataFrame(progress).sort_values(["completed_at", "id"]).reset_index(drop=True)
    df["attempt"] = range(1, len(df) + 1)
    df["date"] = hr_datetime(df["completed_at"])
    df["text"] = df["percentage"].map(fmt_pct)
    df["points"] = df["total_score"].astype(str) + "/" + df["max_score"].astype(str)
    x = alt.X("attempt:O", title="Redni broj pokušaja", scale=alt.Scale(padding=0.5),
              axis=alt.Axis(labelAngle=0, ticks=False, labelPadding=8))
    y = alt.Y("percentage:Q", title=None, scale=alt.Scale(domain=[0, 115], nice=False),
              axis=alt.Axis(values=[0, 25, 50, 75, 100], labelExpr="datum.value + ' %'"))
    tooltip = [alt.Tooltip("attempt:O", title="Pokušaj"), alt.Tooltip("date:N", title="Datum"),
               alt.Tooltip("points:N", title="Bodovi"), alt.Tooltip("text:N", title="Uspješnost")]
    zone = alt.Chart(pd.DataFrame({"lo": [PASS_MARK], "hi": [100]})).mark_rect(
        color=TEAL_SOFT, opacity=0.9).encode(y=alt.Y("lo:Q", scale=alt.Scale(domain=[0, 115])), y2="hi:Q")
    base = alt.Chart(df).encode(x=x, y=y, tooltip=tooltip)
    line = base.mark_line(color=TEAL, strokeWidth=3)
    points = base.mark_point(color=TEAL, filled=True, size=110, opacity=1)
    if len(df) <= 6:
        label_df = df
    else:  # kod mnogo pokušaja označavamo samo prvi, najbolji i posljednji
        label_df = df.loc[sorted({0, len(df) - 1, int(df["percentage"].idxmax())})]
    labels = alt.Chart(label_df).mark_text(dy=-16, fontSize=13, fontWeight=700, color=INK).encode(
        x=x, y=y, text="text:N")
    show_chart(alt.layer(zone, line, points, labels).properties(height=300))
    st.caption(f"Zeleno polje označava {PASS_MARK} % i više. {trend_text(progress)}")

# ───────────────────────────── Odgovori i povratna informacija ─────────────────────────────
def answer_feedback(item):
    """Povratna informacija koja se prikazuje izravno ispod zadatka."""
    ok = bool(item["is_correct"])
    esc = lambda text: html.escape(str(text))
    title = "✓ Točno" if ok else "Netočno"
    detail = "" if ok else (
        f'<div>Vaš odgovor: <b>{esc(item["selected_answer"] or "Bez odgovora")}</b> · '
        f'Točan odgovor: <b>{esc(item["correct_answer"])}</b></div>'
    )
    st.markdown(
        f'<div class="ll-fb {"ll-fb-ok" if ok else "ll-fb-miss"}">'
        f'<div class="ll-fb-title">{title}</div>{detail}<div>{esc(item["explanation"])}</div></div>',
        unsafe_allow_html=True
    )

def render_recommendation_cards(ai_result, key_prefix):
    """Prikazuje strukturirane preporuke po područjima; jasno označava izvor."""
    if not ai_result or not ai_result.get("recommendations"):
        st.info("Nema dostupnih preporuka za prikaz.")
        return
    st.markdown(
        '<div class="ll-rec-source">✓ Lokalno generirane preporuke · bez API-ja, računa i dodatnih troškova</div>',
        unsafe_allow_html=True,
    )
    for index, item in enumerate(ai_result["recommendations"]):
        category = html.escape(str(item.get("category", "Područje")))
        advice = html.escape(str(item.get("advice", "Nema dostupnog savjeta.")))
        percentage = max(0.0, min(100.0, float(item.get("percentage", 0))))
        score = item.get("score", 0)
        maximum = item.get("max_score", 0)
        is_ok = percentage >= PASS_MARK
        status = STATUS_OK if is_ok else STATUS_PRACTICE
        status_class = "ok" if is_ok else ""
        fill_class = "" if is_ok else "practice"
        st.markdown(
            f'<section class="ll-rec-card" id="{html.escape(str(key_prefix))}-{index}">'
            f'<div class="ll-rec-top"><div class="ll-rec-name">{category}</div>'
            f'<span class="ll-rec-status {status_class}">{html.escape(status)}</span></div>'
            f'<div class="ll-rec-score"><span class="ll-rec-pct">{fmt_pct(percentage)}</span>'
            f'<span class="ll-rec-points">{score:g} od {maximum:g} bodova</span></div>'
            f'<div class="ll-rec-track"><div class="ll-rec-fill {fill_class}" style="width:{percentage:.1f}%"></div></div>'
            f'<div class="ll-rec-label">Prijedlog aktivnosti</div>'
            f'<div class="ll-rec-advice">{advice}</div></section>',
            unsafe_allow_html=True,
        )
    st.caption("Preporuke su edukativne i ne predstavljaju dijagnozu ni stručnu procjenu.")


def submit_assessment(student_id, tasks_by_category, token):
    """Poziva se prije ponovnog iscrtavanja: boduje, sprema i pamti rezultat bez ručnog osvježavanja."""
    answers = {
        task["id"]: st.session_state.get(f"answer_{token}_{task['id']}")
        for tasks in tasks_by_category.values() for task in tasks
    }
    if any(value is None for value in answers.values()):
        return
    result = score_answers(answers, tasks_by_category)
    session_id = save_assessment(student_id, result)
    st.session_state["result"] = {
        "data": result,
        "session_id": session_id,
        "student_id": student_id,
        "feedback": None
    }
    
def load_custom_test_for_edit(test_id):
    loaded = get_custom_test(test_id)
    if not loaded:
        return
    st.session_state["builder_editing_id"] = test_id
    st.session_state["builder_title"] = loaded["title"]
    st.session_state["builder_description"] = loaded["description"]
    st.session_state["builder_tasks"] = [
        {k: item[k] for k in ("category", "level", "type", "prompt", "payload", "explanation", "points")}
        for item in loaded["tasks"]
    ]


def submit_custom_assessment(student_id, tasks_by_category, token, test_id, test_title):
    """Boduje i sprema korisnički izrađen test."""
    answers = {
        str(task["id"]): st.session_state.get(f"custom_answer_{token}_{task['id']}")
        for tasks in tasks_by_category.values() for task in tasks
    }
    manual_scores = {
        str(task["id"]): st.session_state.get(f"custom_score_{token}_{task['id']}")
        for tasks in tasks_by_category.values() for task in tasks
        if task.get("type") == "open"
    }
    if any(value is None for value in answers.values()):
        return
    result = score_answers(answers, tasks_by_category, manual_scores=manual_scores)
    session_id = save_assessment(
        student_id, result, custom_test_id=test_id, assessment_label=f"Vlastiti test: {test_title}"
    )
    st.session_state["result"] = {
        "data": result,
        "session_id": session_id,
        "student_id": student_id,
        "feedback": None
    }


def reset_assessment():
    st.session_state["attempt_token"] += 1
    st.session_state["result"] = None

def toggle_category(category):
    selected = set(st.session_state["selected_categories"])
    if category in selected:
        selected.discard(category)
    else:
        selected.add(category)
    st.session_state["selected_categories"] = [c for c in CATEGORY_ORDER if c in selected]


def show_assessment_summary(state):
    result = state["data"]

    section(
        "Rezultat ispitivanja",
        "Točnost i objašnjenja prikazani su uz svaki zadatak iznad."
    )

    a, b, c = st.columns(3)
    a.metric("Ostvareni bodovi", f"{result['total_score']} / {result['max_score']}")
    b.metric("Uspješnost", fmt_pct(result["percentage"]))
    c.metric("Broj zadataka", result["max_score"])

    with card("c1"):
        section("Rezultat po područjima")
        category_chart([
            {
                "category": name,
                "score": value["score"],
                "max_score": value["max_score"]
            }
            for name, value in result["by_category"].items()
        ])

    if state["feedback"] is None:
        state["feedback_variant"] = 0
        state["feedback"] = generate_local_recommendations(
            result["by_category"], variant=0
        )

    with card("c2"):
        section(
            "Preporuke za vježbanje",
            "Lokalni prijedlozi aktivnosti prema rezultatu svakog područja."
        )

        render_recommendation_cards(
            state["feedback"],
            f"new-{state['session_id']}"
        )

        if st.button(
            "Prikaži drugi prijedlog",
            key=f"regenerate_new_{state['session_id']}",
            width="stretch"
        ):
            state["feedback_variant"] = int(
                state.get("feedback_variant", 0)
            ) + 1

            state["feedback"] = generate_local_recommendations(
                result["by_category"],
                variant=state["feedback_variant"]
            )
            st.rerun()

    st.write("")

    current_assessment_download(
        state["student_id"],
        state["session_id"]
    )

    st.write("")

    st.button(
        "Započni novo ispitivanje",
        type="primary",
        width="stretch",
        on_click=reset_assessment
    )


# ───────────────────────────── Izbornik ─────────────────────────────
with st.sidebar:
    st.markdown("## ◉ LinguaLab")
    st.caption("PLATFORMA ZA VJEŽBANJE JEZIČNE SVJESNOSTI")
    st.divider()
    page = st.radio(
        "IZBORNIK",
        ["Početna", "Ispitanici", "Novo ispitivanje", "Izrada testova", "Rezultati", "O aplikaciji"],
        label_visibility="visible"
    )
    st.divider()
    st.caption("EDUKATIVNI PROTOTIP · v1.0")

# Napuštanje ispitivanja nakon predaje: rezultat je već spremljen, sljedeći put kreće prazan obrazac.
if page != "Novo ispitivanje" and st.session_state["result"] is not None:
    reset_assessment()

# ───────────────────────────── POČETNA ─────────────────────────────
if page == "Početna":
    hero(
        "LinguaLab · radni prostor za logopede",
        "Podrška logopedskom radu s fonološkom svjesnošću",
        "Organizirajte ispitanike, pripremite vlastite zadatke, provedite ispitivanja i pratite rezultate na jednom mjestu."
    )

    # Kratko objašnjenje svrhe: početna odgovara na pitanje čemu aplikacija služi.
    with card("home_purpose"):
        section("Što možete raditi u LinguaLabu?")
        st.markdown(
            "LinguaLab je **digitalni pomoćni alat za logopede**. "
            "Namijenjen je organizaciji edukativnih ispitivanja i vježbi iz odabranih "
            "područja fonološke svjesnosti te bilježenju i praćenju rezultata. "
            "Logoped odabire ispitanika i sadržaj rada, a aplikacija pomaže u "
            "strukturiranju zadataka i prikazu rezultata."
        )

    results, students = get_assessments(), list_students()
    avg = sum(r["percentage"] for r in results) / len(results) if results else 0
    section("Pregled rada", "Sažetak dosad evidentiranih aktivnosti u ovoj aplikaciji.")
    c1, c2, c3 = st.columns(3, gap="medium")
    c1.metric("Evidentirani ispitanici", len(students))
    c2.metric("Provedena ispitivanja", len(results))
    c3.metric("Prosječna uspješnost", fmt_pct(avg) if results else "—")

    section("Radni tijek", "Sučelje prati uobičajeni slijed pripreme i praćenja logopedskog rada.")
    workflow = st.columns(3, gap="medium")
    workflow_items = [
        ("01", "Ispitanici", "Izradite i odaberite profil te pregledajte ranija ispitivanja.", "Profili i povijest"),
        ("02", "Ispitivanje i testovi", "Odaberite ugrađene zadatke ili sastavite vlastiti test prilagođen cilju rada.", "Provedba i izrada"),
        ("03", "Rezultati", "Pregledajte bodove, rezultate po područjima, preporuke i PDF izvještaje.", "Analiza i praćenje"),
    ]
    for col, (number, title, description, tag) in zip(workflow, workflow_items):
        with col:
            with card(f"home_workflow_{number}"):
                st.markdown(
                    f'<div class="ll-about-number">{number}</div>'
                    f'<div class="ll-about-title">{html.escape(title)}</div>'
                    f'<p class="ll-muted">{html.escape(description)}</p>'
                    f'<span class="ll-pill ll-home-workflow-tag">{html.escape(tag)}</span>',
                    unsafe_allow_html=True
                )

    section("Područja fonološke svjesnosti", "LinguaLab obuhvaća tri područja koja se mogu odabrati zasebno ili kombinirati.")
    area_cols = st.columns(3, gap="medium")
    area_cards = [
        (area_cols[0], "Rimovanje", "Uočavanje zvučne podudarnosti završetaka riječi.", "Prepoznavanje i uspoređivanje rima."),
        (area_cols[1], "Slogovna svjesnost", "Osvještavanje slogovne strukture riječi.", "Brojanje, prepoznavanje i rastavljanje slogova."),
        (area_cols[2], "Fonemska svjesnost", "Osvještavanje pojedinačnih glasova u riječima.", "Prepoznavanje, razlikovanje i povezivanje glasova."),
    ]
    for col, title, summary, detail in area_cards:
        with col:
            with card(f"home_area_{title}"):
                st.markdown(
                    f'<div class="ll-about-title">{html.escape(title)}</div>'
                    f'<p class="ll-about-summary">{html.escape(summary)}</p>'
                    f'<p class="ll-muted">{html.escape(detail)}</p>',
                    unsafe_allow_html=True
                )

    # Tablica nedavnih aktivnosti koristi punu širinu stranice kako se
    # stupci ne bi morali vodoravno pomicati unutar uske lijeve kolone.
    with card("home_recent"):
        section("Nedavne aktivnosti", "Posljednja evidentirana ispitivanja.")
        if results:
            recent = pd.DataFrame(results[:6]).rename(columns={
                "completed_at": "Datum ispitivanja", "student_name": "Ispitanik",
                "total_score": "Ostvareni bodovi", "max_score": "Mogući bodovi",
                "percentage": "Uspješnost (%)"
            })
            recent["Datum ispitivanja"] = hr_datetime(recent["Datum ispitivanja"])
            st.dataframe(
                recent[["Datum ispitivanja", "Ispitanik", "Ostvareni bodovi", "Mogući bodovi", "Uspješnost (%)"]],
                width="stretch", hide_index=True,
                column_config={"Uspješnost (%)": st.column_config.ProgressColumn(
                    "Uspješnost", min_value=0, max_value=100, format="%.0f %%")}
            )
        else:
            st.info("Još nema evidentiranih ispitivanja. Započnite izradom profila ispitanika.")

    with card("home_professional_note"):
        section("Uloga logopeda")
        st.markdown(
            "Logoped određuje ciljeve, bira ili izrađuje zadatke, provodi ispitivanje "
            "i tumači rezultate u kontekstu individualnih obilježja ispitanika. "
            "LinguaLab služi kao organizacijska i edukativna podrška tom procesu."
        )
        st.caption("Rezultati aplikacije nisu samostalna dijagnostička osnova.")

# ───────────────────────────── NOVO ISPITIVANJE ─────────────────────────────
elif page == "Novo ispitivanje":
    hero("Ispitivanje", "Novo ispitivanje", "Najprije odaberite ispitanika, a zatim vrstu ispitivanja.")
    students = list_students()
    if not students:
        st.warning("Najprije izradite profil u odjeljku Ispitanici.")
        st.stop()

    state = st.session_state["result"]
    submitted = state is not None
    token = st.session_state["attempt_token"]
    student_options = {f"{s['last_name']}, {s['first_name']} · profil {s['id']}": s["id"] for s in students}

    with card("exam_setup"):
        section("Ispitanik i vrsta testa")
        c1, c2 = st.columns(2, gap="large")
        with c1:
            selected_label = st.selectbox("Ispitanik", list(student_options), key="exam_student", disabled=submitted)
        with c2:
            test_mode = st.radio(
                "Vrsta ispitivanja", ["Ugrađeni zadaci", "Vlastiti test"],
                horizontal=True, key="exam_test_mode", disabled=submitted
            )

    if test_mode == "Vlastiti test":
        available_tests = list_custom_tests()
        if not available_tests:
            st.info("Još nema spremljenih vlastitih testova. Izradite test u odjeljku „Izrada testova”.")
            st.stop()
        test_labels = {f"{t['title']} · {t['task_count']} zadataka · #{t['id']}": t["id"] for t in available_tests}
        selected_test_label = st.selectbox("Odaberite spremljeni test", list(test_labels), disabled=submitted)
        custom_test = get_custom_test(test_labels[selected_test_label])
        tasks_by_category = {}
        for item in custom_test["tasks"]:
            task = {
                "id": f"custom_{item['id']}",
                "level": item["level"],
                "type": item["type"],
                "prompt": item["prompt"],
                "payload": item["payload"],
                "explanation": item["explanation"],
                "points": item["points"],
            }
            if item["type"] == "choice":
                task["options"] = item["payload"]["options"]
                task["answer"] = item["payload"]["answer"]
            elif item["type"] == "text":
                task["accepted_answers"] = item["payload"]["accepted_answers"]
            tasks_by_category.setdefault(item["category"], []).append(task)
        test_id = custom_test["id"]
        test_title = custom_test["title"]
    else:
        with card("builtin_setup"):
            section("Postavke ugrađenog ispitivanja")
            level = st.radio(
                "Razina težine", ["Sve razine"] + LEVELS, horizontal=True, key="exam_level",
                disabled=submitted, help="Odaberite sve zadatke ili jednu razinu težine."
            )
            selected_categories = st.session_state["selected_categories"]
            st.markdown('<div class="ll-label">Područja ispitivanja</div>', unsafe_allow_html=True)
            chip_cols = st.columns(len(CATEGORY_ORDER), gap="small")
            for index, (col, category) in enumerate(zip(chip_cols, CATEGORY_ORDER)):
                count = len(get_tasks(level, [category])[category])
                is_on = category in selected_categories
                with col:
                    st.button(
                        f"{category} · {count} {zadataka(count)}",
                        key=f"chip_{'on' if is_on else 'off'}_{index}",
                        icon=":material/close:" if is_on else ":material/add:",
                        help="Ukloni područje" if is_on else "Dodaj područje",
                        disabled=submitted, on_click=toggle_category, args=(category,), width="stretch",
                    )
        if not selected_categories:
            st.info("Nijedno područje nije odabrano. Dodajte barem jedno područje.")
            st.stop()
        tasks_by_category = get_tasks(level, selected_categories)
        test_id, test_title = None, "Ugrađeni test"

    total_questions = sum(len(v) for v in tasks_by_category.values())
    if total_questions == 0:
        st.warning("Odabrani test nema zadataka.")
        st.stop()

    progress_slot = st.empty()
    reviews = {a["task_id"]: a for a in state["data"]["answers"]} if submitted else {}
    answers = {}
    for category, tasks in tasks_by_category.items():
        section(category, pill=f"{len(tasks)} {zadataka(len(tasks))}")
        for number, task in enumerate(tasks, start=1):
            review = reviews.get(str(task["id"]))
            state_key = "open" if review is None else ("ok" if review["is_correct"] else "miss")
            with card(f"task_{state_key}_{token}_{task['id']}"):
                st.markdown(f"**{number}. {task['prompt']}**")
                st.caption(f"Razina: {task.get('level', 'nije navedena').lower()} · {task.get('points', 1):g} bod")
                task_type = task.get("type", "choice")
                key = f"custom_answer_{token}_{task['id']}" if test_mode == "Vlastiti test" else f"answer_{token}_{task['id']}"
                if task_type == "choice":
                    value = st.radio(
                        "Odaberite jedan odgovor", task["options"], index=None, key=key,
                        label_visibility="collapsed", horizontal=True, disabled=submitted
                    )
                elif task_type == "text":
                    value = st.text_input("Upišite odgovor", key=key, disabled=submitted)
                    value = value if value.strip() else None
                elif task_type == "matching":
                    pairs = task["payload"].get("pairs", [])
                    right_options = [p["right"] for p in pairs]
                    value = {}
                    for pair_index, pair in enumerate(pairs):
                        value[pair["left"]] = st.selectbox(
                            pair["left"], ["— odaberite —"] + right_options,
                            key=f"{key}_{pair_index}", disabled=submitted
                        )
                    if any(v == "— odaberite —" for v in value.values()):
                        value = None
                elif task_type == "open":
                    value = st.text_area("Odgovor ispitanika", key=key, disabled=submitted)
                    value = value if value.strip() else None
                    if test_mode == "Vlastiti test":
                        st.slider(
                            "Bodovi koje dodjeljuje logoped", min_value=0.0,
                            max_value=float(task.get("points", 1)), step=0.5,
                            key=f"custom_score_{token}_{task['id']}", disabled=submitted
                        )
                else:
                    st.error(f"Nepoznata vrsta zadatka: {task_type}")
                    value = None
                answers[str(task["id"])] = value
                if review:
                    answer_feedback(review)

    answered = sum(value is not None for value in answers.values())
    if submitted:
        show_assessment_summary(state)
    else:
        progress_slot.progress(answered / total_questions, text=f"Odgovoreno {answered} od {total_questions} zadataka")
        st.write("")
        if test_mode == "Vlastiti test":
            submit_args = (student_options[selected_label], tasks_by_category, token, test_id, test_title)
            submit_callback = submit_custom_assessment
        else:
            submit_args = (student_options[selected_label], tasks_by_category, token)
            submit_callback = submit_assessment
        st.button(
            "Predaj ispitivanje", type="primary", disabled=answered != total_questions,
            width="stretch", on_click=submit_callback, args=submit_args
        )
        if answered != total_questions:
            st.caption("Gumb će se uključiti kada unesete odgovor na svaki zadatak.")

# ───────────────────────────── ISPITANICI ─────────────────────────────
elif page == "Ispitanici":
    hero("Profili", "Ispitanici", "Izradite i pregledajte profile za edukativna ispitivanja.")
    with card("c4"):
        section("Novi profil", "Polja označena zvjezdicom obavezna su.")
        with st.form("create_student", clear_on_submit=True, border=False):
            c_first, c_last = st.columns(2, gap="medium")
            first = c_first.text_input("Ime *", max_chars=60)
            last = c_last.text_input("Prezime *", max_chars=60)
            c_birth, c_btn = st.columns([1, 0.8], gap="medium", vertical_alignment="bottom")
            birth_date = c_birth.date_input(
                "Datum rođenja (nije obavezno)",
                value=None,
                min_value=date(1900, 1, 1),
                max_value=date.today(),
                format="DD.MM.YYYY",
                help="Datum rođenja nije obavezan. Unesite ga samo ako je potreban za evidenciju."
            )
            submitted_form = c_btn.form_submit_button("Spremi profil", type="primary", width="stretch")
            if submitted_form:
                if not first.strip() or not last.strip():
                    st.error("Unesite ime i prezime.")
                else:
                    create_student(first, last, date_of_birth=birth_date)
                    st.success("Profil je uspješno izrađen.")

    section("Popis ispitanika")
    students = list_students()
    if students:
        df = pd.DataFrame(students).rename(columns={
            "id": "Broj profila", "first_name": "Ime", "last_name": "Prezime",
            "date_of_birth": "Datum rođenja", "created_at": "Datum izrade",
            "assessment_count": "Broj ispitivanja", "last_assessment": "Posljednje ispitivanje"
        })
        for col in ["Datum izrade", "Posljednje ispitivanje"]:
            df[col] = hr_datetime(df[col])
        df["Datum rođenja"] = hr_datetime(df["Datum rođenja"])
        st.dataframe(df[["Broj profila", "Ime", "Prezime", "Datum rođenja", "Datum izrade", "Broj ispitivanja", "Posljednje ispitivanje"]],
                     width="stretch", hide_index=True)
        with card("c5"):
            chosen = st.selectbox("Pregled napretka ispitanika", students,
                format_func=lambda s: f"{s['first_name']} {s['last_name']} · profil {s['id']}")
            progress = get_student_progress(chosen["id"])
            if progress:
                section(f"Napredak: {chosen['first_name']} {chosen['last_name']}",
                        f"Ukupno pokušaja: {len(progress)}")
                progress_chart(progress)
            else:
                st.info("Za ovaj profil još nema završenih ispitivanja.")
            report_download(chosen, key="report_profile")
    else:
        st.info("Još nije izrađen nijedan profil.")

# ───────────────────────────── IZRADA TESTOVA ─────────────────────────────
elif page == "Izrada testova":
    hero("Alati za logopeda", "Izrada vlastitih testova",
         "Sastavite, spremite i ponovno koristite vlastite zadatke za različita ispitivanja.")

    saved_tests = list_custom_tests()
    with card("custom_test_builder"):
        section("Novi test", "Svaki test može sadržavati više područja i različite vrste zadataka.")
        title = st.text_input("Naziv testa *", key="builder_title", placeholder="npr. Procjena slogovne svjesnosti")
        description = st.text_area("Opis i upute", key="builder_description",
                                   placeholder="Opišite cilj testa ili upute za provedbu.")
        if "builder_tasks" not in st.session_state:
            st.session_state["builder_tasks"] = []

        st.markdown("#### Dodavanje zadatka")
        with st.form("add_custom_task", clear_on_submit=True):
            category = st.selectbox("Područje", CATEGORY_ORDER)
            level = st.selectbox("Razina", LEVELS)
            task_type = st.selectbox(
                "Vrsta zadatka",
                ["choice", "text", "matching", "open"],
                format_func=lambda x: {
                    "choice": "Višestruki izbor", "text": "Upisivanje odgovora",
                    "matching": "Povezivanje parova", "open": "Otvoreni zadatak"
                }[x]
            )
            prompt = st.text_area("Tekst zadatka / pitanje *")
            points = st.number_input("Maksimalan broj bodova", min_value=0.5, max_value=20.0, value=1.0, step=0.5)
            payload = {}
            if task_type == "choice":
                options_text = st.text_area("Ponuđeni odgovori (svaki u novi red)", height=100)
                correct = st.text_input("Točan odgovor")
                payload = {"options": [x.strip() for x in options_text.splitlines() if x.strip()], "answer": correct.strip()}
            elif task_type == "text":
                accepted_text = st.text_area("Prihvaćeni odgovori (svaki u novi red)")
                payload = {"accepted_answers": [x.strip() for x in accepted_text.splitlines() if x.strip()]}
            elif task_type == "matching":
                pairs_text = st.text_area(
                    "Parovi (svaki red u obliku: lijevi pojam | desni pojam)",
                    placeholder="mačka | životinja\ncrveno | boja"
                )
                pairs = []
                for line in pairs_text.splitlines():
                    if "|" in line:
                        left, right = line.split("|", 1)
                        if left.strip() and right.strip():
                            pairs.append({"left": left.strip(), "right": right.strip()})
                payload = {"pairs": pairs}
            else:
                reference = st.text_area("Očekivani odgovor / smjernice za logopeda")
                payload = {"rubric": reference.strip()}
            explanation = st.text_area("Objašnjenje / smjernice za vrednovanje")
            add_task = st.form_submit_button("Dodaj zadatak", type="primary", width="stretch")

        if add_task:
            valid = bool(prompt.strip())
            if task_type == "choice":
                valid = valid and len(payload["options"]) >= 2 and payload["answer"] in payload["options"]
            elif task_type == "text":
                valid = valid and bool(payload["accepted_answers"])
            elif task_type == "matching":
                valid = valid and len(payload["pairs"]) >= 2
            if not valid:
                st.error("Provjerite pitanje i potrebne odgovore. Višestruki izbor traži najmanje dvije opcije i označen točan odgovor.")
            else:
                st.session_state["builder_tasks"].append({
                    "category": category, "level": level, "type": task_type,
                    "prompt": prompt.strip(), "payload": payload,
                    "explanation": explanation.strip(), "points": points
                })
                st.success("Zadatak je dodan u nacrt testa.")
                st.rerun()

        tasks_draft = st.session_state["builder_tasks"]
        section("Zadaci u nacrtu", f"Trenutačno dodano: {len(tasks_draft)}")
        if tasks_draft:
            for i, task in enumerate(tasks_draft):
                c_task, c_remove = st.columns([0.88, 0.12], vertical_alignment="center")
                with c_task:
                    st.markdown(
                        f"**{i+1}. {task['prompt']}**  \n"
                        f"<span class='ll-muted'>{task['category']} · {task['level']} · "
                        f"{task['type']} · {task['points']:g} bod</span>",
                        unsafe_allow_html=True
                    )
                with c_remove:
                    if st.button("Ukloni", key=f"remove_draft_{i}"):
                        st.session_state["builder_tasks"].pop(i)
                        st.rerun()
            c_save, c_clear = st.columns(2)
            with c_save:
                if st.button("Spremi test", type="primary", width="stretch",
                             disabled=not title.strip() or not tasks_draft):
                    editing_id = st.session_state.get("builder_editing_id")
                    if editing_id:
                        update_custom_test(editing_id, title, description, tasks_draft)
                    else:
                        create_custom_test(title, description, tasks_draft)
                    st.session_state["builder_tasks"] = []
                    st.session_state["builder_title"] = ""
                    st.session_state["builder_description"] = ""
                    st.session_state["builder_editing_id"] = None
                    st.success("Test je spremljen i dostupan u odjeljku Novo ispitivanje.")
                    st.rerun()
            with c_clear:
                if st.button("Očisti nacrt", width="stretch"):
                    st.session_state["builder_tasks"] = []
                    st.rerun()
        else:
            st.caption("Dodajte prvi zadatak kako biste mogli spremiti test.")

    section("Spremljeni vlastiti testovi", "Testove možete ponovno koristiti ili trajno obrisati.")
    if saved_tests:
        for test in saved_tests:
            with card(f"saved_test_{test['id']}"):
                col_info, col_delete = st.columns([0.82, 0.18], vertical_alignment="center")
                with col_info:
                    st.markdown(f"**{test['title']}**")
                    st.caption(f"{test['task_count']} zadataka · {test['description'] or 'Bez opisa'}")
                with col_delete:
                    st.button(
                        "Uredi", key=f"edit_custom_test_{test['id']}",
                        on_click=load_custom_test_for_edit, args=(test["id"],)
                    )
                    if st.button("Obriši", key=f"delete_custom_test_{test['id']}"):
                        delete_custom_test(test["id"])
                        if st.session_state.get("builder_editing_id") == test["id"]:
                            st.session_state["builder_editing_id"] = None
                        st.rerun()
    else:
        st.info("Još nema spremljenih vlastitih testova.")

# ───────────────────────────── REZULTATI ─────────────────────────────
elif page == "Rezultati":
    hero("Analitika", "Rezultati ispitivanja", "Filtrirajte rezultate, pregledajte odgovore i preuzmite PDF izvještaj.")
    results = get_assessments()
    if not results:
        st.info("Još nema rezultata. Provedite prvo ispitivanje.")
    else:
        all_students = sorted({r["student_name"] for r in results})
        selected = st.selectbox("Filtriraj prema ispitaniku", ["Svi ispitanici"] + all_students)
        filtered = results if selected == "Svi ispitanici" else [r for r in results if r["student_name"] == selected]
        frame = pd.DataFrame(filtered)
        c1, c2, c3 = st.columns(3)
        c1.metric("Broj ispitivanja", len(frame))
        c2.metric("Prosječna uspješnost", fmt_pct(frame["percentage"].mean()))
        c3.metric("Najbolji rezultat", fmt_pct(frame["percentage"].max()))

        with card("c6"):
            if selected == "Svi ispitanici":
                section("Prosječna uspješnost po ispitaniku", "Broj uz ime označava koliko je ispitivanja uključeno u prosjek.")
                grouped = frame.groupby("student_name")["percentage"].agg(["mean", "count"]).reset_index().sort_values("student_name")
                percent_bars([{
                    "name": f"{row.student_name} ({int(row['count'])})",
                    "percentage": round(row["mean"], 1),
                    "text": fmt_pct(row["mean"]),
                } for _, row in grouped.iterrows()])
            else:
                section(f"Napredak: {selected}", f"Ukupno pokušaja: {len(frame)}")
                progress_chart(filtered)

        display = frame.rename(columns={
            "id": "Broj ispitivanja", "student_id": "Broj profila", "student_name": "Ispitanik",
            "total_score": "Ostvareni bodovi", "max_score": "Mogući bodovi",
            "percentage": "Uspješnost (%)", "completed_at": "Datum ispitivanja"
        })
        display["Datum ispitivanja"] = hr_datetime(display["Datum ispitivanja"])
        section("Popis ispitivanja")
        st.dataframe(display[["Broj ispitivanja", "Ispitanik", "Ostvareni bodovi", "Mogući bodovi", "Uspješnost (%)", "Datum ispitivanja"]],
                     width="stretch", hide_index=True,
                     column_config={"Uspješnost (%)": st.column_config.ProgressColumn(
                         "Uspješnost", min_value=0, max_value=100, format="%.0f %%")})

        section("Detaljna analiza ispitivanja")
        selected_session = st.selectbox(
            "Odaberite ispitivanje",
            filtered,
            format_func=lambda r: f"#{r['id']} · {r['student_name']} · {fmt_pct(r['percentage'])} · {pd.to_datetime(r['completed_at']).strftime('%d.%m.%Y.')}"
        )
        detail = get_assessment_detail(selected_session["id"])
        if detail:
            with card("c7"):
                section("Rezultat po područjima")
                category_chart(detail["categories"])
            with st.expander("Pojedinačni odgovori i objašnjenja", expanded=False):
                if detail["answers"]:
                    for item in detail["answers"]:
                        with card(f"review_{item['task_id']}"):
                            st.markdown(f"**{item['prompt']}**")
                            st.caption(f"{item['category']} · {item['level']}")
                            answer_feedback(item)
                else:
                    st.info("Ovo je starije ispitivanje iz verzije koja nije spremala pojedinačne odgovore.")
            with card("c8"):
                section("Edukativne preporuke", "Lokalni prijedlozi aktivnosti prema spremljenim rezultatima ovog ispitivanja.")
                category_data = {
                    row["category"]: {
                        "score": row["score"], "max_score": row["max_score"],
                        "percentage": round(row["score"] / max(row["max_score"], 1) * 100, 1)
                    } for row in detail["categories"]
                }
                history_key = f"history_local_{selected_session['id']}"
                if history_key not in st.session_state:
                    st.session_state[f"{history_key}_variant"] = 0
                    st.session_state[history_key] = generate_local_recommendations(category_data, variant=0)
                render_recommendation_cards(st.session_state[history_key], history_key)
                if st.button("Prikaži drugi prijedlog", key=f"alternate_history_{selected_session['id']}", width="stretch"):
                    variant_key = f"{history_key}_variant"
                    st.session_state[variant_key] = int(st.session_state.get(variant_key, 0)) + 1
                    st.session_state[history_key] = generate_local_recommendations(
                        category_data, variant=st.session_state[variant_key]
                    )
                    st.rerun()

        section("PDF izvještaj ispitanika",
                "Preuzmite pregled profila, napretka, rezultata po područjima, preporuka i pojedinačnih odgovora.")
        with card("report"):
            all_profiles = list_students()
            default_index = next((i for i, s_ in enumerate(all_profiles)
                                  if f"{s_['first_name']} {s_['last_name']}" == selected), 0)
            chosen_profile = st.selectbox(
                "Ispitanik za izvještaj", all_profiles, index=default_index,
                format_func=lambda s_: f"{s_['first_name']} {s_['last_name']} · profil {s_['id']}")
            report_download(chosen_profile, key="report_results")

# ───────────────────────────── O APLIKACIJI ─────────────────────────────
else:
    hero(
        "Stručni kontekst i mogućnosti",
        "O aplikaciji LinguaLab",
        "Saznajte koje jezične vještine obuhvaća, kako su zadaci organizirani i kako odgovorno koristiti prikazane rezultate."
    )

    with card("about_definition"):
        section("Logopedsko polazište", "Fonološka svjesnost kao područje rada.")
        st.markdown("""
        **Fonološka svjesnost** odnosi se na sposobnost uočavanja i svjesnog
        baratanja zvučnom strukturom govornog jezika. Uključuje prepoznavanje
        i obradu većih zvučnih jedinica, poput rime i slogova, kao i manjih
        jedinica, poput pojedinačnih fonema.

        Te vještine povezane su s razvojem predvještina čitanja i pisanja.
        U logopedskom radu zadaci se odabiru prema cilju procjene ili vježbanja,
        dobi, jezičnom iskustvu i individualnim obilježjima djeteta.
        """)
        st.info(
            "LinguaLab je edukativni i organizacijski pomoćni alat. "
            "Nije standardizirani test niti zamjena za cjelovitu logopedsku procjenu."
        )

    section("Sadržajna područja", "Tri područja ugrađenih zadataka; logoped može odabrati jedno ili ih kombinirati.")
    area_cols = st.columns(3, gap="medium")
    area_cards = [
        (area_cols[0], "01", "Rimovanje",
         "Prepoznavanje zvučne podudarnosti završetaka riječi.",
         "Zadaci usmjeravaju pažnju na završne glasovne nizove i uspoređivanje riječi koje se rimuju."),
        (area_cols[1], "02", "Slogovna svjesnost",
         "Osvještavanje slogovne strukture riječi.",
         "Zadaci uključuju brojanje slogova, prepoznavanje položaja sloga i rastavljanje riječi."),
        (area_cols[2], "03", "Fonemska svjesnost",
         "Osvještavanje pojedinačnih glasova u riječima.",
         "Zadaci uključuju prepoznavanje početnih i završnih glasova te povezivanje glasova u riječ."),
    ]
    for col, number, name, summary, detail in area_cards:
        with col:
            with card(f"about_area_{number}"):
                st.markdown(
                    f'<div class="ll-about-number">{number}</div>'
                    f'<div class="ll-about-title">{html.escape(name)}</div>'
                    f'<p class="ll-about-summary">{html.escape(summary)}</p>'
                    f'<p class="ll-muted">{html.escape(detail)}</p>',
                    unsafe_allow_html=True
                )

    section("Prilagodba načina rada", "Logoped odabire sadržaj i razinu prema cilju rada.")
    left, right = st.columns(2, gap="large")
    with left:
        with card("about_levels"):
            section("Ugrađene razine")
            st.markdown("""
            - **Početna** – jednostavniji zadaci za upoznavanje s određenom vještinom.
            - **Srednja** – zadaci koji traže sigurnije prepoznavanje i primjenu vještine.
            - **Napredna** – složeniji zadaci koji zahtijevaju precizniju analizu zvučne strukture.

            Moguće je odabrati jednu razinu ili **Sve razine**. Razina u aplikaciji
            predstavlja organizaciju složenosti zadataka, a ne normativnu dobnu
            ili dijagnostičku kategoriju.
            """)
    with right:
        with card("about_custom"):
            section("Vlastiti testovi")
            st.markdown("""
            Logoped može sastaviti i spremiti vlastiti test, odabrati područje i
            razinu te dodavati različite vrste zadataka:

            - **Višestruki izbor** – odabir ponuđenog odgovora.
            - **Upisivanje odgovora** – samostalni unos odgovora.
            - **Povezivanje parova** – povezivanje pripadajućih elemenata.
            - **Otvoreni zadatak** – odgovor koji vrednuje logoped.

            Spremljeni testovi mogu se ponovno koristiti i prilagođavati.
            """)

    with card("about_assessment"):
        section("Rezultati i dokumentiranje")
        st.markdown("""
        Nakon predaje ispitivanja aplikacija prikazuje ostvarene i maksimalne
        bodove, postotak uspješnosti te rezultate po područjima. Za zadatke s
        automatskim vrednovanjem prikazuju se povratna informacija i objašnjenje.
        Otvoreni zadaci omogućuju ručno dodjeljivanje bodova od strane logopeda.

        Rezultati se pohranjuju uz profil ispitanika kako bi se mogli pregledavati
        kroz više pokušaja. Aplikacija nudi grafički prikaz napretka, lokalno
        generirane edukativne prijedloge aktivnosti i PDF izvještaj.
        """)
        st.caption("Preporuke se generiraju lokalno unutar aplikacije, bez vanjskog AI API-ja i dodatnih troškova API usluge.")

    section("Odgovorna interpretacija", "Uloga aplikacije i stručnjaka jasno su razdvojene.")
    scope_left, scope_right = st.columns(2, gap="large")
    with scope_left:
        with card("about_role"):
            section("Što LinguaLab podržava")
            st.markdown("""
            - organizaciju profila i evidenciju ispitivanja;
            - odabir ugrađenih zadataka i izradu vlastitih testova;
            - bilježenje odgovora i prikaz ostvarenih bodova;
            - praćenje rezultata kroz više pokušaja;
            - izradu sažetog PDF izvještaja.
            """)
    with scope_right:
        with card("about_limits"):
            section("Što LinguaLab ne zamjenjuje")
            st.markdown("""
            - standardizirane i normirane dijagnostičke instrumente;
            - cjelovitu logopedsku procjenu i stručnu prosudbu;
            - procjenu svih jezičnih, govornih i komunikacijskih sposobnosti;
            - individualizirani terapijski plan i kliničko odlučivanje.
            """)
    st.warning(
        "Ugrađeni zadaci demonstracijskog su karaktera i nisu standardizirani ni "
        "klinički validirani. Rezultati i preporuke služe kao pomoćna informacija, "
        "a njihovo tumačenje i odluke o daljnjem radu ostaju odgovornost logopeda."
    )

    with card("about_tech"):
        section("Tehnološka osnova")
        st.markdown(
            "**Python** · **Streamlit** · **SQLite** · **Pandas** · **Altair** · "
            "**FastAPI** · **Pydantic** · **pytest** · **ReportLab**"
        )
        st.caption("Podaci o ispitanicima i ispitivanjima pohranjuju se u lokalnoj SQLite bazi projekta.")

    st.caption("LinguaLab · Edukativni prototip za podršku logopedskom radu s odabranim sastavnicama fonološke svjesnosti.")
