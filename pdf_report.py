"""Izrada PDF izvještaja LinguaLab bez vanjskih servisa."""
from io import BytesIO
from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether
)
from xml.sax.saxutils import escape

NAVY = colors.HexColor('#173B57')
BLUE = colors.HexColor('#245A70')
TEAL = colors.HexColor('#167C69')
PALE = colors.HexColor('#E5F4F0')
AMBER = colors.HexColor('#B7791F')
INK = colors.HexColor('#1D2B3A')
MUTED = colors.HexColor('#55677A')
LINE = colors.HexColor('#D5DDE6')


def _register_font():
    if 'LinguaLab' in pdfmetrics.getRegisteredFontNames():
        return
    candidates = [
        '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
        '/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf',
        'C:/Windows/Fonts/arial.ttf',
    ]
    bold_candidates = [
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
        '/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf',
        'C:/Windows/Fonts/arialbd.ttf',
    ]
    regular = next((p for p in candidates if Path(p).exists()), None)
    bold = next((p for p in bold_candidates if Path(p).exists()), None)
    if regular:
        pdfmetrics.registerFont(TTFont('LinguaLab', regular))
        pdfmetrics.registerFont(TTFont('LinguaLab-Bold', bold or regular))
    else:
        pdfmetrics.registerFont(TTFont('LinguaLab', candidates[0]))
        pdfmetrics.registerFont(TTFont('LinguaLab-Bold', bold_candidates[0]))


def _date(value):
    if not value:
        return '—'
    try:
        return datetime.fromisoformat(str(value)).strftime('%d.%m.%Y.')
    except (ValueError, TypeError):
        return str(value)


def _pct(value):
    return f'{float(value):.1f}'.replace('.', ',') + ' %'


def student_report_to_pdf(student, sessions, details):
    """Kreira PDF sažetak, napredak, rezultatima po područjima, odgovorima i preporukama."""
    _register_font()
    output = BytesIO()
    doc = SimpleDocTemplate(
        output, pagesize=A4, rightMargin=17*mm, leftMargin=17*mm,
        topMargin=17*mm, bottomMargin=17*mm,
        title='LinguaLab – izvještaj ispitanika',
        author='LinguaLab',
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='LLTitle', fontName='LinguaLab-Bold', fontSize=20, leading=25, textColor=NAVY, spaceAfter=5))
    styles.add(ParagraphStyle(name='LLSub', fontName='LinguaLab', fontSize=9, leading=13, textColor=MUTED, spaceAfter=12))
    styles.add(ParagraphStyle(name='LLHead', fontName='LinguaLab-Bold', fontSize=12, leading=16, textColor=NAVY, spaceBefore=12, spaceAfter=6))
    styles.add(ParagraphStyle(name='LLBody', fontName='LinguaLab', fontSize=8.5, leading=12, textColor=INK))
    styles.add(ParagraphStyle(name='LLSmall', fontName='LinguaLab', fontSize=7.5, leading=10, textColor=MUTED))
    styles.add(ParagraphStyle(name='LLBold', fontName='LinguaLab-Bold', fontSize=8.5, leading=12, textColor=INK))

    story = []
    name = f"{student.get('first_name', '')} {student.get('last_name', '')}".strip()
    latest = details[-1] if details else {'categories': [], 'answers': []}
    latest_session = sessions[-1] if sessions else {}

    story.append(Paragraph('LinguaLab', styles['LLTitle']))
    story.append(Paragraph('Izvještaj ispitanika · edukativni pregled rezultata', styles['LLSub']))
    profile_data = [
        [Paragraph('<b>Ispitanik</b>', styles['LLBody']), Paragraph(escape(name), styles['LLBody']),
         Paragraph('<b>Datum rođenja</b>', styles['LLBody']), Paragraph(escape(_date(student.get('date_of_birth'))), styles['LLBody'])],
        [Paragraph('<b>Broj ispitivanja</b>', styles['LLBody']), Paragraph(str(len(sessions)), styles['LLBody']),
         Paragraph('<b>Posljednje ispitivanje</b>', styles['LLBody']), Paragraph(escape(_date(latest_session.get('completed_at'))), styles['LLBody'])],
    ]
    profile = Table(profile_data, colWidths=[30*mm, 58*mm, 35*mm, 48*mm])
    profile.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#F4F7FA')),
        ('BOX',(0,0),(-1,-1),0.6,LINE),('INNERGRID',(0,0),(-1,-1),0.35,LINE),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),7),
        ('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),
    ]))
    story += [profile, Paragraph('Ukupni rezultati po ispitivanjima', styles['LLHead'])]

    progress_rows = [["Pokušaj", "Datum", "Bodovi", "Uspješnost"]]
    for i, session in enumerate(sessions, 1):
        progress_rows.append([str(i), _date(session.get('completed_at')),
                              f"{session.get('total_score', 0)}/{session.get('max_score', 0)}",
                              _pct(session.get('percentage', 0))])
    progress_table = Table(progress_rows, colWidths=[25*mm, 55*mm, 42*mm, 49*mm], repeatRows=1)
    progress_table.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),BLUE),('TEXTCOLOR',(0,0),(-1,0),colors.white),
        ('FONTNAME',(0,0),(-1,0),'LinguaLab-Bold'),('FONTNAME',(0,1),(-1,-1),'LinguaLab'),
        ('FONTSIZE',(0,0),(-1,-1),8),('GRID',(0,0),(-1,-1),0.4,LINE),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F4F7FA')]),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
    ]))
    story.append(progress_table)

    story.append(Paragraph('Rezultat po područjima – posljednje ispitivanje', styles['LLHead']))
    category_rows = [["Područje", "Ostvareno", "Uspješnost", "Status"]]
    for cat in latest.get('categories', []):
        score, maximum = cat.get('score', 0), cat.get('max_score', 0)
        percentage = (score / maximum * 100) if maximum else 0
        category_rows.append([str(cat.get('category', '')), f'{score}/{maximum}', _pct(percentage),
                              'Čvrsto' if percentage >= 70 else 'Za vježbanje'])
    cat_table = Table(category_rows, colWidths=[65*mm, 35*mm, 37*mm, 34*mm], repeatRows=1)
    cat_table.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),BLUE),('TEXTCOLOR',(0,0),(-1,0),colors.white),
        ('FONTNAME',(0,0),(-1,0),'LinguaLab-Bold'),('FONTNAME',(0,1),(-1,-1),'LinguaLab'),
        ('FONTSIZE',(0,0),(-1,-1),8),('GRID',(0,0),(-1,-1),0.4,LINE),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F4F7FA')]),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
    ]))
    story.append(cat_table)

    story.append(Paragraph('Preporuke za daljnje vježbanje', styles['LLHead']))
    from ai_feedback import generate_local_recommendations
    cat_data = {c['category']: {'score': c['score'], 'max_score': c['max_score'],
                'percentage': (c['score'] / c['max_score'] * 100) if c['max_score'] else 0}
                for c in latest.get('categories', [])}
    recs = generate_local_recommendations(cat_data)
    for rec in recs.get('recommendations', []):
        title = f"{escape(rec['category'])} · {_pct(rec['percentage'])} · {'Čvrsto' if rec['percentage'] >= 70 else 'Za vježbanje'}"
        box = Table([[Paragraph(f'<b>{title}</b><br/>{escape(rec["advice"])}', styles['LLBody'])]], colWidths=[171*mm])
        box.setStyle(TableStyle([
            ('BACKGROUND',(0,0),(-1,-1),PALE),('BOX',(0,0),(-1,-1),0.5,LINE),
            ('LEFTPADDING',(0,0),(-1,-1),9),('RIGHTPADDING',(0,0),(-1,-1),9),
            ('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8),
        ]))
        story += [box, Spacer(1, 5)]

    if latest.get('answers'):
        story.append(PageBreak())
        story.append(Paragraph('Pojedinačni odgovori – posljednje ispitivanje', styles['LLHead']))
        for idx, answer in enumerate(latest['answers'], 1):
            prompt = escape(str(answer.get('prompt', '')))
            selected = escape(str(answer.get('selected_answer') or 'Bez odgovora'))
            correct = escape(str(answer.get('correct_answer', '')))
            explanation = escape(str(answer.get('explanation', '')))
            outcome = 'Točno' if answer.get('is_correct') else 'Netočno'
            text = (f'<b>{idx}. {prompt}</b><br/>'
                    f'Područje: {escape(str(answer.get("category", "")))} · Razina: {escape(str(answer.get("level", "")))}<br/>'
                    f'Odgovor: {selected} · Točan odgovor: {correct} · {outcome}<br/>'
                    f'Objašnjenje: {explanation}')
            story += [Paragraph(text, styles['LLBody']), Spacer(1, 7)]

    story.append(Spacer(1, 10))
    story.append(Paragraph('Izvještaj je edukativne prirode i ne predstavlja dijagnozu ni stručnu procjenu.', styles['LLSmall']))

    def footer(canvas, document):
        canvas.saveState()
        canvas.setStrokeColor(LINE)
        canvas.line(17*mm, 12*mm, A4[0]-17*mm, 12*mm)
        canvas.setFont('LinguaLab', 7)
        canvas.setFillColor(MUTED)
        canvas.drawString(17*mm, 7*mm, 'LinguaLab · edukativni izvještaj')
        canvas.drawRightString(A4[0]-17*mm, 7*mm, f'Stranica {document.page}')
        canvas.restoreState()

    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    output.seek(0)
    return output.getvalue()
