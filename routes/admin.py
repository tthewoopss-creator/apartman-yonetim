from flask import Blueprint, redirect, url_for, flash, request, abort, render_template
from flask_login import login_required, current_user
from models import User, Issue, Announcement, Notification
from extensions import db

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required():
    if not current_user.is_authenticated or current_user.rol != 'Yonetici':
        abort(403)

@admin_bp.before_request
def before_request():
    # Blueprint seviyesinde yetki kontrolü
    if not current_user.is_authenticated or current_user.rol != 'Yonetici':
         # Sadece bu blueprint altındaki rotaları korur, ama app.py'de before_request global olabilir
         # En iyisi her fonksiyonda decorator veya bu şekilde check
         pass

@admin_bp.route('/approve_user/<int:user_id>', methods=['POST'])
@login_required
def approve_user(user_id):
    admin_required()
    user = User.query.get_or_404(user_id)
    user.onayli_mi = True
    db.session.commit()
    flash(f'{user.ad_soyad} kullanıcısı onaylandı.', 'success')
    return redirect(url_for('main.dashboard'))

@admin_bp.route('/resolve_issue/<int:issue_id>', methods=['POST'])
@login_required
def resolve_issue(issue_id):
    admin_required()
    issue = Issue.query.get_or_404(issue_id)
    issue.durum = 'Çözüldü'
    
    # Sakine bildirim gönder
    notif = Notification(user_id=issue.user_id, mesaj=f"'{issue.baslik}' başlıklı talebiniz çözüldü.")
    db.session.add(notif)
    db.session.commit()
    
    flash('Talep çözüldü olarak işaretlendi.', 'success')
    return redirect(url_for('main.dashboard'))

@admin_bp.route('/create_announcement', methods=['POST'])
@login_required
def create_announcement():
    admin_required()
    baslik = request.form.get('baslik')
    icerik = request.form.get('icerik')
    
    if baslik and icerik:
        ann = Announcement(baslik=baslik, icerik=icerik)
        db.session.add(ann)
        db.session.commit()
        flash('Duyuru başarıyla yayınlandı.', 'success')
    else:
        flash('Başlık ve içerik gereklidir.', 'error')
        
    return redirect(url_for('main.dashboard'))

@admin_bp.route('/archive')
@login_required
def archive():
    admin_required()
    resolved_issues = Issue.query.filter(Issue.durum == 'Çözüldü').order_by(Issue.created_at.desc()).all()
    return render_template('dashboard/archive.html', issues=resolved_issues)
