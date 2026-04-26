import os
import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / 'data'
DB_PATH = DATA_DIR / 'kalitex.db'


def get_connection():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def init_db():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with get_connection() as conn:
        conn.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin','inspector','production','viewer')),
            active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS quality_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project TEXT NOT NULL,
            product TEXT NOT NULL,
            serial_number TEXT NOT NULL,
            customer TEXT NOT NULL,
            control_date TEXT NOT NULL,
            inspector TEXT NOT NULL,
            general_status TEXT NOT NULL CHECK(general_status IN ('OK','NOT_OK')),
            notes TEXT,
            photo_path TEXT,
            created_by INTEGER,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(created_by) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS quality_check_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            record_id INTEGER NOT NULL,
            item_key TEXT NOT NULL,
            item_title TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('OK','NOT_OK')),
            description TEXT,
            photo_path TEXT,
            FOREIGN KEY(record_id) REFERENCES quality_records(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS nonconformities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            record_id INTEGER,
            error_type TEXT NOT NULL,
            description TEXT NOT NULL,
            photo_path TEXT,
            responsible_department TEXT NOT NULL,
            risk_level TEXT NOT NULL CHECK(risk_level IN ('Düşük','Orta','Yüksek','Kritik')),
            action_status TEXT NOT NULL CHECK(action_status IN ('Açık','İşlemde','Kapalı')),
            ai_suggestion TEXT,
            created_by INTEGER,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(record_id) REFERENCES quality_records(id),
            FOREIGN KEY(created_by) REFERENCES users(id)
        );
        ''')
        count = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
        if count == 0:
            conn.executemany(
                'INSERT INTO users (username,password_hash,full_name,role) VALUES (?,?,?,?)',
                [
                    ('admin', generate_password_hash('admin123'), 'Sistem Yöneticisi', 'admin'),
                    ('kontrol', generate_password_hash('kontrol123'), 'Kalite Kontrol', 'inspector')
                ]
            )
        conn.commit()
