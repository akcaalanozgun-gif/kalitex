from functools import wraps
from flask import session, redirect, url_for, flash, request
from werkzeug.security import check_password_hash
from services.database_service import get_connection


def authenticate(username, password):
    if not username or not password:
        return None
    with get_connection() as conn:
        user = conn.execute('SELECT * FROM users WHERE username=? AND active=1', (username.strip(),)).fetchone()
    if user and check_password_hash(user['password_hash'], password):
        return dict(user)
    return None


def current_user():
    return session.get('user')


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user():
            flash('Devam etmek için giriş yapın.', 'warning')
            return redirect(url_for('login', next=request.path))
        return view(*args, **kwargs)
    return wrapped


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = current_user()
            if not user or user.get('role') not in roles:
                flash('Bu işlem için yetkiniz yok.', 'danger')
                return redirect(url_for('dashboard'))
            return view(*args, **kwargs)
        return wrapped
    return decorator
