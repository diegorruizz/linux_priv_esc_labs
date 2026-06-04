from fastapi import APIRouter
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request
from backend.manage_sessions import check_session
import sqlite3

router = APIRouter()
templates = Jinja2Templates(directory="frontend/templates")

@router.get("/menu", response_class=HTMLResponse)
def menu_get(request: Request):
    # Validar sesión y obtener user_id
    result = check_session(request)
    if isinstance(result, RedirectResponse):
        return result
    user_id = result

    with sqlite3.connect("db/database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                labs.id,
                labs.name,
                labs.description,
                labs.difficulty,
                labs.points,
                labs.docker_image,
                labs.created_at,
                COALESCE(user_lab_progress.solved, 0) AS solved,
                CASE WHEN active_labs.user_id IS NOT NULL THEN 1 ELSE 0 END AS active
            FROM labs
            LEFT JOIN user_lab_progress
                ON labs.id = user_lab_progress.lab_id
                AND user_lab_progress.user_id = ?
            LEFT JOIN active_labs
                ON labs.id = active_labs.lab_id
                AND active_labs.user_id = ?
            ORDER BY CASE labs.id
                WHEN 1  THEN 1
                WHEN 11 THEN 2
                WHEN 12 THEN 3
                WHEN 22 THEN 4
                WHEN 2  THEN 5
                WHEN 13 THEN 6
                WHEN 14 THEN 7
                WHEN 3  THEN 8
                WHEN 4  THEN 9
                WHEN 15 THEN 10
                WHEN 23 THEN 11
                WHEN 5  THEN 12
                WHEN 6  THEN 13
                WHEN 16 THEN 14
                WHEN 17 THEN 15
                WHEN 7  THEN 16
                WHEN 8  THEN 17
                WHEN 18 THEN 18
                WHEN 19 THEN 19
                WHEN 24 THEN 20
                WHEN 9  THEN 21
                WHEN 20 THEN 22
                WHEN 21 THEN 23
                WHEN 10 THEN 24
            END ASC
        """, (user_id, user_id))

        labs = cursor.fetchall()

    return templates.TemplateResponse(request=request, name="menu.html", context={"labs": labs})