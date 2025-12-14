from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from models import User
from extensions import db

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if not user or not user.check_password(password):
            flash('Hatalı e-posta veya şifre.', 'error')
            return redirect(url_for('auth.login'))
            
        if not user.onayli_mi and user.rol != 'Yonetici': # Yöneticiyi veritabanından direkt onaylı yapabiliriz veya ilk setup
             # Not: İlk kullanıcı yönetici olacaksa, bunu DB seed kisminda halledecegiz. 
             # Burada sadece normal akış kontrolü var.
            flash('Hesabınız henüz yönetici tarafından onaylanmadı.', 'warning')
            return redirect(url_for('auth.login'))
            
        login_user(user)
        return redirect(url_for('main.dashboard'))
        
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
        
    if request.method == 'POST':
        ad_soyad = request.form.get('ad_soyad')
        email = request.form.get('email')
        password = request.form.get('password')
        daire_no = request.form.get('daire_no')
        
        user = User.query.filter_by(email=email).first()
        if user:
            flash('Bu e-posta adresi zaten kayıtlı.', 'error')
            return redirect(url_for('auth.register'))
            
        new_user = User(
            ad_soyad=ad_soyad,
            email=email,
            daire_no=int(daire_no),
            rol='Sakin' # Varsayılan rol
        )
        new_user.set_password(password)
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('Kayıt başarılı! Yönetici onayından sonra giriş yapabilirsiniz.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('auth/register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
