from flask import Blueprint, jsonify
from flask_login import login_required, current_user
from models import Notification
from extensions import db

notifications_bp = Blueprint('notifications', __name__, url_prefix='/notifications')

@notifications_bp.route('/mark_read', methods=['POST'])
@login_required
def mark_read():
    try:
        # Kullanıcının okunmamış tüm bildirimlerini bul ve okundu yap
        unread_notifs = Notification.query.filter_by(user_id=current_user.id, okundu_mu=False).all()
        for notif in unread_notifs:
            notif.okundu_mu = True
        
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
