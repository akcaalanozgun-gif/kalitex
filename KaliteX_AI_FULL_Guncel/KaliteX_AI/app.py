import os
from pathlib import Path
from uuid import uuid4
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file, jsonify
from werkzeug.utils import secure_filename

from services.database_service import init_db, get_connection
from services.auth_service import authenticate, login_required, role_required, current_user
from services.quality_service import CHECKLIST, validate_quality_form, create_quality_record, list_quality_records, list_nonconformities, create_nonconformity
from services.ai_suggestion_service import suggest_for_nonconformity, suggest_for_quality_record
from services.report_service import export_quality_excel, export_quality_pdf
from services.navigation_service import visible_modules, dashboard_commands
from services.permission_service import role_label

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / 'uploads' / 'quality_photos'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

app = Flask(__name__)
app.secret_key = os.environ.get('KALITEX_SECRET_KEY', 'kalitex-local-dev-secret-change-me')
app.config['MAX_CONTENT_LENGTH'] = 8 * 1024 * 1024


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_upload(file_storage):
    if not file_storage or not file_storage.filename:
        return None
    if not allowed_file(file_storage.filename):
        raise ValueError('Sadece PNG, JPG, JPEG veya WEBP fotoğraf yüklenebilir.')
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    filename = secure_filename(file_storage.filename)
    ext = filename.rsplit('.', 1)[1].lower()
    target = UPLOAD_DIR / f'{uuid4().hex}.{ext}'
    file_storage.save(target)
    return str(target.relative_to(BASE_DIR)).replace('\\', '/')


@app.context_processor
def inject_globals():
    user = current_user()
    role = user.get('role') if user else None
    return {
        'current_user': user,
        'nav_modules': visible_modules(role) if user else [],
        'role_label': role_label(role) if user else '',
    }


@app.route('/', methods=['GET'])
def index():
    return redirect(url_for('dashboard') if current_user() else url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = authenticate(request.form.get('username'), request.form.get('password'))
        if user:
            session.clear()
            session['user'] = {'id': user['id'], 'username': user['username'], 'full_name': user['full_name'], 'role': user['role']}
            flash('Giriş başarılı. İyi çalışmalar.', 'success')
            return redirect(request.args.get('next') or url_for('dashboard'))
        flash('Kullanıcı adı veya şifre hatalı.', 'danger')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('Oturum kapatıldı.', 'info')
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    records = list_quality_records(8)
    ncs = list_nonconformities(8)
    stats = {
        'total': len(list_quality_records(999)),
        'open_nc': sum(1 for n in list_nonconformities(999) if n['action_status'] != 'Kapalı')
    }
    commands = dashboard_commands(current_user().get('role'))
    return render_template('dashboard.html', records=records, ncs=ncs, stats=stats, commands=commands)


@app.route('/quality/new', methods=['GET', 'POST'])
@login_required
def quality_form():
    if request.method == 'POST':
        try:
            errors = validate_quality_form(request.form, request.files)
            if errors:
                for e in errors:
                    flash(e, 'danger')
                return render_template('quality_form.html', checklist=CHECKLIST)
            saved = {'main_photo': save_upload(request.files.get('main_photo'))}
            for key, _ in CHECKLIST:
                saved[f'{key}_photo'] = save_upload(request.files.get(f'{key}_photo'))
            create_quality_record(request.form, saved, current_user()['id'])
            flash('Kalite kontrol kaydı oluşturuldu.', 'success')
            return redirect(url_for('dashboard'))
        except Exception as exc:
            flash(f'Kayıt oluşturulamadı: {exc}', 'danger')
    return render_template('quality_form.html', checklist=CHECKLIST)


@app.route('/nonconformity', methods=['GET', 'POST'])
@login_required
def nonconformity():
    records = list_quality_records(100)
    if request.method == 'POST':
        try:
            photo = save_upload(request.files.get('photo'))
            ai_text = suggest_for_nonconformity(request.form.get('error_type', ''), request.form.get('description', ''), request.form.get('risk_level', ''))
            create_nonconformity(request.form, photo, current_user()['id'], ai_text)
            flash('Uygunsuzluk kaydı açıldı. AI önerisi onaya hazır.', 'success')
            return redirect(url_for('nonconformity'))
        except Exception as exc:
            flash(f'Uygunsuzluk kaydı oluşturulamadı: {exc}', 'danger')
    return render_template('nonconformity.html', records=records, ncs=list_nonconformities(30))


@app.route('/search')
@login_required
def global_search():
    term = request.args.get('q', '').strip()
    results = []
    if len(term) >= 2:
        like = f'%{term}%'
        with get_connection() as conn:
            quality_rows = conn.execute("""
                SELECT id, project, product, serial_number, customer, created_at
                FROM quality_records
                WHERE project LIKE ? OR product LIKE ? OR serial_number LIKE ? OR customer LIKE ?
                ORDER BY created_at DESC LIMIT 15
            """, (like, like, like, like)).fetchall()
            nc_rows = conn.execute("""
                SELECT id, error_type, description, risk_level, action_status, created_at
                FROM nonconformities
                WHERE error_type LIKE ? OR description LIKE ? OR CAST(id AS TEXT) LIKE ?
                ORDER BY created_at DESC LIMIT 15
            """, (like, like, like)).fetchall()
        for row in quality_rows:
            results.append({'type': 'Kalite Kaydı', 'title': f"#{row['id']} · {row['project']}", 'meta': f"{row['product']} · Seri: {row['serial_number']} · {row['customer']}", 'url': url_for('report', record_id=row['id'], kind='excel')})
        for row in nc_rows:
            results.append({'type': 'Uygunsuzluk', 'title': f"UG-{row['id']} · {row['error_type']}", 'meta': f"{row['risk_level']} · {row['action_status']}", 'url': url_for('nonconformity')})
    if request.headers.get('Accept') == 'application/json' or request.args.get('format') == 'json':
        return jsonify({'query': term, 'results': results})
    return render_template('search.html', query=term, results=results)


@app.route('/report/<int:record_id>/<kind>')
@login_required
def report(record_id, kind):
    try:
        path = export_quality_excel(record_id) if kind == 'excel' else export_quality_pdf(record_id)
        return send_file(path, as_attachment=True)
    except Exception as exc:
        flash(f'Rapor oluşturulamadı: {exc}', 'danger')
        return redirect(url_for('dashboard'))


@app.route('/admin')
@login_required
@role_required('admin')
def admin():
    with get_connection() as conn:
        users = conn.execute('SELECT id, username, full_name, role, active, created_at FROM users ORDER BY id').fetchall()
    return render_template('admin.html', users=users)


if __name__ == '__main__':
    init_db()
    app.run(host='127.0.0.1', port=5000, debug=False)
