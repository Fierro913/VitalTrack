from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from routers import user, food, glucose_register, web
from templating import BASE_DIR, templates, wants_html
from data.image_storage import IMAGES_URL, IMAGES_DIR
from data.db.db_connection import create_db_tables


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_tables()
    yield


app = FastAPI(lifespan=lifespan, title="VitalTrack")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
app.mount(IMAGES_URL, StaticFiles(directory=IMAGES_DIR), name="images")

@app.exception_handler(StarletteHTTPException)
async def custom_http_exception_handler(request: Request, exc: StarletteHTTPException):
    # Browsers get an HTML error page. API clients keep getting JSON.
    if wants_html(request):
        return templates.TemplateResponse(
            request, "error.html",
            {"title": "Error", "status_code": exc.status_code, "detail": exc.detail},
            status_code=exc.status_code
        )
    return await http_exception_handler(request, exc)


app.include_router(router=web.router, tags=["web"])
app.include_router(router=user.router, prefix="/users", tags=["users"])
app.include_router(router=food.router, prefix="/foods", tags=["foods"])
app.include_router(router=glucose_register.router, prefix="/glucose", tags=["glucose"])