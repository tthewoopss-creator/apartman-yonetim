from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models import Announcement

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    if current_user.is_authenticated:
        return render_template('dashboard/resident.html' if current_user.rol == 'Sakin' else 'dashboard/admin.html')
    return render_template('auth/login.html') 

@main_bp.route('/dashboard')
@login_required
def dashboard():
    # Son duyuruları al
    announcements = Announcement.query.order_by(Announcement.created_at.desc()).limit(5).all()
    
    if current_user.rol == 'Yonetici':
        from models import User, Issue
        pending_users = User.query.filter_by(onayli_mi=False).all()
        active_issues = Issue.query.filter(Issue.durum != 'Çözüldü').order_by(Issue.created_at.desc()).all()
        return render_template('dashboard/admin.html', 
                               announcements=announcements, 
                               pending_users=pending_users, 
                               active_issues=active_issues)
    else:
        from models import Issue, Payment
        my_issues = Issue.query.filter_by(user_id=current_user.id).order_by(Issue.created_at.desc()).limit(5).all()
        # Ödenmemiş aidatları çek
        unpaid_payments = Payment.query.filter_by(user_id=current_user.id, odendi_mi=False).all()
        total_debt = sum(p.due.miktar for p in unpaid_payments)
        
        return render_template('dashboard/resident.html', 
                               announcements=announcements,
                               my_issues=my_issues,
                               unpaid_payments=unpaid_payments,
                               total_debt=total_debt)
