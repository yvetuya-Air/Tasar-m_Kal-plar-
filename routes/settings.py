"""Tarayıcıya özgü görünüm tercihleri ve oturum bilgisi."""
from flask import Blueprint,current_app,g,render_template
from security import login_required

bp=Blueprint('settings',__name__)


@bp.get('/ayarlar')
@login_required
def index():
    return render_template('settings.html',session_minutes=int(current_app.config['PERMANENT_SESSION_LIFETIME'].total_seconds()/60),
                           api_configured=bool(current_app.config['GOOGLE_BOOKS_API_KEY']) if g.user.role=='admin' else None)
