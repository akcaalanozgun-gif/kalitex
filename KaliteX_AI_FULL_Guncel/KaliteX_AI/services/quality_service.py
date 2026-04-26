from services.database_service import get_connection

CHECKLIST = [
    ('visual', 'Görsel kontrol'),
    ('weld', 'Kaynak ve gövde kontrolü'),
    ('dimension', 'Ölçü ve montaj kontrolü'),
    ('balance', 'Balans / titreşim kontrolü'),
    ('paint', 'Boya ve yüzey kontrolü'),
    ('electric', 'Elektrik / motor kontrolü'),
]


def validate_quality_form(form, files):
    errors = []
    required = ['project', 'product', 'serial_number', 'customer', 'control_date', 'inspector']
    for field in required:
        if not form.get(field, '').strip():
            errors.append(f'{field} alanı zorunludur.')
    for key, title in CHECKLIST:
        status = form.get(f'{key}_status')
        desc = form.get(f'{key}_description', '').strip()
        photo = files.get(f'{key}_photo')
        if status not in ['OK', 'NOT_OK']:
            errors.append(f'{title} durumu seçilmelidir.')
        if status == 'NOT_OK' and not desc and (not photo or not photo.filename):
            errors.append(f'{title} uygun değil ise açıklama veya fotoğraf zorunludur.')
    return errors


def list_quality_records(limit=20):
    with get_connection() as conn:
        return conn.execute('SELECT * FROM quality_records ORDER BY created_at DESC LIMIT ?', (limit,)).fetchall()


def get_quality_record(record_id):
    with get_connection() as conn:
        record = conn.execute('SELECT * FROM quality_records WHERE id=?', (record_id,)).fetchone()
        items = conn.execute('SELECT * FROM quality_check_items WHERE record_id=?', (record_id,)).fetchall()
    return record, items


def create_quality_record(form, saved_photos, user_id):
    items = []
    general_status = 'OK'
    for key, title in CHECKLIST:
        status = form.get(f'{key}_status')
        if status == 'NOT_OK':
            general_status = 'NOT_OK'
        items.append({
            'key': key,
            'title': title,
            'status': status,
            'description': form.get(f'{key}_description', '').strip(),
            'photo_path': saved_photos.get(f'{key}_photo')
        })
    with get_connection() as conn:
        cur = conn.execute('''INSERT INTO quality_records
            (project, product, serial_number, customer, control_date, inspector, general_status, notes, photo_path, created_by)
            VALUES (?,?,?,?,?,?,?,?,?,?)''',
            (form.get('project').strip(), form.get('product').strip(), form.get('serial_number').strip(),
             form.get('customer').strip(), form.get('control_date'), form.get('inspector').strip(),
             general_status, form.get('notes','').strip(), saved_photos.get('main_photo'), user_id))
        record_id = cur.lastrowid
        for item in items:
            conn.execute('''INSERT INTO quality_check_items
                (record_id,item_key,item_title,status,description,photo_path) VALUES (?,?,?,?,?,?)''',
                (record_id, item['key'], item['title'], item['status'], item['description'], item['photo_path']))
        conn.commit()
    return record_id


def list_nonconformities(limit=30):
    with get_connection() as conn:
        return conn.execute('SELECT * FROM nonconformities ORDER BY created_at DESC LIMIT ?', (limit,)).fetchall()


def create_nonconformity(form, photo_path, user_id, ai_suggestion):
    required = ['error_type', 'description', 'responsible_department', 'risk_level', 'action_status']
    for field in required:
        if not form.get(field, '').strip():
            raise ValueError('Zorunlu alanlar eksiksiz doldurulmalıdır.')
    with get_connection() as conn:
        cur = conn.execute('''INSERT INTO nonconformities
            (record_id,error_type,description,photo_path,responsible_department,risk_level,action_status,ai_suggestion,created_by)
            VALUES (?,?,?,?,?,?,?,?,?)''',
            (form.get('record_id') or None, form.get('error_type').strip(), form.get('description').strip(), photo_path,
             form.get('responsible_department').strip(), form.get('risk_level'), form.get('action_status'), ai_suggestion, user_id))
        conn.commit()
        return cur.lastrowid
