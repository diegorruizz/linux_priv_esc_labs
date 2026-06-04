from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from backend.docker_utils import stop_user_labs
import sqlite3

router = APIRouter()

@router.get("/logout")
def logout(request: Request):
    session_token = request.cookies.get("session_token")

    if session_token:
        with sqlite3.connect("db/database.db") as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT user_id FROM sessions WHERE token = ?", (session_token,))
            result = cursor.fetchone()
            if result:
                stop_user_labs(result[0])
            cursor.execute("DELETE FROM sessions WHERE token = ?", (session_token,))
            conn.commit()

    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie(key="session_token", httponly=True, samesite="lax", secure=False)
    return response