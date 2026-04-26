from services.database_service import init_db, get_connection
from services.ai_suggestion_service import suggest_for_nonconformity


def test_database_initializes():
    init_db()
    with get_connection() as conn:
        count = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    assert count >= 2


def test_ai_suggestion_returns_text():
    assert 'Balans' in suggest_for_nonconformity('Balans', 'titreşim yüksek', 'Yüksek')
