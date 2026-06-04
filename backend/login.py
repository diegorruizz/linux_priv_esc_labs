from fastapi import APIRouter, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request
from passlib.hash import bcrypt
from backend.manage_sessions import *
import sqlite3

router = APIRouter()
templates = Jinja2Templates(directory="frontend/templates")

@router.get("/login", response_class=HTMLResponse)
def login_get(request: Request):
    # Si ya tiene sesión válida, redirigir al menu
    result = check_session(request)
    if not isinstance(result, RedirectResponse):
        return RedirectResponse(url="/menu", status_code=303)

    return templates.TemplateResponse(request=request, name="login.html")

@router.post("/login", response_class=HTMLResponse)
def login_post(request: Request, username_or_email: str = Form(""), password: str = Form("")):
    # Validar campos obligatorios
    required_fields_errors = []
    if not username_or_email:
        required_fields_errors.append("Username or Email is required")
    if not password:
        required_fields_errors.append("Password is required")
    if required_fields_errors:
        return templates.TemplateResponse(request=request, name="login.html", context={"error": "<br>".join(required_fields_errors)})

    # Validar credenciales
    with sqlite3.connect("db/database.db") as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, password_hash FROM users WHERE email = ? OR username = ?",
            (username_or_email, username_or_email)
        )
        result = cursor.fetchone()
        if not result:
            return templates.TemplateResponse(request=request, name="login.html", context={"error": "Invalid credentials"})
        user_id, hashed_password = result
        if not bcrypt.verify(password, hashed_password):
            return templates.TemplateResponse(request=request, name="login.html", context={"error": "Invalid credentials"})

    # Crear sesión y redirigir al menu
    return create_session(user_id)