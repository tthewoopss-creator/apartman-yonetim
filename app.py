import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, current_user
from flask_migrate import Migrate

from extensions import db, login_manager, migrate

def create_app():
    app = Flask(__name__)
    
    # Konfigürasyon
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'varsayilan-gizli-anahtar')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///apartman.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    
    migrate.init_app(app, db)

    # Blueprint'leri ve Modelleri buraya ekleyeceğiz
    from models import User
    
    from routes.auth import auth_bp
    from routes.main import main_bp
    from routes.admin import admin_bp
    from routes.issues import issues_bp
    from routes.dues import dues_bp
    from routes.notifications import notifications_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(issues_bp)
    app.register_blueprint(dues_bp)
    app.register_blueprint(notifications_bp)
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
        
    @app.context_processor
    def inject_notifications():
        if not current_user.is_authenticated:
            return dict(notifications=[], unread_count=0)
            
        # Son 5 bildirimi ve okunmamış sayısını çek
        from models import Notification
        notifications = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).limit(5).all()
        unread_count = Notification.query.filter_by(user_id=current_user.id, okundu_mu=False).count()
        return dict(notifications=notifications, unread_count=unread_count)

    with app.app_context():
        db.create_all()

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', debug=True)
