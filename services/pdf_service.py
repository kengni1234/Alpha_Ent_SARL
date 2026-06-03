"""
ALPHA ENT SARL - Service de génération PDF
Utilise ReportLab pour les PDF professionnels
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.platypus import Image as RLImage
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from io import BytesIO
from datetime import datetime


BRAND_BLUE = colors.HexColor('#1a3a5c')
BRAND_ORANGE = colors.HexColor('#f97316')
LIGHT_GRAY = colors.HexColor('#f8fafc')
MID_GRAY = colors.HexColor('#94a3b8')


def get_header_data():
    return {
        'company': 'ALPHA ENT SARL',
        'slogan': 'Solutions Réseaux & Technologies',
        'address': 'Cameroun',
        'phone': '+237 XXX XXX XXX',
        'email': 'contact@alphaent.cm',
        'website': 'www.alphaent.cm',
    }


def generate_facture_pdf(facture):
    """Génère le PDF d'une facture"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            topMargin=1.5*cm, bottomMargin=2*cm,
                            leftMargin=2*cm, rightMargin=2*cm)
    styles = getSampleStyleSheet()
    story = []

    h = get_header_data()

    # En-tête
    header_data = [
        [Paragraph(f'<font color="#1a3a5c" size="18"><b>{h["company"]}</b></font>', styles['Normal']),
         Paragraph(f'<font color="#f97316" size="14"><b>FACTURE</b></font><br/>'
                   f'<font size="10">N° {facture.numero}</font>', styles['Normal'])],
        [Paragraph(f'<font size="9" color="#64748b">{h["slogan"]}<br/>{h["address"]}<br/>'
                   f'Tél : {h["phone"]}<br/>Email : {h["email"]}</font>', styles['Normal']),
         Paragraph(f'<font size="9">Date : {facture.date_emission.strftime("%d/%m/%Y") if facture.date_emission else ""}<br/>'
                   f'Échéance : {facture.date_echeance.strftime("%d/%m/%Y") if facture.date_echeance else "À réception"}<br/>'
                   f'Statut : {facture.statut.upper()}</font>', styles['Normal'])],
    ]
    header_table = Table(header_data, colWidths=[10*cm, 7*cm])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LINEBELOW', (0, 1), (-1, 1), 0.5, BRAND_BLUE),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 0.5*cm))

    # Client
    client = facture.client
    client_data = [
        [Paragraph('<b>FACTURÉ À :</b>', styles['Normal'])],
        [Paragraph(f'<b>{client.nom_complet}</b><br/>'
                   f'{client.adresse or ""}<br/>'
                   f'{client.ville or ""}<br/>'
                   f'Tél : {client.telephone or ""}<br/>'
                   f'Email : {client.email or ""}', styles['Normal'])],
    ]
    client_table = Table(client_data, colWidths=[17*cm])
    client_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), BRAND_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('PADDING', (0, 0), (-1, -1), 8),
        ('BOX', (0, 0), (-1, -1), 0.5, MID_GRAY),
    ]))
    story.append(client_table)
    story.append(Spacer(1, 0.5*cm))

    # Lignes de facture
    table_data = [['Description', 'Qté', 'Unité', 'P.U. HT', 'Remise', 'Montant HT']]
    for ligne in facture.lignes:
        table_data.append([
            ligne.description,
            str(ligne.quantite),
            ligne.unite,
            f'{float(ligne.prix_unitaire):,.0f} FCFA',
            f'{float(ligne.remise):.1f}%',
            f'{float(ligne.montant_ht):,.0f} FCFA',
        ])

    lines_table = Table(table_data, colWidths=[7*cm, 1.5*cm, 1.5*cm, 2.5*cm, 1.5*cm, 3*cm])
    lines_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), BRAND_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (5, 0), (5, -1), 'RIGHT'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, LIGHT_GRAY]),
        ('GRID', (0, 0), (-1, -1), 0.25, MID_GRAY),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(lines_table)
    story.append(Spacer(1, 0.3*cm))

    # Totaux
    totaux_data = [
        ['', 'Montant HT :', f'{float(facture.montant_ht):,.0f} FCFA'],
        ['', f'TVA ({float(facture.taux_tva):.2f}%) :', f'{float(facture.montant_tva):,.0f} FCFA'],
        ['', f'AIR ({float(facture.taux_air):.2f}%) :', f'{float(facture.montant_air):,.0f} FCFA'],
        ['', 'TOTAL TTC :', f'{float(facture.montant_ttc):,.0f} FCFA'],
        ['', 'Déjà payé :', f'{float(facture.montant_paye):,.0f} FCFA'],
        ['', 'RESTE À PAYER :', f'{float(facture.montant_restant):,.0f} FCFA'],
    ]
    totaux_table = Table(totaux_data, colWidths=[9*cm, 4*cm, 4*cm])
    totaux_table.setStyle(TableStyle([
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (1, 3), (-1, 3), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BACKGROUND', (1, 3), (-1, 3), BRAND_ORANGE),
        ('TEXTCOLOR', (1, 3), (-1, 3), colors.white),
        ('BACKGROUND', (1, 5), (-1, 5), BRAND_BLUE),
        ('TEXTCOLOR', (1, 5), (-1, 5), colors.white),
        ('FONTNAME', (1, 5), (-1, 5), 'Helvetica-Bold'),
        ('PADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(totaux_table)
    story.append(Spacer(1, 1*cm))

    # Mentions légales
    story.append(HRFlowable(width='100%', thickness=0.5, color=MID_GRAY))
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        '<font size="8" color="#64748b">Paiement par virement, Mobile Money (Orange Money / MTN MoMo), ou espèces au bureau. '
        'Tout retard de paiement entraîne des pénalités. ALPHA ENT SARL - RC : XXXX - NIU : XXXXXXXXX</font>',
        styles['Normal']
    ))

    doc.build(story)
    return buffer.getvalue()


def generate_interventions_pdf():
    """Génère un rapport PDF des interventions"""
    from models.operations import Intervention
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=2*cm, bottomMargin=2*cm,
                            leftMargin=2*cm, rightMargin=2*cm)
    styles = getSampleStyleSheet()
    story = []
    h = get_header_data()

    story.append(Paragraph(f'<font size="18" color="#1a3a5c"><b>{h["company"]}</b></font>', styles['Normal']))
    story.append(Paragraph('<font size="14" color="#f97316"><b>Rapport des Interventions</b></font>', styles['Normal']))
    story.append(Paragraph(f'<font size="9">Généré le {datetime.now().strftime("%d/%m/%Y à %H:%M")}</font>', styles['Normal']))
    story.append(Spacer(1, 0.5*cm))

    interventions = Intervention.query.order_by(Intervention.date_planifiee.desc()).limit(50).all()
    data = [['N°', 'Client', 'Type', 'Technicien', 'Date', 'Statut']]
    for inter in interventions:
        data.append([
            inter.numero,
            inter.client.nom_complet if inter.client else '',
            inter.type or '',
            inter.technicien.full_name if inter.technicien else '',
            inter.date_planifiee.strftime('%d/%m/%Y') if inter.date_planifiee else '',
            inter.statut.upper(),
        ])

    table = Table(data, colWidths=[2.5*cm, 4*cm, 2.5*cm, 3*cm, 2.5*cm, 2.5*cm])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), BRAND_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, LIGHT_GRAY]),
        ('GRID', (0, 0), (-1, -1), 0.25, MID_GRAY),
        ('PADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(table)
    doc.build(story)
    return buffer.getvalue()


def generate_rapport_journalier_pdf(rapport):
    """Génère le PDF d'un rapport journalier"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=2*cm, bottomMargin=2*cm,
                            leftMargin=2*cm, rightMargin=2*cm)
    styles = getSampleStyleSheet()
    story = []
    h = get_header_data()

    story.append(Paragraph(f'<font size="18" color="#1a3a5c"><b>{h["company"]}</b></font>', styles['Normal']))
    story.append(Paragraph('<font size="14" color="#f97316"><b>Rapport Journalier</b></font>', styles['Normal']))
    story.append(Spacer(1, 0.5*cm))

    info_data = [
        ['Employé :', rapport.employe.full_name if rapport.employe else ''],
        ['Date :', rapport.date.strftime('%d/%m/%Y') if rapport.date else ''],
        ['Statut :', rapport.statut.upper()],
    ]
    info_table = Table(info_data, colWidths=[4*cm, 13*cm])
    info_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('PADDING', (0, 0), (-1, -1), 5),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 0.5*cm))

    sections = [
        ('Activités Réalisées', rapport.activites_realisees),
        ('Temps Passé', rapport.temps_passe),
        ('Résultats Obtenus', rapport.resultats_obtenus),
        ('Difficultés Rencontrées', rapport.difficultes),
        ('Recommandations', rapport.recommandations),
    ]
    for titre, contenu in sections:
        if contenu:
            story.append(Paragraph(f'<b>{titre}</b>', styles['Normal']))
            story.append(Paragraph(contenu or '', styles['Normal']))
            story.append(Spacer(1, 0.3*cm))

    doc.build(story)
    return buffer.getvalue()
