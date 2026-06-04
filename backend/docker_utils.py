import sqlite3
import docker

def stop_user_labs(user_id: int):
    docker_client = docker.from_env()

    with sqlite3.connect("db/database.db", timeout=10) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT container_id FROM active_labs WHERE user_id = ?", (user_id,))
        containers = cursor.fetchall()

    for (container_id,) in containers:
        try:
            container = docker_client.containers.get(container_id)
            container.stop()
            container.remove()
        except Exception:
            pass

    with sqlite3.connect("db/database.db", timeout=10) as conn:
        conn.execute("DELETE FROM active_labs WHERE user_id = ?", (user_id,))