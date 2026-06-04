from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from passlib.hash import bcrypt
from backend.manage_sessions import check_session
import sqlite3
import docker

router = APIRouter()
templates = Jinja2Templates(directory="frontend/templates")
docker_client = docker.from_env()

@router.get("/lab/{lab_id}", response_class=HTMLResponse)
def lab_detail(request: Request, lab_id: int):
    # Validar sesión y obtener user_id
    result = check_session(request)
    if isinstance(result, RedirectResponse):
        return result
    user_id = result

    with sqlite3.connect("db/database.db") as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                labs.id, labs.name, labs.description,
                labs.difficulty, labs.points, labs.docker_image,
                labs.created_at,
                COALESCE(user_lab_progress.solved, 0) AS solved
            FROM labs
            LEFT JOIN user_lab_progress
                ON labs.id = user_lab_progress.lab_id
                AND user_lab_progress.user_id = ?
            WHERE labs.id = ?
        """, (user_id, lab_id))
        lab = cursor.fetchone()

        if not lab:
            return RedirectResponse(url="/menu", status_code=303)

        cursor.execute("""
            SELECT container_id FROM active_labs
            WHERE user_id = ? AND lab_id = ?
        """, (user_id, lab_id))
        active = cursor.fetchone()

        cursor.execute("""
            SELECT file_path FROM guides WHERE lab_id = ?
        """, (lab_id,))
        guide = cursor.fetchone()

    return templates.TemplateResponse(request=request, name="lab.html", context={
        "lab": lab,
        "active_container": active[0] if active else None,
        "guide": guide[0] if guide else None,
    })

@router.post("/lab/{lab_id}/start")
def lab_start(request: Request, lab_id: int):
    # Validar sesión y obtener user_id
    result = check_session(request)
    if isinstance(result, RedirectResponse):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    user_id = result

    with sqlite3.connect("db/database.db") as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT container_id FROM active_labs WHERE user_id = ? AND lab_id = ?
        """, (user_id, lab_id))
        existing = cursor.fetchone()
        if existing:
            return JSONResponse({"error": "Lab already running"}, status_code=400)

        cursor.execute("SELECT container_id FROM active_labs WHERE user_id = ?", (user_id,))
        any_active = cursor.fetchone()
        if any_active:
            return JSONResponse({"error": "You already have an active lab. Stop it before starting a new one."}, status_code=400)

        cursor.execute("SELECT docker_image FROM labs WHERE id = ?", (lab_id,))
        lab = cursor.fetchone()
        if not lab:
            return JSONResponse({"error": "Lab not found"}, status_code=404)

        docker_image = lab[0]

    try:
        container = docker_client.containers.run(
            docker_image,
            hostname="LinuxPrivEscLabs",
            extra_hosts={"LinuxPrivEscLabs": "127.0.1.1"},
            detach=True,
            remove=False,
            stdin_open=True,
            tty=True,
            network_mode="none",
        )

        with sqlite3.connect("db/database.db") as conn:
            conn.execute("""
                INSERT INTO active_labs (user_id, lab_id, container_id)
                VALUES (?, ?, ?)
            """, (user_id, lab_id, container.id))

        return JSONResponse({"success": True, "container_id": container.id})

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)

@router.post("/lab/{lab_id}/stop")
def lab_stop(request: Request, lab_id: int):
    # Validar sesión y obtener user_id
    result = check_session(request)
    if isinstance(result, RedirectResponse):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    user_id = result

    with sqlite3.connect("db/database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT container_id FROM active_labs WHERE user_id = ? AND lab_id = ?
        """, (user_id, lab_id))
        result = cursor.fetchone()

    if not result:
        return JSONResponse({"error": "No active lab found"}, status_code=404)

    container_id = result[0]

    try:
        container = docker_client.containers.get(container_id)
        container.stop()
        container.remove()
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)

    with sqlite3.connect("db/database.db") as conn:
        conn.execute("""
            DELETE FROM active_labs WHERE user_id = ? AND lab_id = ?
        """, (user_id, lab_id))

    return JSONResponse({"success": True})

@router.post("/lab/{lab_id}/submit")
async def lab_submit(request: Request, lab_id: int):
    result = check_session(request)
    if isinstance(result, RedirectResponse):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)

    user_id = result

    body = await request.json()
    flag_input = body.get("flag", "").strip()

    with sqlite3.connect("db/database.db") as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT container_id FROM active_labs
            WHERE user_id = ? AND lab_id = ?
        """, (user_id, lab_id))

        active_lab = cursor.fetchone()

        if not active_lab:
            return JSONResponse(
                {"error": "No active lab found"},
                status_code=400
            )

        cursor.execute("""
            SELECT solved FROM user_lab_progress
            WHERE user_id = ? AND lab_id = ?
        """, (user_id, lab_id))

        progress = cursor.fetchone()

        if progress and progress[0] == 1:
            return JSONResponse({"error": "Already solved"}, status_code=400)

        cursor.execute("SELECT flag_hash FROM labs WHERE id = ?", (lab_id,))
        result = cursor.fetchone()

        if not result:
            return JSONResponse({"error": "Flag not found"}, status_code=404)

        flag_hash = result[0]

        if not bcrypt.verify(flag_input, flag_hash):
            return JSONResponse({
                "correct": False,
                "message": "Wrong flag, try again."
            })

        cursor.execute("SELECT points FROM labs WHERE id = ?", (lab_id,))
        lab_points = cursor.fetchone()[0]

        conn.execute("""
            INSERT INTO user_lab_progress (user_id, lab_id, solved, solved_at)
            VALUES (?, ?, 1, datetime('now'))
            ON CONFLICT(user_id, lab_id)
            DO UPDATE SET solved = 1, solved_at = datetime('now')
        """, (user_id, lab_id))

        conn.execute("""
            UPDATE users SET points = points + ?
            WHERE id = ?
        """, (lab_points, user_id))

    return JSONResponse({
        "correct": True,
        "message": f"Correct! +{lab_points} pts"
    })