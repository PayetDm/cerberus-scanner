import hashlib
import re
from datetime import datetime
from io import BytesIO

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# Couleurs de la marque Cerbervs
BRAND_BLUE = HexColor("#161cbb")
DARK = HexColor("#1a1a2e")
GREEN = HexColor("#27c93f")
ORANGE = HexColor("#faa61a")
RED = HexColor("#ff4b4b")
MUTED = HexColor("#888888")
LIGHT_BG = HexColor("#f4f4f8")


# ==========================================
# EXTRACTION DES SECTIONS
# ==========================================
def _extract_sections(report_text: str) -> dict:
    """Extrait les 5 sections du rapport IA."""
    def match(tag):
        m = re.search(rf'\[{tag}\]\s*:?\s*([\s\S]*?)(?=\[[A-Z_]+\]|$)', report_text)
        return m.group(1).strip() if m else ""

    return {
        "score": match("SCORE"),
        "resume": match("RESUME"),
        "problemes": match("PROBLEMES"),
        "actions": match("ACTIONS_PRIORITAIRES"),
        "details": match("DETAILS_TECHNIQUES"),
    }


def _parse_score(score_text: str) -> int:
    m = re.search(r'\d+', score_text)
    return int(m.group()) if m else 50


def _score_color(score: int) -> HexColor:
    if score < 50:
        return RED
    if score < 80:
        return ORANGE
    return GREEN


# ==========================================
# MARKDOWN → HTML (pour ReportLab)
# ==========================================
def _md_to_html(text: str) -> str:
    """Convertit le markdown basique en HTML compatible ReportLab."""
    if not text:
        return ""

    # **bold** → <b>bold</b>
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    # `code` → <i>code</i>
    text = re.sub(r'`(.+?)`', r'<i>\1</i>', text)

    lines = text.split('\n')
    out = []
    for line in lines:
        line = line.strip()
        if not line:
            out.append("")
            continue
        # Headings ###
        if line.startswith('###'):
            out.append(f"<b><font color='#161cbb'>{line.lstrip('# ')}</font></b>")
        elif line.startswith(('##', '#')):
            out.append(f"<b>{line.lstrip('# ')}</b>")
        # List items
        elif line.startswith(('- ', '* ')):
            out.append(f"•&nbsp;&nbsp;{line[2:]}")
        # Numbered items (1. 2. 3.)
        elif re.match(r'^\d+\.\s', line):
            out.append(line)
        else:
            out.append(line)

    return '<br/>'.join(out)


# ==========================================
# GÉNÉRATION DU PDF
# ==========================================
def generate_pdf_report(target: str, user_email: str, report_text: str, scan_date: str) -> tuple[bytes, str]:
    """
    Génère un PDF de rapport de sécurité et retourne (bytes, signature_hash).
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
        title=f"Cerbervs - Rapport {target}",
        author="Cerbervs",
    )

    styles = getSampleStyleSheet()

    # Styles personnalisés
    brand_style = ParagraphStyle(
        "brand", parent=styles["Normal"],
        fontSize=24, textColor=BRAND_BLUE,
        fontName="Helvetica-Bold", spaceAfter=4, alignment=TA_LEFT,
    )
    subtitle_style = ParagraphStyle(
        "subtitle", parent=styles["Normal"],
        fontSize=10, textColor=MUTED,
        spaceAfter=20,
    )
    h2_style = ParagraphStyle(
        "h2", parent=styles["Heading2"],
        fontSize=15, textColor=DARK,
        fontName="Helvetica-Bold", spaceBefore=16, spaceAfter=8,
    )
    body_style = ParagraphStyle(
        "body", parent=styles["BodyText"],
        fontSize=10.5, textColor=DARK, leading=15, spaceAfter=6,
    )
    muted_style = ParagraphStyle(
        "muted", parent=styles["BodyText"],
        fontSize=8.5, textColor=MUTED, leading=11, spaceAfter=4,
    )
    small_style = ParagraphStyle(
        "small", parent=styles["BodyText"],
        fontSize=9, textColor=MUTED,
    )

    sections = _extract_sections(report_text)
    score = _parse_score(sections["score"])
    score_color = _score_color(score)

    # Signature cryptographique (avant génération)
    content_for_hash = f"{user_email}|{target}|{scan_date}|{score}|{report_text}"
    signature_hash = hashlib.sha256(content_for_hash.encode()).hexdigest()
    signature_short = f"{signature_hash[:16]}...{signature_hash[-8:]}"

    story = []

    # ---------- EN-TÊTE ----------
    story.append(Paragraph("CERBERVS", brand_style))
    story.append(Paragraph(
        "Rapport de sécurité • Analyse automatisée par IA",
        subtitle_style,
    ))

    # ---------- MÉTADONNÉES ----------
    meta_data = [
        ["Client :", user_email],
        ["Cible :", target],
        ["Date d'analyse :", scan_date],
        ["Date d'édition :", datetime.now().strftime("%d/%m/%Y à %H:%M")],
    ]
    meta_table = Table(meta_data, colWidths=[3.5 * cm, 13 * cm])
    meta_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("TEXTCOLOR", (0, 0), (-1, -1), DARK),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("LINEBELOW", (0, -1), (-1, -1), 0.5, MUTED),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 0.7 * cm))

    # ---------- BLOC SCORE ----------
    score_style = ParagraphStyle(
        "score_big", parent=styles["Normal"],
        fontSize=64, textColor=score_color,
        fontName="Helvetica-Bold", alignment=TA_CENTER, leading=70,
    )
    score_label = ParagraphStyle(
        "score_label", parent=styles["Normal"],
        fontSize=9, textColor=MUTED,
        alignment=TA_CENTER, letterSpacing=1.5,
    )

    score_block = Table(
        [[Paragraph(str(score), score_style)],
         [Paragraph("SCORE DE SÉCURITÉ / 100", score_label)]],
        colWidths=[16 * cm],
    )
    score_block.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ("BOX", (0, 0), (-1, -1), 0.5, MUTED),
    ]))
    story.append(score_block)
    story.append(Spacer(1, 0.7 * cm))

    # ---------- SYNTHÈSE ----------
    if sections["resume"]:
        story.append(Paragraph("📋 Synthèse pour la Direction", h2_style))
        story.append(Paragraph(_md_to_html(sections["resume"]), body_style))

    # ---------- PROBLÈMES DÉTECTÉS ----------
    if sections["problemes"]:
        story.append(Paragraph("🔍 Problèmes détectés", h2_style))
        story.append(Paragraph(_md_to_html(sections["problemes"]), body_style))

    # ---------- ACTIONS PRIORITAIRES ----------
    if sections["actions"]:
        story.append(Paragraph("⚠️ Actions Prioritaires", h2_style))
        story.append(Paragraph(_md_to_html(sections["actions"]), body_style))

    # ---------- DÉTAILS TECHNIQUES (page suivante) ----------
    if sections["details"]:
        story.append(PageBreak())
        story.append(Paragraph("🛠️ Détails Techniques", brand_style))
        story.append(Paragraph(
            "Analyse détaillée pour les équipes IT",
            subtitle_style,
        ))
        story.append(Paragraph(_md_to_html(sections["details"]), body_style))

    # ---------- SIGNATURE ----------
    story.append(Spacer(1, 1.2 * cm))

    signature_block_data = [
        [Paragraph("🔐 SIGNATURE CERBERVS", small_style)],
        [Paragraph(f"<b>Empreinte SHA-256 :</b> {signature_short}", small_style)],
        [Paragraph(
            f"<b>Empreinte complète :</b> <br/>{signature_hash}",
            muted_style,
        )],
        [Paragraph(
            "Ce rapport a été généré automatiquement. "
            "Toute modification du contenu invaliderait cette signature. "
            "L'empreinte SHA-256 peut être recalculée à partir des données du rapport "
            "pour vérifier son intégrité.",
            muted_style,
        )],
    ]
    signature_block = Table(signature_block_data, colWidths=[16 * cm])
    signature_block.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("BOX", (0, 0), (-1, -1), 0.5, BRAND_BLUE),
        ("LINEBEFORE", (0, 0), (0, -1), 3, BRAND_BLUE),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(KeepTogether(signature_block))

    # Build PDF
    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes, signature_hash