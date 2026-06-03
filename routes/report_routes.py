"""ALPHA ENT SARL - Routes Rapports"""
from flask import Blueprint, render_template, request, send_file
from flask_login import login_required
from io import BytesIO

report_bp = Blueprint('reports', __name__)

@report_bp.route('/')
@login_required
def index():
    return render_template('reports/index.html')

@report_bp.route('/ca-mensuel/excel')
@login_required
def ca_mensuel_excel():
    from services.excel_service import generate_ca_excel
    output = generate_ca_excel()
    return send_file(BytesIO(output), mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                     download_name='CA_Mensuel.xlsx', as_attachment=True)

@report_bp.route('/interventions/pdf')
@login_required
def interventions_pdf():
    from services.pdf_service import generate_interventions_pdf
    output = generate_interventions_pdf()
    return send_file(BytesIO(output), mimetype='application/pdf',
                     download_name='Rapport_Interventions.pdf', as_attachment=True)

@report_bp.route('/rapports-journaliers')
@login_required
def rapports_journaliers():
    from models.operations import RapportJournalier
    from flask_login import current_user
    page = request.args.get('page', 1, type=int)
    query = RapportJournalier.query
    if not current_user.is_admin():
        query = query.filter_by(user_id=current_user.id)
    rapports = query.order_by(RapportJournalier.date.desc()).paginate(page=page, per_page=25)
    return render_template('reports/rapports_journaliers.html', rapports=rapports)
