from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from .config import BASE_DIR, DB_CONFIG
from .db import create_dashboard_seed_for_user, initialize_database
from .services import (
    build_article_html,
    build_aside_html,
    build_sections,
    build_token,
    create_user,
    find_user_by_email,
    get_all_subjects,
    get_chapter_entries,
    get_chapters_by_subject,
    get_dashboard,
    get_entry_resources,
    get_progress_by_user,
    get_questions_by_chapter,
    get_resource_by_id,
    get_topics_by_chapter,
    get_unread_count,
    toggle_bookmark,
    update_progress,
    verify_password,
)
from .xml_utils import parse_request_payload, send_payload


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

ASSETS_DIR = BASE_DIR / "python-backend" / "public"
if ASSETS_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")


@app.on_event("startup")
def on_startup() -> None:
    initialize_database()
    print("Application completed successfully")


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return send_payload(
            request,
            {"success": False, "message": f"Route not found: {request.method} {request.url.path}"},
            status_code=404,
        )
    return send_payload(request, {"success": False, "message": str(exc.detail)}, status_code=exc.status_code)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    return send_payload(request, {"success": False, "message": str(exc) or "Internal server error"}, status_code=500)


@app.get("/")
async def root(request: Request):
    return send_payload(
        request,
        {
            "success": True,
            "message": "Info Edu Python backend is running",
            "database": {
                "host": DB_CONFIG["host"],
                "port": DB_CONFIG["port"],
                "name": DB_CONFIG["database"],
            },
        },
    )


@app.get("/api/health")
async def health(request: Request):
    return send_payload(request, {"success": True, "message": "API healthy"})


@app.get("/favicon.ico")
async def favicon():
    return Response(status_code=204)


@app.post("/api/auth/register")
async def register(request: Request):
    body = await parse_request_payload(request)
    name = body.get("name")
    email = body.get("email")
    password = body.get("password")
    exam_selected = body.get("exam_selected")
    if not name or not email or not password or not exam_selected:
        return send_payload(
            request,
            {"success": False, "message": "name, email, password, exam_selected are required"},
            status_code=400,
        )
    existing = find_user_by_email(str(email))
    if existing:
        return send_payload(request, {"success": False, "message": "Email already registered"}, status_code=409)

    user = create_user(str(name), str(email), str(password), str(exam_selected))
    token_user = {"id": user["id"], "email": str(email), "exam_selected": str(exam_selected)}
    return send_payload(
        request,
        {"success": True, "message": "User registered successfully", "user": user, "token": build_token(token_user)},
        status_code=201,
    )


@app.post("/api/auth/login")
async def login(request: Request):
    body = await parse_request_payload(request)
    email = body.get("email")
    password = body.get("password")
    if not email or not password:
        return send_payload(request, {"success": False, "message": "email and password are required"}, status_code=400)
    user = find_user_by_email(str(email))
    if not user:
        return send_payload(request, {"success": False, "message": "Invalid email or password"}, status_code=401)
    if not verify_password(str(password), str(user["password"])):
        return send_payload(request, {"success": False, "message": "Invalid email or password"}, status_code=401)

    return send_payload(
        request,
        {
            "success": True,
            "message": "Login successful",
            "user": {"id": user["id"], "name": user["name"], "email": user["email"], "exam_selected": user["exam_selected"]},
            "token": build_token(user),
        },
    )


@app.get("/api/subjects")
async def subjects(request: Request):
    exam = request.query_params.get("exam", "")
    user_id = request.query_params.get("userId")
    search = request.query_params.get("search", "")
    status = request.query_params.get("status", "")
    bookmarked = request.query_params.get("bookmarked", "false").lower() == "true"
    data = get_all_subjects(exam, int(user_id) if user_id else None, search, status, bookmarked)
    return send_payload(request, {"success": True, "count": len(data), "data": data})


@app.post("/api/subjects/bookmark")
async def subjects_bookmark(request: Request):
    body = await parse_request_payload(request)
    user_id = body.get("user_id")
    subject_id = body.get("subject_id")
    is_bookmarked = body.get("is_bookmarked")
    if not user_id or not subject_id or not isinstance(is_bookmarked, bool):
        return send_payload(
            request,
            {"success": False, "message": "user_id, subject_id and boolean is_bookmarked are required"},
            status_code=400,
        )
    result = toggle_bookmark(int(user_id), int(subject_id), bool(is_bookmarked))
    return send_payload(request, {"success": True, "data": result})


@app.get("/api/chapters/{subject_id}")
async def chapters(request: Request, subject_id: int):
    user_id = int(request.query_params.get("userId", "0") or 0)
    data = get_chapters_by_subject(subject_id, user_id)
    return send_payload(request, {"success": True, "count": len(data), "data": data})


@app.get("/api/chapters/detail/{chapter_id}/topics")
async def chapter_topics(request: Request, chapter_id: int):
    user_id = int(request.query_params.get("userId", "0") or 0)
    data = get_topics_by_chapter(chapter_id, user_id)
    return send_payload(request, {"success": True, "count": len(data), "data": data})


@app.get("/api/topics/{chapter_id}")
async def topics(request: Request, chapter_id: int):
    user_id = int(request.query_params.get("userId", "0") or 0)
    data = get_topics_by_chapter(chapter_id, user_id)
    return send_payload(request, {"success": True, "count": len(data), "data": data})


@app.get("/api/questions/{chapter_id}")
async def questions(request: Request, chapter_id: int):
    exam = request.query_params.get("exam")
    data = get_questions_by_chapter(chapter_id, exam)
    return send_payload(request, {"success": True, "count": len(data), "data": data})


@app.post("/api/progress/update")
async def progress_update(request: Request):
    body = await parse_request_payload(request)
    user_id = body.get("user_id")
    topic_id = body.get("topic_id")
    is_completed = body.get("is_completed")
    if not user_id or not topic_id or not isinstance(is_completed, bool):
        return send_payload(
            request,
            {"success": False, "message": "user_id, topic_id and boolean is_completed are required"},
            status_code=400,
        )
    data = update_progress(int(user_id), int(topic_id), bool(is_completed))
    return send_payload(request, {"success": True, "message": "Progress updated successfully", "data": data})


@app.get("/api/progress/{user_id}")
async def progress(request: Request, user_id: int):
    data = get_progress_by_user(user_id)
    return send_payload(request, {"success": True, "data": data})


@app.get("/api/dashboard/{user_id}")
async def dashboard(request: Request, user_id: int):
    create_dashboard_seed_for_user(user_id)
    data = get_dashboard(user_id)
    if not data:
        return send_payload(request, {"success": False, "message": "User not found"}, status_code=404)
    return send_payload(request, {"success": True, "data": data})


@app.get("/api/chat/unread-count")
async def unread_count(request: Request):
    user_id = int(request.query_params.get("userId", "1") or 1)
    count = get_unread_count(user_id)
    return send_payload(request, {"success": True, "count": count})


@app.get("/api/chapter-content/{chapter_id}")
async def chapter_content(request: Request, chapter_id: int):
    data = get_chapter_entries(chapter_id)
    return send_payload(request, {"success": True, "count": len(data), "data": data})


@app.get("/api/entry-content/{entry_id}")
async def entry_content(request: Request, entry_id: int):
    data = get_entry_resources(entry_id)
    return send_payload(request, {"success": True, "count": len(data), "data": data})


@app.get("/api/resource-detail/{resource_id}")
async def resource_detail(request: Request, resource_id: int):
    resource = get_resource_by_id(resource_id)
    if not resource:
        return send_payload(request, {"success": False, "message": "Resource not found"}, status_code=404)

    return send_payload(
        request,
        {
            "success": True,
            "data": {
                "resource": resource,
                "article_html": build_article_html(resource),
                "aside_html": build_aside_html(resource),
                "sections": build_sections(resource),
            },
        },
    )
