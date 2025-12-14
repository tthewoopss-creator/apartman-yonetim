from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import Due, Payment, User, Notification
from extensions import db

dues_bp = Blueprint('dues', __name__, url_prefix='/dues')

def admin_required():
    if not current_user.is_authenticated or current_user.rol != 'Yonetici':
        flash('Yetkisiz erişim.', 'error')
        return redirect(url_for('main.index'))

@dues_bp.route('/manage', methods=['GET', 'POST'])
@login_required
def manage():
    if current_user.rol != 'Yonetici':
        return redirect(url_for('main.dashboard'))
        
    if request.method == 'POST':
        donem = request.form.get('donem')
        miktar = float(request.form.get('miktar'))
        aciklama = request.form.get('aciklama')
        
        # Aidat Tanımla
        new_due = Due(donem=donem, miktar=miktar, aciklama=aciklama)
        db.session.add(new_due)
        db.session.commit()
        
        # Herkese borç olarak yansıt (Otomatik Payment kaydı oluşturma - ödenmedi olarak)
        users = User.query.filter_by(onayli_mi=True).all()
        for user in users:
            payment = Payment(user_id=user.id, due_id=new_due.id, odendi_mi=False)
            db.session.add(payment)
            
            # Bildirim gönder
            notif = Notification(user_id=user.id, mesaj=f"{donem} aidatı tanımlandı: {miktar} TL")
            db.session.add(notif)
            
        db.session.commit()
        flash('Aidat dönemi başarıyla oluşturuldu ve sakinlere yansıtıldı.', 'success')
        return redirect(url_for('dues.manage'))
        
    dues = Due.query.order_by(Due.created_at.desc()).all()
    return render_template('dues/manage.html', dues=dues)

@dues_bp.route('/pay/<int:payment_id>', methods=['POST'])
@login_required
def pay(payment_id):
    payment = Payment.query.get_or_404(payment_id)
    
    if payment.user_id != current_user.id:
        flash('Bu işlem için yetkiniz yok.', 'error')
        return redirect(url_for('main.dashboard'))
        
    payment.odendi_mi = True
    payment.odeme_tarihi = datetime.utcnow()
    db.session.commit()
    
    flash('Ödeme işleminiz başarıyla alındı.', 'success')
    return redirect(url_for('main.dashboard'))

@dues_bp.route('/my_dues')
@login_required
def my_dues():
    payments = Payment.query.filter_by(user_id=current_user.id).order_by(Payment.id.desc()).all()
    return render_template('dues/list.html', payments=payments)
