"""
ALPHA ENT SARL - Service d'export Excel
"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from io import BytesIO
from datetime import datetime, date


BLUE = 'FF1a3a5c'
ORANGE = 'FFf97316'
LIGHT_BLUE = 'FFe8f0fe'
GRAY = 'FF94a3b8'


def style_header_cell(cell, bg_color=BLUE):
    cell.font = Font(bold=True, color='FFFFFFFF', size=11)
    cell.fill = PatternFill('solid', fgColor=bg_color)
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)


def style_title_cell(cell):
    cell.font = Font(bold=True, color=BLUE, size=14)
    cell.alignment = Alignment(horizontal='left', vertical='center')


def add_thin_border(ws, min_row, max_row, min_col, max_col):
    thin = Side(style='thin', color=GRAY)
    for row in ws.iter_rows(min_row=min_row, max_row=max_row, min_col=min_col, max_col=max_col):
        for cell in row:
            cell.border = Border(left=thin, right=thin, top=thin, bottom=thin)


def generate_ca_excel():
    """Génère le rapport CA mensuel en Excel"""
    from models.billing import Paiement, Facture
    from models.client import Client
    from sqlalchemy import func
    from app import db

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'CA Mensuel'
    ws.sheet_view.showGridLines = False

    # Titre
    ws.merge_cells('A1:G1')
    ws['A1'] = 'ALPHA ENT SARL - Rapport Chiffre d\'Affaires'
    style_title_cell(ws['A1'])
    ws.row_dimensions[1].height = 30

    ws.merge_cells('A2:G2')
    ws['A2'] = f'Généré le {datetime.now().strftime("%d/%m/%Y à %H:%M")}'
    ws['A2'].font = Font(color=GRAY, size=9, italic=True)

    # En-tête tableau
    headers = ['Mois', 'Nb Factures', 'Total Facturé (FCFA)', 'Total Encaissé (FCFA)', 'Taux Recouvrement', 'Impayés (FCFA)']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=4, column=col, value=header)
        style_header_cell(cell)

    ws.row_dimensions[4].height = 20

    # Données sur 12 mois
    today = date.today()
    row_num = 5
    for i in range(11, -1, -1):
        m_date = date(today.year, today.month, 1)
        month_num = today.month - i
        year = today.year
        while month_num <= 0:
            month_num += 12
            year -= 1
        m_start = date(year, month_num, 1)
        if month_num == 12:
            m_end = date(year + 1, 1, 1)
        else:
            m_end = date(year, month_num + 1, 1)

        nb_factures = Facture.query.filter(
            Facture.date_emission >= m_start, Facture.date_emission < m_end
        ).count()

        total_facture = db.session.query(func.sum(Facture.montant_ttc)).filter(
            Facture.date_emission >= m_start, Facture.date_emission < m_end
        ).scalar() or 0

        total_encaisse = db.session.query(func.sum(Paiement.montant)).filter(
            Paiement.date_paiement >= m_start, Paiement.date_paiement < m_end
        ).scalar() or 0

        taux = (float(total_encaisse) / float(total_facture) * 100) if total_facture else 0
        impayes = float(total_facture) - float(total_encaisse)

        ws.cell(row=row_num, column=1, value=m_start.strftime('%B %Y'))
        ws.cell(row=row_num, column=2, value=nb_factures)
        ws.cell(row=row_num, column=3, value=float(total_facture))
        ws.cell(row=row_num, column=4, value=float(total_encaisse))
        ws.cell(row=row_num, column=5, value=f'{taux:.1f}%')
        ws.cell(row=row_num, column=6, value=float(impayes))

        if row_num % 2 == 0:
            for col in range(1, 7):
                ws.cell(row=row_num, column=col).fill = PatternFill('solid', fgColor=LIGHT_BLUE)

        row_num += 1

    add_thin_border(ws, 4, row_num - 1, 1, 6)

    # Ajustement colonnes
    col_widths = [20, 15, 25, 25, 20, 20]
    for col, width in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(col)].width = width

    buffer = BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


def generate_clients_excel():
    """Export liste des clients"""
    from models.client import Client
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Clients'
    ws.sheet_view.showGridLines = False

    ws.merge_cells('A1:J1')
    ws['A1'] = 'ALPHA ENT SARL - Liste des Clients'
    style_title_cell(ws['A1'])

    headers = ['Code', 'Nom', 'Type', 'Statut', 'Email', 'Téléphone', 'Ville', 'Commercial', 'Date création']
    for col, h in enumerate(headers, 1):
        style_header_cell(ws.cell(row=3, column=col, value=h))

    clients = Client.query.order_by(Client.created_at.desc()).all()
    for row, client in enumerate(clients, 4):
        ws.cell(row=row, column=1, value=client.code)
        ws.cell(row=row, column=2, value=client.nom_complet)
        ws.cell(row=row, column=3, value=client.type.value if client.type else '')
        ws.cell(row=row, column=4, value=client.status.value if client.status else '')
        ws.cell(row=row, column=5, value=client.email or '')
        ws.cell(row=row, column=6, value=client.telephone or '')
        ws.cell(row=row, column=7, value=client.ville or '')
        ws.cell(row=row, column=8, value=client.commercial.full_name if client.commercial else '')
        ws.cell(row=row, column=9, value=client.created_at.strftime('%d/%m/%Y') if client.created_at else '')
        if row % 2 == 0:
            for col in range(1, 10):
                ws.cell(row=row, column=col).fill = PatternFill('solid', fgColor=LIGHT_BLUE)

    for col in range(1, 10):
        ws.column_dimensions[get_column_letter(col)].width = 18

    buffer = BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


def generate_interventions_excel():
    """Export liste des interventions"""
    from models.operations import Intervention
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Interventions'
    ws.sheet_view.showGridLines = False

    ws.merge_cells('A1:H1')
    ws['A1'] = 'ALPHA ENT SARL - Rapport des Interventions'
    style_title_cell(ws['A1'])

    headers = ['Numéro', 'Client', 'Type', 'Technicien', 'Date Planifiée', 'Date Fin', 'Statut', 'Priorité']
    for col, h in enumerate(headers, 1):
        style_header_cell(ws.cell(row=3, column=col, value=h))

    interventions = Intervention.query.order_by(Intervention.date_planifiee.desc()).all()
    for row, inter in enumerate(interventions, 4):
        ws.cell(row=row, column=1, value=inter.numero)
        ws.cell(row=row, column=2, value=inter.client.nom_complet if inter.client else '')
        ws.cell(row=row, column=3, value=inter.type or '')
        ws.cell(row=row, column=4, value=inter.technicien.full_name if inter.technicien else '')
        ws.cell(row=row, column=5, value=inter.date_planifiee.strftime('%d/%m/%Y %H:%M') if inter.date_planifiee else '')
        ws.cell(row=row, column=6, value=inter.date_fin.strftime('%d/%m/%Y %H:%M') if inter.date_fin else '')
        ws.cell(row=row, column=7, value=inter.statut.upper())
        ws.cell(row=row, column=8, value=inter.priorite or '')
        if row % 2 == 0:
            for col in range(1, 9):
                ws.cell(row=row, column=col).fill = PatternFill('solid', fgColor=LIGHT_BLUE)

    for col in range(1, 9):
        ws.column_dimensions[get_column_letter(col)].width = 20

    buffer = BytesIO()
    wb.save(buffer)
    return buffer.getvalue()
