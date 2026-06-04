from fastapi import APIRouter, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request
from backend.register import check_valid_password
from passlib.hash import bcrypt
from datetime import datetime
import sqlite3
from typing import Optional

router = APIRouter()
templates = Jinja2Templates(directory="frontend/templates")

@router.get("/reset_password", response_class=HTMLResponse)
def reset_password_get(request: Request, token_hash: Optional[str] = None):
    if not token_hash:
        return RedirectResponse(url="/recover_password", status_code=303)
    return templates.TemplateResponse(request=request, name="reset_password.html", context={"token_hash": token_hash})

@router.post("/reset_password", response_class=HTMLResponse)
def reset_password_post(request: Request, token_hash: str = Form(""), new_password: str = Form(""), confirm_password: str = Form("")):
    with sqlite3.connect("db/database.db") as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT user_id, expires_at, used FROM password_reset_tokens WHERE token_hash = ?",
            (token_hash,)
        )
        result = cursor.fetchone()

        if not result:
            return templates.TemplateResponse(request=request, name="reset_password.html", context={"error": "Invalid token", "token_hash": token_hash})

        user_id, expires_at_str, used = result
        expires_at = datetime.fromisoformat(expires_at_str)

        if used:
            return templates.TemplateResponse(request=request, name="reset_password.html", context={"error": "Invalid token", "token_hash": token_hash})

        if datetime.utcnow() > expires_at:
            return templates.TemplateResponse(request=request, name="reset_password.html", context={"error": "Invalid token", "token_hash": token_hash})

        # Validar campos
        required_fields_errors = []
        if not new_password:
            required_fields_errors.append("New password is required")
        if not confirm_password:
            required_fields_errors.append("Confirm password is required")
        if required_fields_errors:
            return templates.TemplateResponse(request=request, name="reset_password.html", context={"error": "<br>".join(required_fields_errors), "token_hash": token_hash})

        if not check_valid_password(new_password):
            return templates.TemplateResponse(request=request, name="reset_password.html", context={"error": "Password must:<br>Be at least 8 characters long,<br>Include at least one uppercase letter,<br>Include at least one number,<br>Include at least one special character", "token_hash": token_hash})
        elif len(new_password) > 128:
            return templates.TemplateResponse(request=request, name="reset_password.html", context={"error": "Password is too long", "token_hash": token_hash})

        if new_password != confirm_password:
            return templates.TemplateResponse(request=request, name="reset_password.html", context={"error": "Passwords don't match", "token_hash": token_hash})

        # Actualizar contraseña y marcar token como usado
        hashed_password = bcrypt.hash(new_password)
        cursor.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hashed_password, user_id))
        cursor.execute("UPDATE password_reset_tokens SET used = 1 WHERE token_hash = ?", (token_hash,))
        conn.commit()

    return RedirectResponse(url="/", status_code=303)