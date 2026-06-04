from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from passlib.hash import bcrypt
import sqlite3
import re
import random
import hashlib
import threading
from datetime import datetime, timedelta
import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv
import os

router = APIRouter()
templates = Jinja2Templates(directory="frontend/templates")

def check_valid_email(email):
    regex = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(regex, email) is not None

def check_valid_username(username):
    regex = r"^[a-zA-Z0-9]+$"
    return re.match(regex, username) is not None

def check_valid_password(password):
    regex = r"^(?=.*[A-Z])(?=.*[0-9])(?=.*[!@#$%^&*]).{8,}$"
    return re.match(regex, password) is not None

def send_verification_email(email, username, code):
    load_dotenv()
    EMAIL_USER = os.getenv("EMAIL_USER")
    EMAIL_PASS = os.getenv("EMAIL_APP_PASS")
    if not EMAIL_USER or not EMAIL_PASS:
        return
    msg = MIMEText(f"""
Hi {username},

Welcome to LinuxPrivEscLabs! To complete your registration, please verify your email address.

Your verification code is:

    {code}

This code will expire in 10 minutes.

If you didn't create an account, you can safely ignore this email.

Thanks,
The LinuxPrivEscLabs Team
    """)
    msg['Subject'] = "Verify your email"
    msg['From'] = EMAIL_USER
    msg['To'] = email
    try:
        with smtplib.SMTP("smtp.zoho.eu", 587) as server:
            server.starttls()
            server.login(EMAIL_USER, EMAIL_PASS)
            server.send_message(msg)
    except Exception:
        pass

@router.get("/register", response_class=HTMLResponse)
def register_get(request: Request):
    return templates.TemplateResponse(request=request, name="register.html")

@router.post("/register", response_class=HTMLResponse)
def register_post(request: Request, email: str = Form(""), username: str = Form(""), password: str = Form(""), confirm_password: str = Form("")):
    required_fields_errors = []
    if not email:
        required_fields_errors.append("Email is required")
    if not username:
        required_fields_errors.append("Username is required")
    if not password:
        required_fields_errors.append("Password is required")
    if not confirm_password:
        required_fields_errors.append("Confirm password is required")
    if required_fields_errors:
        return templates.TemplateResponse(request=request, name="register.html", context={"error": "<br>".join(required_fields_errors)})

    if not check_valid_email(email):
        return templates.TemplateResponse(request=request, name="register.html", context={"error": "Email is not valid"})
    elif len(email) > 254:
        return templates.TemplateResponse(request=request, name="register.html", context={"error": "Email is too long"})

    if not check_valid_username(username):
        return templates.TemplateResponse(request=request, name="register.html", context={"error": "Username must only contain letters and numbers"})
    elif len(username) > 20:
        return templates.TemplateResponse(request=request, name="register.html", context={"error": "Username is too long"})

    if not check_valid_password(password):
        return templates.TemplateResponse(request=request, name="register.html", context={"error": "Password must:<br>Be at least 8 characters long,<br>Include at least one uppercase letter,<br>Include at least one number,<br>Include at least one special character"})
    elif len(password) > 128:
        return templates.TemplateResponse(request=request, name="register.html", context={"error": "Password is too long"})

    if password != confirm_password:
        return templates.TemplateResponse(request=request, name="register.html", context={"error": "Passwords don't match"})

    with sqlite3.connect("db/database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE email = ? OR username = ?", (email, username))
        if cursor.fetchone():
            return templates.TemplateResponse(request=request, name="register.html", context={"error": "Username or Email already taken"})

    code = str(random.randint(100000, 999999))
    code_hash = hashlib.sha256(code.encode()).hexdigest()
    expires_at = datetime.utcnow() + timedelta(minutes=10)
    hashed_password = bcrypt.hash(password)

    with sqlite3.connect("db/database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM pending_registrations WHERE email = ?", (email,))
        cursor.execute(
            "INSERT INTO pending_registrations (email, username, password_hash, code_hash, expires_at) VALUES (?, ?, ?, ?, ?)",
            (email, username, hashed_password, code_hash, expires_at.isoformat())
        )
        conn.commit()

    threading.Thread(target=send_verification_email, args=(email, username, code), daemon=True).start()

    return RedirectResponse(url="/verify_code?source=register", status_code=303)