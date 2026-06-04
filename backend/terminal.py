from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from backend.manage_sessions import check_session
import sqlite3
import docker
import asyncio
import json

router = APIRouter()
templates = Jinja2Templates(directory="frontend/templates")
docker_client = docker.from_env()

@router.get("/terminal/{lab_id}", response_class=HTMLResponse)
def terminal_page(request: Request, lab_id: int):
    # Validar sesión y obtener user_id
    result = check_session(request)
    if isinstance(result, RedirectResponse):
        return HTMLResponse("Unauthorized", status_code=401)
    user_id = result

    with sqlite3.connect("db/database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT container_id FROM active_labs
            WHERE user_id = ? AND lab_id = ?
        """, (user_id, lab_id))
        result = cursor.fetchone()

    if not result:
        return HTMLResponse("No active lab found. Start the lab first.", status_code=404)

    return templates.TemplateResponse(request=request, name="terminal.html", context={
        "lab_id": lab_id,
        "container_id": result[0][:12],
    })

@router.websocket("/ws/terminal/{lab_id}")
async def terminal_ws(websocket: WebSocket, lab_id: int):
    await websocket.accept()

    # Validar sesión desde cookie
    result = check_session(websocket)
    if isinstance(result, RedirectResponse):
        await websocket.close(code=1008)
        return
    user_id = result

    with sqlite3.connect("db/database.db") as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT container_id FROM active_labs
            WHERE user_id = ? AND lab_id = ?
        """, (user_id, lab_id))
        result = cursor.fetchone()

    if not result:
        await websocket.send_text("\r\nNo active container found.\r\n")
        await websocket.close()
        return

    container_id = result[0]

    try:
        container = docker_client.containers.get(container_id)

        LAB_USERS = {
            3: "student1",
            12: "student1",
            13: "student1",
            14: "student1",
            15: "student1",
            16: "student1",
            17: "student1",
            18: "student1",
            19: "student1",
            24: "student1"
        }
        
        exec_id = docker_client.api.exec_create(
            container.id,
            user=LAB_USERS.get(lab_id, "student"),
            workdir=f"/home/{LAB_USERS.get(lab_id, "student")}",
            cmd="/bin/bash",
            stdin=True,
            stdout=True,
            stderr=True,
            tty=True,
        )

        sock = docker_client.api.exec_start(
            exec_id,
            detach=False,
            tty=True,
            socket=True,
        )

        raw_sock = sock._sock
        raw_sock.setblocking(False)

        loop = asyncio.get_event_loop()

        async def read_from_container():
            while True:
                try:
                    data = await loop.run_in_executor(None, raw_sock.recv, 1024)
                    if not data:
                        break
                    await websocket.send_bytes(data)
                except BlockingIOError:
                    await asyncio.sleep(0.05)
                except Exception:
                    break

        async def write_to_container():
            while True:
                try:
                    data = await websocket.receive_bytes()

                    # Comprobar si es un mensaje de resize solo si empieza por {
                    if data and data[0] == ord('{'):
                        try:
                            msg = json.loads(data.decode("utf-8"))
                            if msg.get("type") == "resize":
                                docker_client.api.exec_resize(
                                    exec_id["Id"],
                                    height=msg["rows"],
                                    width=msg["cols"],
                                )
                                continue
                        except (json.JSONDecodeError, UnicodeDecodeError):
                            pass

                    await loop.run_in_executor(None, raw_sock.sendall, data)
                except WebSocketDisconnect:
                    break
                except Exception:
                    break

        await asyncio.gather(
            read_from_container(),
            write_to_container(),
        )

    except Exception as e:
        await websocket.send_text(f"\r\nError: {str(e)}\r\n")
    finally:
        try:
            raw_sock.close()
        except Exception:
            pass
        try:
            await websocket.close()
        except Exception:
            pass