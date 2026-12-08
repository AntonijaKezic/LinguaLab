
"""Izrada PDF izvještaja LinguaLab bez vanjskih servisa."""
from io import BytesIO
from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
)
from xml.sax.saxutils import escape

NAVY = colors.HexColor("#173B57")
BLUE = colors.HexColor("#245A70")
TEAL = colors.HexColor("#167C69")
PALE = colors.HexColor("#E5F4F0")
INK = colors.HexColor("#1D2B3A")
MUTED = colors.HexColor("#55677A")
LINE = colors.HexColor("#D5DDE6")



def _register_font():
    import os
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    regular_candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "fonts/DejaVuSans.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ]

    bold_candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "fonts/DejaVuSans-Bold.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
    ]

    regular_path = next(
        (path for path in regular_candidates if os.path.isfile(path)),
        None,
    )

    bold_path = next(
        (path for path in bold_candidates if os.path.isfile(path)),
        None,
    )

    if regular_path is None:
        raise FileNotFoundError(
            "Nije pronađen font DejaVuSans. "
            "Provjerite instalaciju fonts-dejavu-core."
        )

    if bold_path is None:
        bold_path = regular_path

    if "LinguaLab" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(
            TTFont("LinguaLab", regular_path)
        )

    if "LinguaLab-Bold" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(
            TTFont("LinguaLab-Bold", bold_path)
        )

    pdfmetrics.registerFontFamily(
        "LinguaLab",
        normal="LinguaLab",
        bold="LinguaLab-Bold",
        italic="LinguaLab",
        boldItalic="LinguaLab-Bold",
    )


def _date(value):
    if not value:
        return "—"
    try:
        return datetime.fromisoformat(str(value)).strftime("%d.%m.%Y.")
    except (ValueError, TypeError):
        return str(value)


def _pct(value):
    return f"{float(value):.1f}".replace(".", ",") + " %"


def student_report_to_pdf(student, sessions, details, single_session=False):
    """
    Izrađuje PDF izvještaj.

    single_session=False: cjelokupna povijest ispitanika.
    single_session=True: samo trenutačno ispitivanje.
    """
    _register_font()

    output = BytesIO()

    doc = SimpleDocTemplate(
        output,
        pagesize=A4,
        rightMargin=17 * mm,
        leftMargin=17 * mm,
        topMargin=17 * mm,
        bottomMargin=17 * mm,
        title="LinguaLab – izvještaj ispitanika",
        author="LinguaLab",
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="LLTitle",
        fontName="LinguaLab-Bold",
        fontSize=20,
        leading=25,
        textColor=NAVY,
        spaceAfter=5,
    ))

    styles.add(ParagraphStyle(
        name="LLSub",
        fontName="LinguaLab",
        fontSize=9,
        leading=13,
        textColor=MUTED,
        spaceAfter=12,
    ))

    styles.add(ParagraphStyle(
        name="LLHead",
        fontName="LinguaLab-Bold",
        fontSize=12,
        leading=16,
        textColor=NAVY,
        spaceBefore=12,
        spaceAfter=6,
    ))

    styles.add(ParagraphStyle(
        name="LLBody",
        fontName="LinguaLab",
        fontSize=8.5,
        leading=12,
        textColor=INK,
    ))

    styles.add(ParagraphStyle(
        name="LLSmall",
        fontName="LinguaLab",
        fontSize=7.5,
        leading=10,
        textColor=MUTED,
    ))

    story = []

    name = (
        f"{student.get('first_name', '')} "
        f"{student.get('last_name', '')}"
    ).strip()

    latest = details[-1] if details else {
        "categories": [],
        "answers": [],
    }

    latest_session = sessions[-1] if sessions else {}

    # Naslov
    story.append(Paragraph("LinguaLab", styles["LLTitle"]))

    subtitle = (
        "Izvještaj pojedinačnog ispitivanja"
        if single_session
        else "Izvještaj ispitanika · pregled rezultata"
    )

    story.append(Paragraph(subtitle, styles["LLSub"]))

    # Profil ispitanika
    profile_data = [
        [
            Paragraph("<b>Ispitanik</b>", styles["LLBody"]),
            Paragraph(escape(name), styles["LLBody"]),
            Paragraph("<b>Datum rođenja</b>", styles["LLBody"]),
            Paragraph(
                escape(_date(student.get("date_of_birth"))),
                styles["LLBody"],
            ),
        ],
        [
            Paragraph("<b>Datum ispitivanja</b>", styles["LLBody"]),
            Paragraph(
                escape(_date(latest_session.get("completed_at"))),
                styles["LLBody"],
            ),
            Paragraph(
                "<b>Broj ispitivanja</b>",
                styles["LLBody"],
            ),
            Paragraph(
                "1" if single_session else str(len(sessions)),
                styles["LLBody"],
            ),
        ],
    ]

    profile = Table(
        profile_data,
        colWidths=[30 * mm, 58 * mm, 35 * mm, 48 * mm],
    )

    profile.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F4F7FA")),
        ("BOX", (0, 0), (-1, -1), 0.6, LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.35, LINE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))

    story.append(profile)

    # Povijest ispitivanja ili sažetak trenutačnog
    if single_session:
        story.append(
            Paragraph(
                "Rezultat završenog ispitivanja",
                styles["LLHead"],
            )
        )

        summary_data = [
            [
                Paragraph("<b>Ostvareni bodovi</b>", styles["LLBody"]),
                Paragraph(
                    f"{latest_session.get('total_score', 0)} / "
                    f"{latest_session.get('max_score', 0)}",
                    styles["LLBody"],
                ),
                Paragraph("<b>Uspješnost</b>", styles["LLBody"]),
                Paragraph(
                    _pct(latest_session.get("percentage", 0)),
                    styles["LLBody"],
                ),
            ]
        ]

        summary_table = Table(
            summary_data,
            colWidths=[38 * mm, 45 * mm, 32 * mm, 56 * mm],
        )

        summary_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), PALE),
            ("BOX", (0, 0), (-1, -1), 0.6, LINE),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 9),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
        ]))

        story.append(summary_table)

    else:
        story.append(
            Paragraph(
                "Ukupni rezultati po ispitivanjima",
                styles["LLHead"],
            )
        )

        progress_rows = [
            ["Pokušaj", "Datum", "Bodovi", "Uspješnost"]
        ]

        for i, session in enumerate(sessions, 1):
            progress_rows.append([
                str(i),
                _date(session.get("completed_at")),
                (
                    f"{session.get('total_score', 0)}/"
                    f"{session.get('max_score', 0)}"
                ),
                _pct(session.get("percentage", 0)),
            ])

        progress_table = Table(
            progress_rows,
            colWidths=[25 * mm, 55 * mm, 42 * mm, 49 * mm],
            repeatRows=1,
        )

        progress_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), BLUE),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "LinguaLab-Bold"),
            ("FONTNAME", (0, 1), (-1, -1), "LinguaLab"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.4, LINE),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor("#F4F7FA"),
            ]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))

        story.append(progress_table)

    # Rezultati po područjima
    story.append(
        Paragraph(
            "Rezultat po područjima",
            styles["LLHead"],
        )
    )

    category_rows = [
        ["Područje", "Ostvareno", "Uspješnost", "Status"]
    ]

    for cat in latest.get("categories", []):
        score = cat.get("score", 0)
        maximum = cat.get("max_score", 0)

        percentage = (
            score / maximum * 100
            if maximum
            else 0
        )

        category_rows.append([
            str(cat.get("category", "")),
            f"{score:g}/{maximum:g}",
            _pct(percentage),
            "Čvrsto" if percentage >= 70 else "Za vježbanje",
        ])

    cat_table = Table(
        category_rows,
        colWidths=[65 * mm, 35 * mm, 37 * mm, 34 * mm],
        repeatRows=1,
    )

    cat_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "LinguaLab-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "LinguaLab"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, LINE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#F4F7FA"),
        ]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    story.append(cat_table)

    # Preporuke
    story.append(
        Paragraph(
            "Preporuke za daljnje vježbanje",
            styles["LLHead"],
        )
    )

    from recommendations import generate_local_recommendations

    cat_data = {
        c["category"]: {
            "score": c["score"],
            "max_score": c["max_score"],
            "percentage": (
                c["score"] / c["max_score"] * 100
                if c["max_score"]
                else 0
            ),
        }
        for c in latest.get("categories", [])
    }

    recs = generate_local_recommendations(cat_data)

    for rec in recs.get("recommendations", []):
        title = (
            f"{escape(rec['category'])} · "
            f"{_pct(rec['percentage'])} · "
            f"{'Čvrsto' if rec['percentage'] >= 70 else 'Za vježbanje'}"
        )

        box = Table(
            [[Paragraph(
                f"<b>{title}</b><br/>{escape(rec['advice'])}",
                styles["LLBody"],
            )]],
            colWidths=[171 * mm],
        )

        box.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), PALE),
            ("BOX", (0, 0), (-1, -1), 0.5, LINE),
            ("LEFTPADDING", (0, 0), (-1, -1), 9),
            ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]))

        story += [box, Spacer(1, 5)]

    # Pojedinačni odgovori
    if single_session and latest.get('answers'):
        story.append(PageBreak())

        story.append(
            Paragraph(
                "Pojedinačni odgovori",
                styles["LLHead"],
            )
        )

        for idx, answer in enumerate(latest["answers"], 1):
            prompt = escape(str(answer.get("prompt", "")))

            selected = escape(
                str(answer.get("selected_answer") or "Bez odgovora")
            )

            correct = escape(
                str(answer.get("correct_answer", ""))
            )

            explanation = escape(
                str(answer.get("explanation", ""))
            )

            outcome = (
                "Točno"
                if answer.get("is_correct")
                else "Netočno"
            )

            score = float(answer.get("score", 0))
            max_score = float(answer.get("max_score", 1))

            task_type = escape(
                str(answer.get("task_type", "choice"))
            )

            text = (
                f"<b>{idx}. {prompt}</b><br/>"
                f"Područje: "
                f"{escape(str(answer.get('category', '')))} · "
                f"Razina: "
                f"{escape(str(answer.get('level', '')))}<br/>"
                f"Vrsta zadatka: {task_type}<br/>"
                f"Osvojeni bodovi: {score:g} / "
                f"{max_score:g} · {outcome}<br/>"
                f"Odgovor: {selected} · "
                f"Točan odgovor: {correct}<br/>"
                f"Objašnjenje: {explanation}"
            )

            story += [
                Paragraph(text, styles["LLBody"]),
                Spacer(1, 7),
            ]

    story.append(Spacer(1, 10))

    story.append(
        Paragraph(
            "Izvještaj je edukativne prirode i ne predstavlja "
            "dijagnozu ni stručnu procjenu.",
            styles["LLSmall"],
        )
    )

    # Podnožje stranice
    def footer(canvas, document):
        canvas.saveState()

        canvas.setStrokeColor(LINE)
        canvas.line(
            17 * mm,
            12 * mm,
            A4[0] - 17 * mm,
            12 * mm,
        )

        canvas.setFont("LinguaLab", 7)
        canvas.setFillColor(MUTED)

        canvas.drawString(
            17 * mm,
            7 * mm,
            "LinguaLab · edukativni izvještaj",
        )

        canvas.drawRightString(
            A4[0] - 17 * mm,
            7 * mm,
            f"Stranica {document.page}",
        )

        canvas.restoreState()

    doc.build(
        story,
        onFirstPage=footer,
        onLaterPages=footer,
    )

    output.seek(0)
    return output.getvalue()
