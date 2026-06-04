from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from backend.manage_sessions import check_session
import sqlite3

router = APIRouter()
templates = Jinja2Templates(directory="frontend/templates")

@router.get("/profile", response_class=HTMLResponse)
def profile_get(request: Request):
    user_id = check_session(request)
    if isinstance(user_id, RedirectResponse):
        return user_id

    with sqlite3.connect("db/database.db") as conn:
        cursor = conn.cursor()

        cursor.execute("SELECT username, email, points FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        if not row:
            return RedirectResponse(url="/", status_code=303)
        username, email, points = row

        # Calcular posición en el ranking
        cursor.execute("SELECT id, points FROM users ORDER BY points DESC, id ASC")
        all_users = cursor.fetchall()
        ranking_position = 1
        for i, (uid, pts) in enumerate(all_users):
            if i > 0 and pts < all_users[i-1][1]:
                ranking_position = i + 1
            if uid == user_id:
                break

        cursor.execute("""
            SELECT l.difficulty, COUNT(*) FROM user_lab_progress ulp
            JOIN labs l ON l.id = ulp.lab_id
            WHERE ulp.user_id = ? AND ulp.solved = 1
            GROUP BY l.difficulty
        """, (user_id,))
        solved = {r[0]: r[1] for r in cursor.fetchall()}

    return templates.TemplateResponse(request=request, name="profile.html", context={
        "username": username,
        "email": email,
        "points": points,
        "ranking_position": ranking_position,
        "easy_solved": solved.get("Easy", 0),
        "medium_solved": solved.get("Medium", 0),
        "hard_solved": solved.get("Hard", 0),
    })