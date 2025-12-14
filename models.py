from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    ad_soyad = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    sifre_hash = db.Column(db.String(256), nullable=False)
    daire_no = db.Column(db.Integer, nullable=False)
    rol = db.Column(db.String(20), default='Sakin') # Yönetici, Sakin
    onayli_mi = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.sifre_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.sifre_hash, password)

class Issue(db.Model):
    __tablename__ = 'issues'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    baslik = db.Column(db.String(150), nullable=False)
    aciklama = db.Column(db.Text, nullable=False)
    tur = db.Column(db.String(50), nullable=False) # Şikayet, Talep, Öneri
    durum = db.Column(db.String(50), default='Bekliyor') # Bekliyor, İşleme Alındı, Çözüldü
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    cozum_tarihi = db.Column(db.DateTime, nullable=True)

    user = db.relationship('User', backref=db.backref('issues', lazy=True))

class Announcement(db.Model):
    __tablename__ = 'announcements'

    id = db.Column(db.Integer, primary_key=True)
    baslik = db.Column(db.String(150), nullable=False)
    icerik = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Notification(db.Model):
    __tablename__ = 'notifications'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    mesaj = db.Column(db.String(255), nullable=False)
    okundu_mu = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('notifications', lazy=True))

class Due(db.Model):
    __tablename__ = 'dues'

    id = db.Column(db.Integer, primary_key=True)
    donem = db.Column(db.String(50), nullable=False) # Örn: "Haziran 2024"
    miktar = db.Column(db.Float, nullable=False)
    aciklama = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Payment(db.Model):
    __tablename__ = 'payments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    due_id = db.Column(db.Integer, db.ForeignKey('dues.id'), nullable=False)
    odendi_mi = db.Column(db.Boolean, default=False)
    odeme_tarihi = db.Column(db.DateTime, nullable=True)
    
    user = db.relationship('User', backref=db.backref('payments', lazy=True))
    due = db.relationship('Due', backref=db.backref('payments', lazy=True))

