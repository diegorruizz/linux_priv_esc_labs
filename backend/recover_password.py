from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from backend.register import check_valid_email
import sqlite3
import secrets
import hashlib
import random
import threading
from datetime import datetime, timedelta
import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv
import os

router = APIRouter()
templates = Jinja2Templates(directory="frontend/templates")

def send_reset_email(email, username, code):
    load_dotenv()
    EMAIL_USER = os.getenv("EMAIL_USER")
    EMAIL_PASS = os.getenv("EMAIL_APP_PASS")
    if not EMAIL_USER or not EMAIL_PASS:
        return
    msg = MIMEText(f"""
Hi {username},

We received a request to reset the password for your account.
If you didn't request this, you can safely ignore this email.

Your verification code is:

    {code}

This code will expire in 10 minutes.

Thanks,
The LinuxPrivEscLabs Team
    """)
    msg['Subject'] = "Password reset code"
    msg['From'] = EMAIL_USER
    msg['To'] = email
    try:
        with smtplib.SMTP("smtp.zoho.eu", 587) as server:
            server.starttls()
            server.login(EMAIL_USER, EMAIL_PASS)
            server.send_message(msg)
    except Exception:
        pass

@router.get("/recover_password", response_class=HTMLResponse)
def recover_password_get(request: Request):
    return templates.TemplateResponse(request=request, name="recover_password.html")

@router.post("/recover_password", response_class=HTMLResponse)
def recover_password_post(request: Request, email: str = Form("")):
    if not email:
        return templates.TemplateResponse(request=request, name="recover_password.html", context={"error": "Email is required"})

    if not check_valid_email(email):
        return templates.TemplateResponse(request=request, name="recover_password.html", context={"error": "Email is not valid"})

    with sqlite3.connect("db/database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, username FROM users WHERE email = ?", (email,))
        result = cursor.fetchone()

        if result:
            code = str(random.randint(100000, 999999))
            code_hash = hashlib.sha256(code.encode()).hexdigest()
            token = secrets.token_urlsafe(32)
            token_hash = hashlib.sha256(token.encode()).hexdigest()
            expires_at = datetime.utcnow() + timedelta(minutes=10)

            cursor.execute("DELETE FROM password_reset_tokens WHERE user_id = ?", (result[0],))
            cursor.execute(
                "INSERT INTO password_reset_tokens (user_id, token_hash, code_hash, expires_at) VALUES (?, ?, ?, ?)",
                (result[0], token_hash, code_hash, expires_at.isoformat())
            )
            conn.commit()

            threading.Thread(target=send_reset_email, args=(email, result[1], code), daemon=True).start()

    return RedirectResponse(url="/verify_code?source=recover", status_code=303)


@router.get("/verify_code", response_class=HTMLResponse)
def verify_code_get(request: Request, source: str = "recover"):
    resend_url = "/register" if source == "register" else "/recover_password"
    return templates.TemplateResponse(request=request, name="verify_code.html", context={"resend_url": resend_url, "source": source})

@router.post("/verify_code", response_class=HTMLResponse)
def verify_code_post(request: Request, code: str = Form(""), source: str = Form("recover")):
    resend_url = "/register" if source == "register" else "/recover_password"

    if not code:
        return templates.TemplateResponse(request=request, name="verify_code.html", context={"error": "Code is required", "resend_url": resend_url, "source": source})

    code_hash = hashlib.sha256(code.strip().encode()).hexdigest()

    with sqlite3.connect("db/database.db") as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, email, username, password_hash, expires_at
            FROM pending_registrations
            WHERE code_hash = ?
        """, (code_hash,))
        pending = cursor.fetchone()

        if pending:
            pending_id, email, username, hashed_password, expires_at_str = pending
            expires_at = datetime.fromisoformat(expires_at_str)

            if datetime.utcnow() > expires_at:
                cursor.execute("DELETE FROM pending_registrations WHERE id = ?", (pending_id,))
                conn.commit()
                return templates.TemplateResponse(request=request, name="verify_code.html", context={"error": "Invalid code", "resend_url": resend_url, "source": source})

            try:
                cursor.execute(
                    "INSERT INTO users (email, username, password_hash) VALUES (?, ?, ?)",
                    (email, username, hashed_password)
                )
                cursor.execute("DELETE FROM pending_registrations WHERE id = ?", (pending_id,))
                conn.commit()
            except Exception:
                return templates.TemplateResponse(request=request, name="verify_code.html", context={"error": "Username or Email already taken", "resend_url": resend_url, "source": source})

            return RedirectResponse(url="/", status_code=303)

        cursor.execute("""
            SELECT token_hash, expires_at, used
            FROM password_reset_tokens
            WHERE code_hash = ?
        """, (code_hash,))
        result = cursor.fetchone()

        if not result:
            return templates.TemplateResponse(request=request, name="verify_code.html", context={"error": "Invalid code", "resend_url": resend_url, "source": source})

        token_hash, expires_at_str, used = result
        expires_at = datetime.fromisoformat(expires_at_str)

        if used:
            return templates.TemplateResponse(request=request, name="verify_code.html", context={"error": "Invalid code", "resend_url": resend_url, "source": source})

        if datetime.utcnow() > expires_at:
            return templates.TemplateResponse(request=request, name="verify_code.html", context={"error": "Invalid code", "resend_url": resend_url, "source": source})

    return RedirectResponse(url=f"/reset_password?token_hash={token_hash}", status_code=303)