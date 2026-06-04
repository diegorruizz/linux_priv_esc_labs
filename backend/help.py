from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from backend.manage_sessions import check_session

router = APIRouter()
templates = Jinja2Templates(directory="frontend/templates")

@router.get("/help", response_class=HTMLResponse)
def help_get(request: Request):
    result = check_session(request)
    if isinstance(result, RedirectResponse):
        return result

    return templates.TemplateResponse(request=request, name="help.html")