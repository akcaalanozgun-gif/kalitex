import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from app import create_app
from services.database_service import db, User


def test_app_starts_with_admin(tmp_path):
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path/'test.db'}"})
    with app.app_context():
        assert User.query.filter_by(username="admin").first() is not None


def test_login_page_loads(tmp_path):
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path/'test2.db'}"})
    client = app.test_client()
    res = client.get('/login')
    assert res.status_code == 200
    assert b'KaliteX AI' in res.data
