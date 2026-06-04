from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from backend.manage_sessions import check_session
import sqlite3

router = APIRouter()
templates = Jinja2Templates(directory="frontend/templates")

@router.get("/ranking", response_class=HTMLResponse)
def ranking_get(request: Request):
    result = check_session(request)
    if isinstance(result, RedirectResponse):
        return result
    current_user_id = result

    with sqlite3.connect("db/database.db") as conn:
        cursor = conn.cursor()

        # Obtener username del usuario actual
        cursor.execute("SELECT username FROM users WHERE id = ?", (current_user_id,))
        row = cursor.fetchone()
        current_username = row[0] if row else None

        # Obtener todos los usuarios ordenados por puntos desc, luego por fecha de creación asc (el que llegó antes va primero en caso de empate)
        cursor.execute("""
            SELECT id, username, points
            FROM users
            ORDER BY points DESC, id ASC
        """)
        users = cursor.fetchall()

    # Calcular posiciones con empates
    ranking = []
    position = 1
    for i, (uid, username, points) in enumerate(users):
        if i > 0 and points < users[i-1][2]:
            position = i + 1
        ranking.append({
            "position": position,
            "username": username,
            "points": points,
            "is_current": username == current_username,
        })

    return templates.TemplateResponse(request=request, name="ranking.html", context={
        "ranking": ranking,
        "current_username": current_username,
    })