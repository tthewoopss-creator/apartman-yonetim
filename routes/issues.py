from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import Issue
from extensions import db

issues_bp = Blueprint('issues', __name__, url_prefix='/issues')

@issues_bp.route('/new', methods=['GET'])
@login_required
def new_issue():
    return render_template('issues/new.html')

@issues_bp.route('/create', methods=['POST'])
@login_required
def create_issue():
    baslik = request.form.get('baslik')
    aciklama = request.form.get('aciklama')
    tur = request.form.get('tur')
    
    issue = Issue(
        user_id=current_user.id,
        baslik=baslik,
        aciklama=aciklama,
        tur=tur,
        durum='Bekliyor'
    )
    db.session.add(issue)
    db.session.commit()
    
    flash('Talebiniz başarıyla oluşturuldu.', 'success')
    return redirect(url_for('main.dashboard'))
