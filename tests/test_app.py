import pytest
import sqlite3
import hashlib
import os
import sys
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock
from passlib.hash import bcrypt
from fastapi.testclient import TestClient

# Reducir el coste de bcrypt en tests
bcrypt.default_rounds = 4

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from linux_priv_esc_labs import app

# Fixtures
@pytest.fixture(autouse=True)
def test_db(tmp_path, monkeypatch):
    db_path = str(tmp_path / "test.db")

    # Crear esquema y datos de prueba
    with sqlite3.connect(db_path) as conn:
        conn.executescript("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                points INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                token TEXT UNIQUE NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                expires_at DATETIME NOT NULL
            );
            CREATE TABLE pending_registrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL,
                username TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                code_hash TEXT NOT NULL,
                expires_at DATETIME NOT NULL
            );
            CREATE TABLE password_reset_tokens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                token_hash TEXT NOT NULL,
                code_hash TEXT NOT NULL,
                expires_at DATETIME NOT NULL,
                used INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE labs (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT,
                difficulty TEXT,
                points INTEGER,
                docker_image TEXT,
                flag_hash TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE active_labs (
                user_id INTEGER NOT NULL,
                lab_id INTEGER NOT NULL,
                container_id TEXT NOT NULL,
                PRIMARY KEY (user_id, lab_id)
            );
            CREATE TABLE user_lab_progress (
                user_id INTEGER NOT NULL,
                lab_id INTEGER NOT NULL,
                solved INTEGER DEFAULT 0,
                solved_at DATETIME,
                PRIMARY KEY (user_id, lab_id)
            );
            CREATE TABLE guides (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lab_id INTEGER NOT NULL,
                file_path TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Usuario de prueba
        conn.execute(
            "INSERT INTO users (email, username, password_hash, points) VALUES (?, ?, ?, ?)",
            ("test@test.com", "testuser", bcrypt.hash("Password1!"), 100)
        )

        # Laboratorio de prueba
        conn.execute(
            "INSERT INTO labs (id, name, description, difficulty, points, docker_image, flag_hash) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (1, "Test Lab", "A test lab", "Easy", 25, "test_image", bcrypt.hash("flag{test}"))
        )

    # Redirigir la app a la base de datos temporal
    original_connect = sqlite3.connect

    def patched_connect(path, *args, **kwargs):
        if "database.db" in str(path):
            return original_connect(db_path, *args, **kwargs)
        return original_connect(path, *args, **kwargs)

    monkeypatch.setattr(sqlite3, "connect", patched_connect)

    # Evitar la construcción de imágenes Docker durante los tests
    import backend.database as database
    monkeypatch.setattr(database, "build_lab_images", lambda: None)

    return db_path


@pytest.fixture
def client():
    with TestClient(app, raise_server_exceptions=True) as c:
        yield c


@pytest.fixture
def auth_client(client, test_db):
    expires_at = (datetime.utcnow() + timedelta(hours=1)).isoformat()
    token = "test_session_token_abc123"

    with sqlite3.connect(test_db) as conn:
        conn.execute(
            "INSERT INTO sessions (user_id, token, expires_at) VALUES (?, ?, ?)",
            (1, token, expires_at)
        )

    client.cookies.set("session_token", token)
    return client


# Tests unitarios
class TestValidaciones:

    def test_email_valido(self):
        from backend.register import check_valid_email
        assert check_valid_email("usuario@ejemplo.com") is True

    def test_email_invalido_sin_arroba(self):
        from backend.register import check_valid_email
        assert check_valid_email("usuarioejemplo.com") is False

    def test_email_invalido_sin_dominio(self):
        from backend.register import check_valid_email
        assert check_valid_email("usuario@") is False

    def test_username_valido(self):
        from backend.register import check_valid_username
        assert check_valid_username("usuario123") is True

    def test_username_invalido_con_espacios(self):
        from backend.register import check_valid_username
        assert check_valid_username("usuario 123") is False

    def test_username_invalido_con_simbolos(self):
        from backend.register import check_valid_username
        assert check_valid_username("usuario!") is False

    def test_password_valida(self):
        from backend.register import check_valid_password
        assert check_valid_password("Password1!") is True

    def test_password_invalida_sin_mayuscula(self):
        from backend.register import check_valid_password
        assert check_valid_password("password1!") is False

    def test_password_invalida_sin_numero(self):
        from backend.register import check_valid_password
        assert check_valid_password("Password!!") is False

    def test_password_invalida_sin_especial(self):
        from backend.register import check_valid_password
        assert check_valid_password("Password1") is False

    def test_password_invalida_muy_corta(self):
        from backend.register import check_valid_password
        assert check_valid_password("P1!") is False


class TestSesionesUnitarias:

    def test_check_session_sin_cookie_redirige_login(self):
        from starlette.requests import Request
        from fastapi.responses import RedirectResponse
        from backend.manage_sessions import check_session

        request = Request({
            "type": "http",
            "method": "GET",
            "path": "/menu",
            "headers": []
        })

        result = check_session(request)

        assert isinstance(result, RedirectResponse)
        assert result.status_code == 303
        assert result.headers["location"] == "/login"

    def test_check_session_token_invalido_redirige_login(self):
        from starlette.requests import Request
        from fastapi.responses import RedirectResponse
        from backend.manage_sessions import check_session

        request = Request({
            "type": "http",
            "method": "GET",
            "path": "/menu",
            "headers": [(b"cookie", b"session_token=token_invalido")]
        })

        result = check_session(request)

        assert isinstance(result, RedirectResponse)
        assert result.status_code == 303
        assert result.headers["location"] == "/login"
        assert "session_token" in result.headers.get("set-cookie", "")

    def test_check_session_token_valido_devuelve_user_id(self, test_db):
        from starlette.requests import Request
        from backend.manage_sessions import check_session

        expires_at = (datetime.utcnow() + timedelta(hours=1)).isoformat()
        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO sessions (user_id, token, expires_at) VALUES (?, ?, ?)",
                (1, "valid_token", expires_at)
            )

        request = Request({
            "type": "http",
            "method": "GET",
            "path": "/menu",
            "headers": [(b"cookie", b"session_token=valid_token")]
        })

        result = check_session(request)

        assert result == 1

    @patch("backend.manage_sessions.stop_user_labs_on_expiry")
    def test_check_session_expirada_redirige_y_elimina_sesion(self, mock_stop, test_db):
        from starlette.requests import Request
        from fastapi.responses import RedirectResponse
        from backend.manage_sessions import check_session

        expires_at = (datetime.utcnow() - timedelta(hours=1)).isoformat()
        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO sessions (user_id, token, expires_at) VALUES (?, ?, ?)",
                (1, "expired_token", expires_at)
            )

        request = Request({
            "type": "http",
            "method": "GET",
            "path": "/menu",
            "headers": [(b"cookie", b"session_token=expired_token")]
        })

        result = check_session(request)

        assert isinstance(result, RedirectResponse)
        assert result.status_code == 303
        assert result.headers["location"] == "/login"
        mock_stop.assert_called_once_with(1)

        with sqlite3.connect(test_db) as conn:
            session = conn.execute(
                "SELECT * FROM sessions WHERE token = ?",
                ("expired_token",)
            ).fetchone()

        assert session is None

    def test_create_session_crea_cookie_redirige_y_guarda_sesion(self, test_db):
        from backend.manage_sessions import create_session

        response = create_session(1)

        assert response.status_code == 303
        assert response.headers["location"] == "/menu"

        set_cookie = response.headers.get("set-cookie", "")
        assert "session_token=" in set_cookie
        assert "HttpOnly" in set_cookie

        with sqlite3.connect(test_db) as conn:
            session = conn.execute(
                "SELECT user_id, token FROM sessions WHERE user_id = ?",
                (1,)
            ).fetchone()

        assert session is not None
        assert session[0] == 1
        assert len(session[1]) == 64

    def test_create_session_elimina_sesion_anterior_del_usuario(self, test_db):
        from backend.manage_sessions import create_session

        expires_at = (datetime.utcnow() + timedelta(hours=1)).isoformat()
        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO sessions (user_id, token, expires_at) VALUES (?, ?, ?)",
                (1, "old_token", expires_at)
            )

        create_session(1)

        with sqlite3.connect(test_db) as conn:
            sessions = conn.execute(
                "SELECT token FROM sessions WHERE user_id = ?",
                (1,)
            ).fetchall()

        assert len(sessions) == 1
        assert sessions[0][0] != "old_token"


# Tests de sistema: registro
class TestRegistro:

    def test_get_pagina_registro(self, client):
        r = client.get("/register")
        assert r.status_code == 200

    @patch("backend.register.threading.Thread")
    def test_registro_valido_redirige_a_verify(self, mock_thread, client):
        mock_thread.return_value.start = MagicMock()
        r = client.post("/register", data={
            "email": "nuevo@test.com",
            "username": "nuevousuario",
            "password": "Password1!",
            "confirm_password": "Password1!"
        }, follow_redirects=False)
        assert r.status_code == 303
        assert "/verify_code" in r.headers["location"]
        assert "source=register" in r.headers["location"]

    def test_registro_email_ya_existente(self, client):
        r = client.post("/register", data={
            "email": "test@test.com",
            "username": "otrousuario",
            "password": "Password1!",
            "confirm_password": "Password1!"
        })
        assert "already taken" in r.text

    def test_registro_username_ya_existente(self, client):
        r = client.post("/register", data={
            "email": "otro@test.com",
            "username": "testuser",
            "password": "Password1!",
            "confirm_password": "Password1!"
        })
        assert "already taken" in r.text

    def test_registro_campos_vacios(self, client):
        r = client.post("/register", data={})
        assert "required" in r.text.lower()

    def test_registro_email_invalido(self, client):
        r = client.post("/register", data={
            "email": "emailinvalido",
            "username": "usuario",
            "password": "Password1!",
            "confirm_password": "Password1!"
        })
        assert "not valid" in r.text

    def test_registro_passwords_no_coinciden(self, client):
        r = client.post("/register", data={
            "email": "nuevo@test.com",
            "username": "nuevousuario",
            "password": "Password1!",
            "confirm_password": "OtraPass1!"
        })
        assert "don't match" in r.text

    def test_registro_password_debil(self, client):
        r = client.post("/register", data={
            "email": "nuevo@test.com",
            "username": "nuevousuario",
            "password": "debil",
            "confirm_password": "debil"
        })
        assert "Password must" in r.text

    def test_registro_email_muy_largo(self, client):
        r = client.post("/register", data={
            "email": "a" * 250 + "@test.com",
            "username": "nuevousuario",
            "password": "Password1!",
            "confirm_password": "Password1!"
        })
        assert "too long" in r.text

    def test_registro_username_muy_largo(self, client):
        r = client.post("/register", data={
            "email": "nuevo@test.com",
            "username": "u" * 21,
            "password": "Password1!",
            "confirm_password": "Password1!"
        })
        assert "too long" in r.text


# Tests de sistema: login
class TestLogin:

    def test_get_pagina_login(self, client):
        r = client.get("/login")
        assert r.status_code == 200

    def test_login_valido_redirige_a_menu(self, client):
        r = client.post("/login", data={
            "username_or_email": "testuser",
            "password": "Password1!"
        }, follow_redirects=False)
        assert r.status_code == 303
        assert "/menu" in r.headers["location"]

    def test_login_con_email(self, client):
        r = client.post("/login", data={
            "username_or_email": "test@test.com",
            "password": "Password1!"
        }, follow_redirects=False)
        assert r.status_code == 303
        assert "/menu" in r.headers["location"]

    def test_login_password_incorrecta(self, client):
        r = client.post("/login", data={
            "username_or_email": "testuser",
            "password": "WrongPass1!"
        })
        assert "Invalid credentials" in r.text

    def test_login_usuario_inexistente(self, client):
        r = client.post("/login", data={
            "username_or_email": "noexiste",
            "password": "Password1!"
        })
        assert "Invalid credentials" in r.text

    def test_login_campos_vacios(self, client):
        r = client.post("/login", data={})
        assert "required" in r.text.lower()

    def test_login_crea_cookie_de_sesion(self, client):
        r = client.post("/login", data={
            "username_or_email": "testuser",
            "password": "Password1!"
        }, follow_redirects=False)
        assert "session_token" in r.cookies

    def test_login_con_sesion_activa_redirige_a_menu(self, auth_client):
        r = auth_client.get("/login", follow_redirects=False)
        assert r.status_code == 303
        assert "/menu" in r.headers["location"]

    def test_login_reemplaza_sesion_anterior(self, client, test_db):
        expires_at = (datetime.utcnow() + timedelta(hours=1)).isoformat()
        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO sessions (user_id, token, expires_at) VALUES (?, ?, ?)",
                (1, "old_login_token", expires_at)
            )

        r = client.post("/login", data={
            "username_or_email": "testuser",
            "password": "Password1!"
        }, follow_redirects=False)

        assert r.status_code == 303

        with sqlite3.connect(test_db) as conn:
            sessions = conn.execute(
                "SELECT token FROM sessions WHERE user_id = ?",
                (1,)
            ).fetchall()

        assert len(sessions) == 1
        assert sessions[0][0] != "old_login_token"


# Tests de sistema: logout
class TestLogout:

    @patch("backend.logout.stop_user_labs")
    def test_logout_elimina_sesion(self, mock_stop, auth_client, test_db):
        r = auth_client.get("/logout", follow_redirects=False)
        assert r.status_code == 303
        with sqlite3.connect(test_db) as conn:
            result = conn.execute("SELECT * FROM sessions WHERE token = 'test_session_token_abc123'").fetchone()
        assert result is None

    @patch("backend.logout.stop_user_labs")
    def test_logout_borra_cookie(self, mock_stop, auth_client):
        r = auth_client.get("/logout", follow_redirects=False)
        assert r.status_code == 303

    @patch("backend.logout.stop_user_labs")
    def test_logout_redirige_a_login(self, mock_stop, auth_client):
        r = auth_client.get("/logout", follow_redirects=False)
        assert "/" in r.headers["location"]


# Tests de sistema: verificación de código
class TestVerificacionCodigo:

    def test_get_verify_code_source_register(self, client):
        r = client.get("/verify_code?source=register")
        assert r.status_code == 200
        assert "/register" in r.text

    def test_get_verify_code_source_recover(self, client):
        r = client.get("/verify_code?source=recover")
        assert r.status_code == 200
        assert "/recover_password" in r.text

    def test_verify_code_vacio(self, client):
        r = client.post("/verify_code", data={"code": "", "source": "register"})
        assert "required" in r.text.lower()

    def test_verify_code_invalido(self, client):
        r = client.post("/verify_code", data={"code": "000000", "source": "recover"})
        assert "Invalid code" in r.text

    def test_verify_code_registro_valido(self, client, test_db):
        code = "123456"
        code_hash = hashlib.sha256(code.encode()).hexdigest()
        expires_at = (datetime.utcnow() + timedelta(minutes=10)).isoformat()
        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO pending_registrations (email, username, password_hash, code_hash, expires_at) VALUES (?, ?, ?, ?, ?)",
                ("nuevo@test.com", "nuevousuario", bcrypt.hash("Password1!"), code_hash, expires_at)
            )
        r = client.post("/verify_code", data={"code": code, "source": "register"}, follow_redirects=False)
        assert r.status_code == 303

    def test_verify_code_registro_expirado(self, client, test_db):
        code = "654321"
        code_hash = hashlib.sha256(code.encode()).hexdigest()
        expires_at = (datetime.utcnow() - timedelta(minutes=1)).isoformat()
        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO pending_registrations (email, username, password_hash, code_hash, expires_at) VALUES (?, ?, ?, ?, ?)",
                ("expirado@test.com", "expirado", bcrypt.hash("Password1!"), code_hash, expires_at)
            )
        r = client.post("/verify_code", data={"code": code, "source": "register"})
        assert "invalid code" in r.text.lower()

    def test_verify_code_recover_valido_redirige_a_reset(self, client, test_db):
        code = "222222"
        code_hash = hashlib.sha256(code.encode()).hexdigest()
        token_hash = hashlib.sha256("reset-token".encode()).hexdigest()
        expires_at = (datetime.utcnow() + timedelta(minutes=10)).isoformat()

        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO password_reset_tokens (user_id, token_hash, code_hash, expires_at, used) VALUES (?, ?, ?, ?, ?)",
                (1, token_hash, code_hash, expires_at, 0)
            )

        r = client.post("/verify_code", data={
            "code": code,
            "source": "recover"
        }, follow_redirects=False)

        assert r.status_code == 303
        assert f"/reset_password?token_hash={token_hash}" in r.headers["location"]


# Tests de sistema: recuperación de contraseña
class TestRecuperacionContrasena:

    def test_get_pagina_recover(self, client):
        r = client.get("/recover_password")
        assert r.status_code == 200

    @patch("backend.recover_password.threading.Thread")
    def test_recover_email_existente_redirige(self, mock_thread, client):
        mock_thread.return_value.start = MagicMock()
        r = client.post("/recover_password", data={"email": "test@test.com"}, follow_redirects=False)
        assert r.status_code == 303
        assert "source=recover" in r.headers["location"]

    @patch("backend.recover_password.threading.Thread")
    def test_recover_email_inexistente_redirige_igual(self, mock_thread, client):
        # No se debe revelar si el email existe o no
        r = client.post("/recover_password", data={"email": "noexiste@test.com"}, follow_redirects=False)
        assert r.status_code == 303

    def test_recover_email_vacio(self, client):
        r = client.post("/recover_password", data={"email": ""})
        assert "required" in r.text.lower()

    def test_recover_email_invalido(self, client):
        r = client.post("/recover_password", data={"email": "emailinvalido"})
        assert "not valid" in r.text


# Tests de sistema: restablecimiento de contraseña
class TestResetContrasena:

    def test_get_reset_sin_token_redirige(self, client):
        r = client.get("/reset_password", follow_redirects=False)
        assert r.status_code == 303

    def test_get_reset_con_token(self, client):
        r = client.get("/reset_password?token_hash=abc123")
        assert r.status_code == 200

    def test_reset_token_invalido(self, client):
        r = client.post("/reset_password", data={
            "token_hash": "tokeninvalido",
            "new_password": "NewPass1!",
            "confirm_password": "NewPass1!"
        })
        assert "Invalid token" in r.text

    def test_reset_password_valido(self, client, test_db):
        import secrets
        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        expires_at = (datetime.utcnow() + timedelta(minutes=10)).isoformat()
        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO password_reset_tokens (user_id, token_hash, code_hash, expires_at, used) VALUES (?, ?, ?, ?, ?)",
                (1, token_hash, "fakehash", expires_at, 0)
            )
        r = client.post("/reset_password", data={
            "token_hash": token_hash,
            "new_password": "NewPass1!",
            "confirm_password": "NewPass1!"
        }, follow_redirects=False)
        assert r.status_code == 303

    def test_reset_password_valido_actualiza_password_y_marca_token_usado(self, client, test_db):
        token_hash = hashlib.sha256("token-valido".encode()).hexdigest()
        expires_at = (datetime.utcnow() + timedelta(minutes=10)).isoformat()

        with sqlite3.connect(test_db) as conn:
            old_hash = conn.execute(
                "SELECT password_hash FROM users WHERE id = ?",
                (1,)
            ).fetchone()[0]
            conn.execute(
                "INSERT INTO password_reset_tokens (user_id, token_hash, code_hash, expires_at, used) VALUES (?, ?, ?, ?, ?)",
                (1, token_hash, "fakehash", expires_at, 0)
            )

        r = client.post("/reset_password", data={
            "token_hash": token_hash,
            "new_password": "NewPass1!",
            "confirm_password": "NewPass1!"
        }, follow_redirects=False)

        assert r.status_code == 303

        with sqlite3.connect(test_db) as conn:
            new_hash, used = conn.execute("""
                SELECT users.password_hash, password_reset_tokens.used
                FROM users
                JOIN password_reset_tokens ON password_reset_tokens.user_id = users.id
                WHERE users.id = ? AND password_reset_tokens.token_hash = ?
            """, (1, token_hash)).fetchone()

        assert new_hash != old_hash
        assert bcrypt.verify("NewPass1!", new_hash)
        assert used == 1

    def test_reset_token_expirado(self, client, test_db):
        token_hash = hashlib.sha256("token-expirado".encode()).hexdigest()
        expires_at = (datetime.utcnow() - timedelta(minutes=1)).isoformat()

        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO password_reset_tokens (user_id, token_hash, code_hash, expires_at, used) VALUES (?, ?, ?, ?, ?)",
                (1, token_hash, "fakehash", expires_at, 0)
            )

        r = client.post("/reset_password", data={
            "token_hash": token_hash,
            "new_password": "NewPass1!",
            "confirm_password": "NewPass1!"
        })

        assert "Invalid token" in r.text

    def test_reset_token_ya_usado(self, client, test_db):
        token_hash = hashlib.sha256("token-usado".encode()).hexdigest()
        expires_at = (datetime.utcnow() + timedelta(minutes=10)).isoformat()

        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO password_reset_tokens (user_id, token_hash, code_hash, expires_at, used) VALUES (?, ?, ?, ?, ?)",
                (1, token_hash, "fakehash", expires_at, 1)
            )

        r = client.post("/reset_password", data={
            "token_hash": token_hash,
            "new_password": "NewPass1!",
            "confirm_password": "NewPass1!"
        })

        assert "Invalid token" in r.text

    def test_reset_password_debil(self, client, test_db):
        token_hash = hashlib.sha256("token-password-debil".encode()).hexdigest()
        expires_at = (datetime.utcnow() + timedelta(minutes=10)).isoformat()

        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO password_reset_tokens (user_id, token_hash, code_hash, expires_at, used) VALUES (?, ?, ?, ?, ?)",
                (1, token_hash, "fakehash", expires_at, 0)
            )

        r = client.post("/reset_password", data={
            "token_hash": token_hash,
            "new_password": "debil",
            "confirm_password": "debil"
        })

        assert "Password must" in r.text


    def test_reset_passwords_no_coinciden(self, client, test_db):
        import secrets
        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        expires_at = (datetime.utcnow() + timedelta(minutes=10)).isoformat()
        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO password_reset_tokens (user_id, token_hash, code_hash, expires_at, used) VALUES (?, ?, ?, ?, ?)",
                (1, token_hash, "fakehash", expires_at, 0)
            )
        r = client.post("/reset_password", data={
            "token_hash": token_hash,
            "new_password": "NewPass1!",
            "confirm_password": "OtraPass1!"
        })
        assert "don't match" in r.text


# Tests de sistema: sesiones y acceso protegido
class TestSesiones:

    def test_acceso_menu_sin_sesion_redirige(self, client):
        r = client.get("/menu", follow_redirects=False)
        assert r.status_code == 303
        assert "/login" in r.headers["location"]

    def test_acceso_perfil_sin_sesion_redirige(self, client):
        r = client.get("/profile", follow_redirects=False)
        assert r.status_code == 303

    def test_acceso_ranking_sin_sesion_redirige(self, client):
        r = client.get("/ranking", follow_redirects=False)
        assert r.status_code == 303

    def test_acceso_menu_con_sesion_ok(self, auth_client):
        r = auth_client.get("/menu")
        assert r.status_code == 200

    def test_acceso_perfil_con_sesion_ok(self, auth_client):
        r = auth_client.get("/profile")
        assert r.status_code == 200

    def test_acceso_ranking_con_sesion_ok(self, auth_client):
        r = auth_client.get("/ranking")
        assert r.status_code == 200

    @patch("backend.manage_sessions.stop_user_labs_on_expiry")
    def test_sesion_expirada_redirige(self, mock_stop, client, test_db):
        token = "expired_token_xyz"
        expires_at = (datetime.utcnow() - timedelta(hours=1)).isoformat()
        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO sessions (user_id, token, expires_at) VALUES (?, ?, ?)",
                (1, token, expires_at)
            )
        client.cookies.set("session_token", token)
        r = client.get("/menu", follow_redirects=False)
        assert r.status_code == 303
        assert "/login" in r.headers["location"]
        mock_stop.assert_called_once_with(1)


# Tests de sistema: laboratorios
class TestLaboratorios:

    def test_get_lab_sin_sesion_redirige(self, client):
        r = client.get("/lab/1", follow_redirects=False)
        assert r.status_code == 303

    def test_get_lab_inexistente_redirige(self, auth_client):
        r = auth_client.get("/lab/9999", follow_redirects=False)
        assert r.status_code == 303

    def test_get_lab_existente_ok(self, auth_client):
        r = auth_client.get("/lab/1")
        assert r.status_code == 200

    @patch("backend.lab.docker_client")
    def test_start_lab_ok(self, mock_docker, auth_client, test_db):
        mock_container = MagicMock()
        mock_container.id = "abc123container"
        mock_docker.containers.run.return_value = mock_container
        r = auth_client.post("/lab/1/start")
        assert r.status_code == 200
        assert r.json()["success"] is True

    @patch("backend.lab.docker_client")
    def test_start_lab_inexistente_no_llama_docker(self, mock_docker, auth_client):
        r = auth_client.post("/lab/9999/start")

        assert r.status_code == 404
        mock_docker.containers.run.assert_not_called()

    @patch("backend.lab.docker_client")
    def test_start_lab_error_docker_no_crea_active_lab(self, mock_docker, auth_client, test_db):
        mock_docker.containers.run.side_effect = Exception("Docker error")

        r = auth_client.post("/lab/1/start")

        assert r.status_code == 500
        assert "Docker error" in r.json()["error"]

        with sqlite3.connect(test_db) as conn:
            active = conn.execute(
                "SELECT * FROM active_labs WHERE user_id = ? AND lab_id = ?",
                (1, 1)
            ).fetchone()

        assert active is None


    @patch("backend.lab.docker_client")
    def test_start_lab_ya_activo(self, mock_docker, auth_client, test_db):
        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO active_labs (user_id, lab_id, container_id) VALUES (?, ?, ?)",
                (1, 1, "existingcontainer")
            )
        r = auth_client.post("/lab/1/start")
        assert r.status_code == 400
        assert "already running" in r.json()["error"]

    @patch("backend.lab.docker_client")
    def test_start_lab_otro_lab_activo(self, mock_docker, auth_client, test_db):
        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO active_labs (user_id, lab_id, container_id) VALUES (?, ?, ?)",
                (1, 2, "othercontainer")
            )
        r = auth_client.post("/lab/1/start")
        assert r.status_code == 400
        assert "already have an active lab" in r.json()["error"]

    @patch("backend.lab.docker_client")
    def test_stop_lab_ok(self, mock_docker, auth_client, test_db):
        mock_container = MagicMock()
        mock_docker.containers.get.return_value = mock_container
        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO active_labs (user_id, lab_id, container_id) VALUES (?, ?, ?)",
                (1, 1, "abc123container")
            )
        r = auth_client.post("/lab/1/stop")
        assert r.status_code == 200
        assert r.json()["success"] is True

    def test_stop_lab_no_activo(self, auth_client):
        r = auth_client.post("/lab/1/stop")
        assert r.status_code == 404

    def test_submit_flag_correcta_actualiza_puntos_y_progreso(self, auth_client, test_db):
        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO active_labs (user_id, lab_id, container_id) VALUES (?, ?, ?)",
                (1, 1, "abc123container")
            )

        r = auth_client.post("/lab/1/submit", json={"flag": "flag{test}"})

        assert r.status_code == 200
        assert r.json()["correct"] is True

        with sqlite3.connect(test_db) as conn:
            solved = conn.execute(
                "SELECT solved FROM user_lab_progress WHERE user_id = ? AND lab_id = ?",
                (1, 1)
            ).fetchone()
            points = conn.execute(
                "SELECT points FROM users WHERE id = ?",
                (1,)
            ).fetchone()[0]

        assert solved is not None
        assert solved[0] == 1
        assert points == 125

    def test_submit_flag_correcta_sin_lab_activo_rechaza(self, auth_client, test_db):
        r = auth_client.post("/lab/1/submit", json={"flag": "flag{test}"})

        assert r.status_code in (400, 403, 404)

        with sqlite3.connect(test_db) as conn:
            progress = conn.execute(
                "SELECT solved FROM user_lab_progress WHERE user_id = ? AND lab_id = ?",
                (1, 1)
            ).fetchone()
            points = conn.execute(
                "SELECT points FROM users WHERE id = ?",
                (1,)
            ).fetchone()[0]

        assert progress is None
        assert points == 100

    def test_submit_flag_incorrecta(self, auth_client, test_db):
        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO active_labs (user_id, lab_id, container_id) VALUES (?, ?, ?)",
                (1, 1, "abc123container")
            )

        r = auth_client.post("/lab/1/submit", json={"flag": "flag{wrong}"})

        assert r.status_code == 200
        assert r.json()["correct"] is False

    def test_submit_flag_ya_resuelta(self, auth_client, test_db):
        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO active_labs (user_id, lab_id, container_id) VALUES (?, ?, ?)",
                (1, 1, "abc123container")
            )
            conn.execute(
                "INSERT INTO user_lab_progress (user_id, lab_id, solved) VALUES (?, ?, ?)",
                (1, 1, 1)
            )

        r = auth_client.post("/lab/1/submit", json={"flag": "flag{test}"})

        assert r.status_code == 400
        assert "Already solved" in r.json()["error"]

    def test_start_lab_sin_sesion(self, client):
        r = client.post("/lab/1/start")
        assert r.status_code == 401

    def test_stop_lab_sin_sesion(self, client):
        r = client.post("/lab/1/stop")
        assert r.status_code == 401

    def test_submit_flag_sin_sesion(self, client):
        r = client.post("/lab/1/submit", json={"flag": "flag{test}"})
        assert r.status_code == 401


# Tests de sistema: terminal
class TestTerminal:

    def test_terminal_sin_sesion_devuelve_401(self, client):
        r = client.get("/terminal/1")
        assert r.status_code == 401

    def test_terminal_sin_lab_activo_devuelve_404(self, auth_client):
        r = auth_client.get("/terminal/1")
        assert r.status_code == 404
        assert "No active lab" in r.text

    def test_terminal_con_lab_activo_ok(self, auth_client, test_db):
        with sqlite3.connect(test_db) as conn:
            conn.execute(
                "INSERT INTO active_labs (user_id, lab_id, container_id) VALUES (?, ?, ?)",
                (1, 1, "abc123container")
            )

        r = auth_client.get("/terminal/1")

        assert r.status_code == 200


# Tests de sistema: perfil y ranking
class TestPerfilRanking:

    def test_perfil_muestra_datos_usuario(self, auth_client):
        r = auth_client.get("/profile")
        assert r.status_code == 200
        assert "testuser" in r.text

    def test_ranking_muestra_usuarios(self, auth_client):
        r = auth_client.get("/ranking")
        assert r.status_code == 200
        assert "testuser" in r.text

    def test_perfil_muestra_puntos(self, auth_client):
        r = auth_client.get("/profile")
        assert "100" in r.text


# Tests de sistema: páginas generales
class TestPaginasGenerales:

    def test_portada_accesible(self, client):
        r = client.get("/")
        assert r.status_code == 200

    def test_pagina_404(self, client):
        r = client.get("/paginaquenoeexiste")
        assert r.status_code == 404

    def test_ayuda_con_sesion(self, auth_client):
        r = auth_client.get("/help")
        assert r.status_code == 200

    def test_ayuda_sin_sesion_redirige_login(self, client):
        r = client.get("/help", follow_redirects=False)
        assert r.status_code == 303
        assert "/login" in r.headers["location"]