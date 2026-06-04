from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException
from backend.database import init_db
from backend.root import router as root_router
from backend.register import router as register_router
from backend.login import router as login_router
from backend.recover_password import router as recover_password_router
from backend.reset_password import router as reset_password_router
from backend.menu import router as menu_router
from backend.logout import router as logout_router
from backend.lab import router as lab_router
from backend.terminal import router as terminal_router
from backend.profile import router as profile_router
from backend.ranking import router as ranking_router
from backend.help import router as help_router

# Crear una instancia de la app FastAPI
app = FastAPI()

# Incluir rutas del módulo de registro
app.include_router(root_router)
app.include_router(register_router)
app.include_router(login_router)
app.include_router(recover_password_router)
app.include_router(reset_password_router)
app.include_router(menu_router)
app.include_router(logout_router)
app.include_router(lab_router)
app.include_router(terminal_router)
app.include_router(profile_router)
app.include_router(ranking_router)
app.include_router(help_router)

# Servir archivos estáticos (css, js, images, templates)
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# Inicializar la base de datos al arrancar la app
@app.on_event("startup")
def startup():
    init_db()

# Tratar excepción 404 Not Found
templates = Jinja2Templates(directory="frontend/templates")
@app.exception_handler(404)
def not_found(request: Request, exc: StarletteHTTPException):
    return templates.TemplateResponse(request=request, name="404.html", status_code=404)