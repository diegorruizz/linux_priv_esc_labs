from fastapi.responses import RedirectResponse
from datetime import datetime, timedelta
from fastapi import Request
import sqlite3
import secrets

def stop_user_labs_on_expiry(user_id: int):
    """Llama a stop_user_labs en un hilo para no bloquear la redirección."""
    import threading
    from backend.docker_utils import stop_user_labs
    threading.Thread(target=stop_user_labs, args=(user_id,), daemon=True).start()

def check_session(request: Request):
    session_token = request.cookies.get("session_token")

    if not session_token:
        return RedirectResponse(url="/login", status_code=303)

    with sqlite3.connect("db/database.db") as conn:
        cursor = conn.cursor()

        # Buscar sesión sin filtrar por expiración para poder detectar expiradas
        cursor.execute(
            "SELECT user_id, expires_at FROM sessions WHERE token = ?",
            (session_token,)
        )
        result = cursor.fetchone()

        if not result:
            response = RedirectResponse(url="/login", status_code=303)
            response.delete_cookie("session_token")
            return response

        user_id, expires_at_str = result
        expires_at = datetime.fromisoformat(expires_at_str)

        if datetime.utcnow() > expires_at:
            # Sesión expirada: parar labs y eliminar sesión
            cursor.execute("DELETE FROM sessions WHERE token = ?", (session_token,))
            conn.commit()
            stop_user_labs_on_expiry(user_id)
            response = RedirectResponse(url="/login", status_code=303)
            response.delete_cookie("session_token")
            return response

        return user_id

def create_session(user_id):
    with sqlite3.connect("db/database.db") as conn:
        cursor = conn.cursor()

        cursor.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))

        session_token = secrets.token_hex(32)
        expires_at = datetime.utcnow() + timedelta(hours=1)

        cursor.execute(
            "INSERT INTO sessions (user_id, token, expires_at) VALUES (?, ?, ?)",
            (user_id, session_token, expires_at.isoformat())
        )
        conn.commit()

        response = RedirectResponse(url="/menu", status_code=303)
        response.set_cookie(
            key="session_token",
            value=session_token,
            max_age=3600,
            httponly=True,
            samesite="lax",
            secure=False
        )

        return response