import json
from datetime import datetime
from typing import Any

import bcrypt
import jwt

from .config import JWT_SECRET
from .db import create_dashboard_seed_for_user, execute, execute_insert, query_all, query_one


def parse_json_array(value: Any) -> list[Any]:
    if isinstance(value, list):
        return value
    if value is None:
        return []
    if isinstance(value, (bytes, bytearray)):
        value = value.decode("utf-8")
    if isinstance(value, str):
        try:
            data = json.loads(value)
            return data if isinstance(data, list) else []
        except Exception:
            return []
    return []


def normalize_options(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item) for item in value]
    if value is None:
        return []
    if isinstance(value, (bytes, bytearray)):
        value = value.decode("utf-8")
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
            if isinstance(parsed, list):
                return [str(item) for item in parsed]
        except Exception:
            cleaned = value.strip().lstrip("[").rstrip("]")
            if not cleaned:
                return []
            return [item.strip().strip('"') for item in cleaned.split(",") if item.strip()]
    return []


def find_user_by_email(email: str) -> dict[str, Any] | None:
    return query_one(
        "SELECT id, name, email, password, exam_selected FROM users WHERE email = %s LIMIT 1",
        (email,),
    )


def find_user_by_id(user_id: int) -> dict[str, Any] | None:
    return query_one(
        "SELECT id, name, email, exam_selected FROM users WHERE id = %s LIMIT 1",
        (user_id,),
    )


def build_token(user: dict[str, Any]) -> str:
    payload = {
        "id": user["id"],
        "email": user["email"],
        "examSelected": user["exam_selected"],
        "exp": int(datetime.utcnow().timestamp()) + (7 * 24 * 60 * 60),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def create_user(name: str, email: str, password: str, exam_selected: str) -> dict[str, Any] | None:
    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    user_id = execute_insert(
        "INSERT INTO users (name, email, password, exam_selected) VALUES (%s, %s, %s, %s)",
        (name, email, password_hash, exam_selected),
    )
    create_dashboard_seed_for_user(user_id)
    return find_user_by_id(user_id)


def verify_password(raw_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(raw_password.encode("utf-8"), hashed_password.encode("utf-8"))


def get_all_subjects(exam_id: str, user_id: int | None, search: str, status: str, bookmarked: bool) -> list[dict[str, Any]]:
    user_id = int(user_id or 0)
    query = """
      SELECT
        s.id, s.name, s.exam_id, s.icon, s.total_chapters, s.priority_level,
        s.supported_exams, s.preview_points, s.accent_color,
        COUNT(DISTINCT c.id) AS chapter_count,
        COUNT(DISTINCT t.id) AS topic_count,
        COUNT(DISTINCT CASE WHEN up.is_completed = 1 THEN t.id END) AS completed_topics
      FROM subjects s
      LEFT JOIN chapters c ON c.subject_id = s.id
      LEFT JOIN topics t ON t.chapter_id = c.id
      LEFT JOIN user_progress up ON up.topic_id = t.id AND up.user_id = %s
      LEFT JOIN bookmarked_subjects bs ON bs.subject_id = s.id AND bs.user_id = %s
      WHERE 1 = 1
    """
    values: list[Any] = [user_id, user_id]
    if exam_id:
        query += " AND s.exam_id = %s "
        values.append(exam_id)
    if search:
        query += " AND (s.name LIKE %s OR EXISTS (SELECT 1 FROM chapters c2 WHERE c2.subject_id = s.id AND c2.title LIKE %s)) "
        values.extend([f"%{search}%", f"%{search}%"])
    if bookmarked:
        query += " AND bs.user_id IS NOT NULL "
    query += " GROUP BY s.id ORDER BY s.id "

    rows = query_all(query, tuple(values))
    bookmark_rows = query_all("SELECT subject_id FROM bookmarked_subjects WHERE user_id = %s", (user_id,))
    bookmarked_ids = {int(row["subject_id"]) for row in bookmark_rows}

    subjects: list[dict[str, Any]] = []
    for row in rows:
        topic_count = int(row.get("topic_count") or 0)
        completed_topics = int(row.get("completed_topics") or 0)
        progress_percent = round((completed_topics / topic_count) * 100) if topic_count else 0
        learning_status = "not_started"
        if 0 < progress_percent < 100:
            learning_status = "in_progress"
        elif progress_percent == 100:
            learning_status = "completed"

        item = dict(row)
        item["supported_exams"] = parse_json_array(item.get("supported_exams"))
        item["preview_points"] = parse_json_array(item.get("preview_points"))
        item["progress_percent"] = progress_percent
        item["learning_status"] = learning_status
        item["action_label"] = "Continue" if progress_percent > 0 else "Start"
        item["is_bookmarked"] = int(item["id"]) in bookmarked_ids
        subjects.append(item)

    if status:
        subjects = [item for item in subjects if item["learning_status"] == status.lower()]
    return subjects


def toggle_bookmark(user_id: int, subject_id: int, is_bookmarked: bool) -> dict[str, Any]:
    if is_bookmarked:
        execute(
            """
            INSERT INTO bookmarked_subjects (user_id, subject_id)
            VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE created_at = CURRENT_TIMESTAMP
            """,
            (user_id, subject_id),
        )
    else:
        execute("DELETE FROM bookmarked_subjects WHERE user_id = %s AND subject_id = %s", (user_id, subject_id))
    return {"user_id": user_id, "subject_id": subject_id, "is_bookmarked": is_bookmarked}


def _build_generated_chapters(subject_id: int, subject_name: str) -> list[dict[str, Any]]:
    lower_name = subject_name.lower()
    if "history" in lower_name:
        chapter_titles = [
            "Indian History Overview",
            "Ancient History",
            "Medieval History",
            "Modern History",
            "Freedom Struggle",
            "Constitutional Development",
            "Post Independence Consolidation",
            "Art & Culture Linkages",
            "History PYQ Intensive",
            "History Revision Marathon",
        ]
    else:
        chapter_titles = [
            f"{subject_name} - Foundation",
            f"{subject_name} - Core Concepts",
            f"{subject_name} - Advanced Topics",
            f"{subject_name} - Applied Understanding",
            f"{subject_name} - PYQ Focus",
            f"{subject_name} - Revision Zone",
        ]

    generated: list[dict[str, Any]] = []
    for index, title in enumerate(chapter_titles, start=1):
        generated.append(
            {
                "id": int(subject_id) * 1000 + index,
                "subject_id": int(subject_id),
                "title": title,
                "total_topics": 24 if "history" in lower_name else 16,
                "resource_summary": "Live XML resources available",
                "topic_count": 24 if "history" in lower_name else 16,
                "completed_topics": 0,
                "progress_percent": 0,
            }
        )
    return generated


def get_chapters_by_subject(subject_id: int, user_id: int) -> list[dict[str, Any]]:
    subject = query_one("SELECT id, name FROM subjects WHERE id = %s LIMIT 1", (subject_id,))
    subject_name = str((subject or {}).get("name") or f"Subject {subject_id}")
    is_history_subject = "history" in subject_name.lower()

    rows = query_all(
        """
        SELECT
          c.id, c.subject_id, c.title, c.total_topics, c.resource_summary,
          COUNT(DISTINCT t.id) AS topic_count,
          COUNT(DISTINCT CASE WHEN up.is_completed = 1 THEN t.id END) AS completed_topics
        FROM chapters c
        LEFT JOIN topics t ON t.chapter_id = c.id
        LEFT JOIN user_progress up ON up.topic_id = t.id AND up.user_id = %s
        WHERE c.subject_id = %s
        GROUP BY c.id
        ORDER BY c.id
        """,
        (user_id, subject_id),
    )
    result = []
    for row in rows:
        item = dict(row)
        topic_count = int(item.get("topic_count") or 0)
        completed_topics = int(item.get("completed_topics") or 0)
        item["progress_percent"] = round((completed_topics / topic_count) * 100) if topic_count else 0
        result.append(item)
    if result and (not is_history_subject or len(result) >= 8):
        return result

    return _build_generated_chapters(subject_id, subject_name)


def get_topics_by_chapter(chapter_id: int, user_id: int) -> list[dict[str, Any]]:
    return query_all(
        """
        SELECT
          t.id, t.chapter_id, t.title, t.difficulty, t.is_important,
          COALESCE(up.is_completed, 0) AS is_completed
        FROM topics t
        LEFT JOIN user_progress up ON up.topic_id = t.id AND up.user_id = %s
        WHERE t.chapter_id = %s
        ORDER BY t.id
        """,
        (user_id, chapter_id),
    )


def get_questions_by_chapter(chapter_id: int, exam: str | None) -> list[dict[str, Any]]:
    query = """
      SELECT
        q.id, q.topic_id, t.title AS topic_title, c.id AS chapter_id, c.title AS chapter_title,
        q.question, q.options, q.answer, q.year, q.exam
      FROM questions q
      INNER JOIN topics t ON t.id = q.topic_id
      INNER JOIN chapters c ON c.id = t.chapter_id
      WHERE c.id = %s
    """
    params: list[Any] = [chapter_id]
    if exam:
        query += " AND q.exam = %s"
        params.append(exam)
    query += " ORDER BY q.year DESC, q.id ASC"
    rows = query_all(query, tuple(params))
    for row in rows:
        row["options"] = normalize_options(row.get("options"))
    return rows


def get_progress_by_user(user_id: int) -> dict[str, Any]:
    items = query_all(
        """
        SELECT
          up.user_id, up.topic_id, up.is_completed, up.updated_at,
          t.title AS topic_title,
          c.id AS chapter_id, c.title AS chapter_title,
          s.id AS subject_id, s.name AS subject_name
        FROM user_progress up
        INNER JOIN topics t ON t.id = up.topic_id
        INNER JOIN chapters c ON c.id = t.chapter_id
        INNER JOIN subjects s ON s.id = c.subject_id
        WHERE up.user_id = %s
        ORDER BY up.updated_at DESC
        """,
        (user_id,),
    )
    summary = query_one(
        """
        SELECT
          COUNT(DISTINCT t.id) AS total_topics,
          COUNT(DISTINCT CASE WHEN up.is_completed = 1 THEN t.id END) AS completed_topics
        FROM topics t
        LEFT JOIN user_progress up ON up.topic_id = t.id AND up.user_id = %s
        """,
        (user_id,),
    ) or {"total_topics": 0, "completed_topics": 0}

    total_topics = int(summary.get("total_topics") or 0)
    completed_topics = int(summary.get("completed_topics") or 0)
    return {
        "user_id": user_id,
        "total_topics": total_topics,
        "completed_topics": completed_topics,
        "progress_percent": round((completed_topics / total_topics) * 100) if total_topics else 0,
        "items": items,
    }


def update_progress(user_id: int, topic_id: int, is_completed: bool) -> dict[str, Any]:
    execute(
        """
        INSERT INTO user_progress (user_id, topic_id, is_completed)
        VALUES (%s, %s, %s)
        ON DUPLICATE KEY UPDATE is_completed = VALUES(is_completed), updated_at = CURRENT_TIMESTAMP
        """,
        (user_id, topic_id, 1 if is_completed else 0),
    )
    if is_completed:
        topic = query_one(
            """
            SELECT t.title AS topic_title, c.title AS chapter_title
            FROM topics t
            INNER JOIN chapters c ON c.id = t.chapter_id
            WHERE t.id = %s
            LIMIT 1
            """,
            (topic_id,),
        )
        if topic:
            execute(
                "INSERT INTO activity_logs (user_id, icon, title, description) VALUES (%s, 'ok', %s, 'Just now')",
                (user_id, f"Completed {topic['topic_title']} in {topic['chapter_title']}"),
            )
    return get_progress_by_user(user_id)


def get_dashboard(user_id: int) -> dict[str, Any] | None:
    user = find_user_by_id(user_id)
    if not user:
        return None

    stats = query_one(
        "SELECT study_hours_today, day_streak, weekly_topics_gain, today_topics_target FROM user_dashboard_stats WHERE user_id = %s LIMIT 1",
        (user_id,),
    ) or {}
    plans = query_all(
        "SELECT id, title, subtitle, scheduled_time, status, display_order FROM study_plans WHERE user_id = %s ORDER BY display_order ASC, id ASC",
        (user_id,),
    )
    tests = query_all(
        "SELECT title, score_percent, completion_percent, exam_name, taken_at FROM test_results WHERE user_id = %s ORDER BY taken_at DESC",
        (user_id,),
    )
    activities = query_all(
        "SELECT icon, title, description, created_at FROM activity_logs WHERE user_id = %s ORDER BY created_at DESC LIMIT 5",
        (user_id,),
    )
    exams = query_all(
        "SELECT exam_name, progress_percent, color_hex FROM user_exam_stats WHERE user_id = %s ORDER BY display_order ASC, id ASC",
        (user_id,),
    )
    notification = query_one("SELECT unread_count FROM notifications WHERE user_id = %s LIMIT 1", (user_id,)) or {}

    progress = get_progress_by_user(user_id)
    subject_progress = get_all_subjects(str(user["exam_selected"]), user_id, "", "", False)
    latest_test = tests[0] if tests else {"score_percent": 0, "completion_percent": 0}
    done_count = len([item for item in plans if item.get("status") == "done"])

    return {
        "user": user,
        "greeting": {
            "title": f"Good morning, {user['name']}",
            "subtitle": f"You have {int(stats.get('today_topics_target') or len(plans))} topics scheduled today. Keep up the momentum!",
        },
        "stats": {
            "topics_done": progress["completed_topics"],
            "weekly_topics_gain": int(stats.get("weekly_topics_gain") or 0),
            "test_score_percent": int(latest_test.get("score_percent") or 0),
            "test_completion_percent": int(latest_test.get("completion_percent") or 0),
            "study_hours_today": float(stats.get("study_hours_today") or 0),
            "day_streak": int(stats.get("day_streak") or 0),
        },
        "today_plan": {"total": len(plans), "completed": done_count, "items": plans},
        "overall_progress": {
            "progress_percent": progress["progress_percent"],
            "completed_topics": progress["completed_topics"],
            "total_topics": progress["total_topics"],
        },
        "recent_activity": activities,
        "subject_progress": subject_progress,
        "my_exams": exams,
        "notifications": {"unread_count": int(notification.get("unread_count") or 0)},
    }


def get_unread_count(user_id: int) -> int:
    row = query_one("SELECT unread_count FROM notifications WHERE user_id = %s LIMIT 1", (user_id,))
    return int(row["unread_count"]) if row and row.get("unread_count") is not None else 0


def _build_generated_entries(chapter_id: int, chapter_title: str) -> list[dict[str, Any]]:
    def entry_image(title: str, entry_type: str) -> str:
        lower = title.lower()
        if entry_type == "video":
            return "http://localhost:8000/assets/non-constitutional/video-dark.svg"
        if entry_type == "quiz":
            return "http://localhost:8000/assets/local-gov/quiz-card.svg"
        if entry_type == "audio":
            return "http://localhost:8000/assets/constitutional/audio.svg"
        if "mind map" in lower:
            return "http://localhost:8000/assets/non-constitutional/mindmap.svg"
        if "cheat sheet" in lower:
            return "http://localhost:8000/assets/local-gov/cheat-sheet.svg"
        if "ncert" in lower:
            return "http://localhost:8000/assets/constitutional/cooperative.svg"
        if "pyq" in lower:
            return "http://localhost:8000/assets/non-constitutional/mcq.svg"
        if "summary" in lower:
            return "http://localhost:8000/assets/judgements/landmark-2.svg"
        return "http://localhost:8000/assets/local-gov/infographics.svg"

    def guess_entry_type(title: str) -> str:
        lower = title.lower()
        if "video" in lower or "lecture" in lower:
            return "video"
        if "test" in lower or "quiz" in lower:
            return "quiz"
        if "audio" in lower:
            return "audio"
        return "document"

    lower_title = chapter_title.lower()
    if "making of the constitution" in lower_title:
        generated_titles = [
            "Laxmikanth Summary: Making of the Constitution",
            "Constituent Assembly Formation: Making of the Constitution",
            "Committees in Assembly: Making of the Constitution",
            "Working of Constituent Assembly: Making of the Constitution",
            "Mind Map: Making of the Constitution",
            "Cheat Sheet: Making of the Constitution",
            "Laxmikanth Test: Making of the Constitution - 1",
            "Laxmikanth Test: Making of the Constitution - 2",
        ]
    elif "historical development" in lower_title:
        generated_titles = [
            "Laxmikanth Summary: Historical Development of the Constitution of India",
            "Historical Development of the Constitution of India (1773-1858) - 1",
            "Historical Development of the Constitution of India (1858-1909) - 2",
            "Historical Development of the Constitution of India (1909-1935) - 3",
            "Historical Development of the Constitution of India (1935-1947) - 4",
            "Mind Map: Historical Development of the Constitution",
            "Cheat Sheet: Historical Development of the Constitution",
            "Topic Test: Historical Development of the Constitution - 1",
            "Topic Test: Historical Development of the Constitution - 2",
        ]
    elif "federal system" in lower_title:
        generated_titles = [
            "Federal System of the Indian Constitution",
            "Laxmikanth Summary: Federal System",
            "Centre-State Relations",
            "Inter-State Relations",
            "Parliamentary System",
            "Emergency Provisions",
            "Mind Map: Federal System",
            "Cheat Sheet: Federal System",
        ]
    elif "parliamentary system" in lower_title:
        generated_titles = [
            "Parliamentary System",
            "Laxmikanth Summary: Parliamentary System",
            "Features of Parliamentary System",
            "Parliamentary vs Presidential",
            "Mind Map: Parliamentary System",
            "Cheat Sheet: Parliamentary System",
            "Test: Parliamentary System - 1",
            "Test: Parliamentary System - 2",
        ]
    elif "history" in lower_title:
        generated_titles = [
            "Laxmikanth Summary: Indian History",
            "NCERT Summary: Ancient India - 1",
            "NCERT Summary: Ancient India - 2",
            "Indus Valley Civilization",
            "Vedic Age",
            "Mahajanapadas and Rise of Magadha",
            "Buddhism and Jainism",
            "Mauryan Empire",
            "Post-Mauryan Age",
            "Gupta Age",
            "Sangam Age",
            "Early Medieval India",
            "Delhi Sultanate",
            "Mughal Empire",
            "Maratha Power",
            "Advent of Europeans",
            "1857 Revolt",
            "Moderates and Extremists",
            "Gandhian Movements",
            "Constitutional Reforms and Acts",
            "Cheat Sheet: Indian History",
            "Mind Map: Indian History",
            "History PYQ Analysis",
            "Topic Test: Indian History - 1",
            "Topic Test: Indian History - 2",
            "Topic Test: Indian History - 3",
            "Lecture: Modern History Crash Course - 1",
            "Lecture: Modern History Crash Course - 2",
            "Audio Notes: Indian History Quick Revision",
            "Revision Notes: History Timeline in 10 Pages",
        ]
    else:
        generated_titles = [
            f"{chapter_title}: Concept & Overview",
            f"{chapter_title}: Core Features",
            f"{chapter_title}: Historical Context",
            f"{chapter_title}: Constitutional/Legal Basis",
            f"{chapter_title}: Institutional Framework",
            f"{chapter_title}: Important Facts & Tables",
            f"{chapter_title}: PYQ & Exam Focus",
            f"{chapter_title}: Revision Notes",
        ]

    generated: list[dict[str, Any]] = []
    for index, title in enumerate(generated_titles, start=1):
        entry_type = guess_entry_type(title)
        generated.append(
            {
                "id": int(chapter_id) * 100 + index,
                "chapter_id": int(chapter_id),
                "title": title,
                "entry_type": entry_type,
                "meta_text": (
                    "Video | 12:30 min"
                    if entry_type == "video"
                    else "Test | 10 ques | 12 min"
                    if entry_type == "quiz"
                    else "Audio | 08:40 min"
                    if entry_type == "audio"
                    else "Doc | 8 pages"
                ),
                "image_url": entry_image(title, entry_type),
                "display_order": index,
            }
        )
    return generated


def get_chapter_entries(chapter_id: int) -> list[dict[str, Any]]:
    chapter = query_one("SELECT id, title FROM chapters WHERE id = %s LIMIT 1", (chapter_id,))
    chapter_title = str((chapter or {}).get("title") or f"Chapter {chapter_id}")
    is_history_chapter = "history" in chapter_title.lower()

    rows = query_all(
        "SELECT id, chapter_id, title, entry_type, meta_text, image_url, display_order FROM chapter_entries WHERE chapter_id = %s ORDER BY display_order, id",
        (chapter_id,),
    )
    if rows and (not is_history_chapter or len(rows) >= 20):
        return rows

    return _build_generated_entries(chapter_id, chapter_title)


def get_entry_resources(entry_id: int) -> list[dict[str, Any]]:
    rows = query_all(
        "SELECT id, chapter_entry_id, title, resource_type, summary, meta_text, thumbnail_url, content_text, display_order FROM entry_resources WHERE chapter_entry_id = %s ORDER BY display_order, id",
        (entry_id,),
    )
    if rows:
        return rows

    entry = query_one(
        "SELECT id, title, entry_type, meta_text, image_url FROM chapter_entries WHERE id = %s LIMIT 1",
        (entry_id,),
    )
    if not entry:
        chapter_id_guess = int(entry_id) // 100
        chapter = query_one("SELECT id, title FROM chapters WHERE id = %s LIMIT 1", (chapter_id_guess,))
        chapter_title = str((chapter or {}).get("title") or f"Chapter {chapter_id_guess}")
        generated_entries = _build_generated_entries(chapter_id_guess, chapter_title)
        entry = next((item for item in generated_entries if int(item["id"]) == int(entry_id)), None)
        if not entry:
            return []

    title = str(entry.get("title") or "")
    default_thumb = entry.get("image_url") or "http://localhost:8000/assets/local-gov/cheat-sheet.svg"

    common_docs = [
        ("Laxmikanth Summary", "document", "Topic summary", "Doc | 10 pages"),
        ("Cheat Sheet", "document", "Quick revision", "Doc | 1 page"),
        ("Mind Map", "document", "Visual map", "Doc | 1 page"),
        ("NCERT Summary - 1", "document", "NCERT note", "Doc | 5 pages"),
        ("NCERT Summary - 2", "document", "NCERT note", "Doc | 5 pages"),
        ("PYQ Analysis", "document", "PYQ based prep", "Doc | 4 pages"),
        ("Topic Test - 1", "quiz", "Test practice", "Test | 10 ques | 12 min"),
        ("Topic Test - 2", "quiz", "Test practice", "Test | 15 ques | 15 min"),
        ("Concept Video - 1", "video", "Video lecture", "Video | 12:30 min"),
        ("Concept Video - 2", "video", "Video lecture", "Video | 18:20 min"),
        ("PPT Notes", "document", "Slide notes", "Doc | 16 pages"),
        ("Audio Notes", "audio", "Audio revision", "Audio | 08:40 min"),
    ]

    by_title: dict[str, list[tuple[str, str, str, str]]] = {
        "Federal System": [
            ("Laxmikanth Summary: Federal System", "document", "Topic summary", "Doc | 12 pages"),
            ("Centre-State Relations", "document", "Core note", "Doc | 9 pages"),
            ("Inter-State Relations", "document", "Core note", "Doc | 7 pages"),
            ("Laxmikanth Test: Federal System - 1", "quiz", "Topic test", "Test | 10 ques | 12 min"),
            ("Laxmikanth Test: Federal System - 2", "quiz", "Topic test", "Test | 15 ques | 18 min"),
            ("Federal System Explained", "video", "Video lecture", "Video | 17:10 min"),
            ("Cooperative Federalism", "video", "Video lecture", "Video | 13:20 min"),
            ("GS2 PYQ: Federalism", "document", "PYQ note", "Doc | 5 pages"),
            ("Mind Map: Federal System", "document", "Mind map", "Doc | 1 page"),
            ("Cheat Sheet: Federal System", "document", "Quick revision", "Doc | 1 page"),
        ],
        "Parliamentary System": [
            ("Laxmikanth Summary: Parliamentary System", "document", "Topic summary", "Doc | 11 pages"),
            ("Features of Parliamentary System", "document", "Core note", "Doc | 8 pages"),
            ("Parliamentary vs Presidential", "document", "Comparison note", "Doc | 6 pages"),
            ("Parliamentary System - Lecture 1", "video", "Video lecture", "Video | 15:22 min"),
            ("Parliamentary System - Lecture 2", "video", "Video lecture", "Video | 19:10 min"),
            ("Test: Parliamentary System - 1", "quiz", "Topic test", "Test | 10 ques | 12 min"),
            ("Test: Parliamentary System - 2", "quiz", "Topic test", "Test | 20 ques | 20 min"),
            ("Mind Map: Parliamentary System", "document", "Mind map", "Doc | 1 page"),
            ("Cheat Sheet: Parliamentary System", "document", "Quick revision", "Doc | 1 page"),
            ("GS2 PYQ: Parliamentary System", "document", "PYQ note", "Doc | 4 pages"),
        ],
        "Centre-State & Inter-State Relations": [
            ("Summary: Centre-State Relations", "document", "Topic summary", "Doc | 14 pages"),
            ("Legislative Relations", "document", "Core note", "Doc | 7 pages"),
            ("Administrative Relations", "document", "Core note", "Doc | 7 pages"),
            ("Financial Relations", "document", "Core note", "Doc | 8 pages"),
            ("Inter-State Council", "document", "Institution note", "Doc | 3 pages"),
            ("Water Disputes & Zonal Councils", "document", "Current relevance", "Doc | 6 pages"),
            ("Lecture: Centre-State Relations - 1", "video", "Video lecture", "Video | 20:00 min"),
            ("Lecture: Centre-State Relations - 2", "video", "Video lecture", "Video | 18:30 min"),
            ("Test: Centre-State Relations", "quiz", "Topic test", "Test | 15 ques | 18 min"),
            ("Mind Map: Centre-State Relations", "document", "Mind map", "Doc | 1 page"),
            ("GS2 PYQ: Federal Issues", "document", "PYQ note", "Doc | 5 pages"),
        ],
        "Emergency Provisions": [
            ("Laxmikanth Summary: Emergency Provisions", "document", "Topic summary", "Doc | 13 pages"),
            ("National Emergency", "document", "Core note", "Doc | 7 pages"),
            ("President's Rule", "document", "Core note", "Doc | 6 pages"),
            ("Financial Emergency", "document", "Core note", "Doc | 4 pages"),
            ("Emergency Provisions - Lecture 1", "video", "Video lecture", "Video | 14:05 min"),
            ("Emergency Provisions - Lecture 2", "video", "Video lecture", "Video | 16:45 min"),
            ("Test: Emergency Provisions - 1", "quiz", "Topic test", "Test | 10 ques | 12 min"),
            ("Test: Emergency Provisions - 2", "quiz", "Topic test", "Test | 15 ques | 18 min"),
            ("Mind Map: Emergency Provisions", "document", "Mind map", "Doc | 1 page"),
            ("Cheat Sheet: Emergency", "document", "Quick revision", "Doc | 1 page"),
            ("GS2 PYQ: Emergency", "document", "PYQ note", "Doc | 4 pages"),
        ],
    }

    def pick_thumb(name: str, rtype: str) -> str:
        lower = name.lower()
        if rtype == "video":
            return "http://localhost:8000/assets/non-constitutional/video-dark.svg"
        if rtype == "quiz":
            return "http://localhost:8000/assets/local-gov/quiz-card.svg"
        if rtype == "audio":
            return "http://localhost:8000/assets/constitutional/audio.svg"
        if rtype == "flashcard":
            return "http://localhost:8000/assets/local-gov/flashcards.svg"
        if "mind map" in lower:
            return "http://localhost:8000/assets/non-constitutional/mindmap.svg"
        if "cheat sheet" in lower:
            return "http://localhost:8000/assets/local-gov/cheat-sheet.svg"
        if "ncert" in lower:
            return "http://localhost:8000/assets/constitutional/cooperative.svg"
        if "pyq" in lower:
            return "http://localhost:8000/assets/non-constitutional/mcq.svg"
        if "ppt" in lower:
            return "http://localhost:8000/assets/local-gov/ppt-local-government.svg"
        if "summary" in lower:
            return "http://localhost:8000/assets/judgements/landmark-2.svg"
        return default_thumb

    def pick_meta(name: str, rtype: str, meta: str) -> str:
        if rtype == "video" and "Video |" not in meta:
            return "Video | 14:30 min"
        if rtype == "quiz" and "Test |" not in meta:
            return "Test | 10 ques | 12 min"
        if rtype == "audio" and "Audio |" not in meta:
            return "Audio | 08:40 min"
        if rtype == "flashcard" and "Flashcard |" not in meta:
            return "Flashcard | 35 cards"
        if rtype == "document" and "Doc |" not in meta:
            return "Doc | 8 pages"
        return meta

    lower_title = title.lower()

    if "making of the constitution" in lower_title:
        blueprint = [
            ("Laxmikanth Summary: Making of the Constitution", "document", "Doc summary", "Doc | 10 pages"),
            ("Constituent Assembly Formation: Making of the Constitution", "video", "Historic video", "Video | 12:45 min"),
            ("Committees in Assembly: Making of the Constitution", "video", "Committee mapping", "Video | 09:50 min"),
            ("Working of Constituent Assembly: Making of the Constitution", "document", "Working process", "Doc | 8 pages"),
            ("Cheat Sheet: Making of the Constitution", "document", "Quick revision", "Doc | 1 page"),
            ("Mind Map: Making of the Constitution", "document", "Visual map", "Doc | 1 page"),
            ("Topic Test: Making of the Constitution - 1", "quiz", "Practice test", "Test | 10 ques | 12 min"),
            ("Topic Test: Making of the Constitution - 2", "quiz", "Practice test", "Test | 15 ques | 18 min"),
            ("Audio Notes: Making of the Constitution", "audio", "Audio revision", "Audio | 10:00 min"),
        ]
    elif "historical development" in lower_title:
        blueprint = [
            ("Laxmikanth Summary: Historical Development of the Constitution of India", "document", "Doc summary", "Doc | 12 pages"),
            ("Historical Development of the Constitution of India (1773-1858) - 1", "video", "Timeline video", "Video | 12:30 min"),
            ("Historical Development of the Constitution of India (1858-1909) - 2", "video", "Timeline video", "Video | 13:10 min"),
            ("Historical Development of the Constitution of India (1909-1935) - 3", "video", "Timeline video", "Video | 14:20 min"),
            ("Historical Development of the Constitution of India (1935-1947) - 4", "video", "Timeline video", "Video | 11:40 min"),
            ("Cheat Sheet: Historical Development of the Constitution", "document", "Quick revision", "Doc | 1 page"),
            ("Mind Map: Historical Development of the Constitution", "document", "Visual map", "Doc | 1 page"),
            ("Topic Test: Historical Development of the Constitution - 1", "quiz", "Practice test", "Test | 10 ques | 12 min"),
            ("Topic Test: Historical Development of the Constitution - 2", "quiz", "Practice test", "Test | 15 ques | 18 min"),
        ]
    else:
        blueprint = by_title.get(title, common_docs)
    generated: list[dict[str, Any]] = []
    for index, (name, rtype, summary, meta) in enumerate(blueprint, start=1):
        final_meta = pick_meta(name, rtype, meta)
        generated.append(
            {
                "id": int(entry_id) * 1000 + index,
                "chapter_entry_id": int(entry_id),
                "title": name,
                "resource_type": rtype,
                "summary": summary,
                "meta_text": final_meta,
                "thumbnail_url": pick_thumb(name, rtype),
                "content_text": f"{name} for {title}. {entry.get('meta_text') or 'Structured preparation content.'}",
                "display_order": index,
            }
        )

    return generated


def get_resource_by_id(resource_id: int) -> dict[str, Any] | None:
    row = query_one(
        "SELECT id, chapter_entry_id, title, resource_type, summary, meta_text, thumbnail_url, content_text, display_order FROM entry_resources WHERE id = %s LIMIT 1",
        (resource_id,),
    )
    if row:
        return row

    entry_id = int(resource_id) // 1000
    candidates = get_entry_resources(entry_id)
    for item in candidates:
        if int(item.get("id") or 0) == int(resource_id):
            return item
    return None


def build_article_html(resource: dict[str, Any]) -> str:
    title = resource.get("title") or ""

    if title == "Laxmikanth Summary: Historical Development of the Constitution of India":
        return """
        <article class="xml-article">
          <section class="resource-section">
            <h4>Historical Development of the Constitution of India</h4>
            <p>
              This page presents a complete long-form historical timeline from Company rule to constitutional
              democracy, designed for revision, PYQ practice, and mains answer framing.
            </p>
            <img class="resource-banner" src="http://localhost:8000/assets/polity-guide/revision-1.svg" alt="Historical Development">
          </section>

          <section class="resource-section">
            <h4>1. Regulating Act, 1773</h4>
            <p>
              The first major parliamentary intervention in Company governance. It introduced central supervision and
              marked the beginning of constitutional control over the East India Company.
            </p>
            <ul>
              <li>Governor of Bengal became Governor-General of Bengal.</li>
              <li>Executive council created for governance decisions.</li>
              <li>Supreme Court established at Calcutta.</li>
            </ul>
          </section>

          <section class="resource-section">
            <h4>2. Pitt’s India Act, 1784</h4>
            <p>
              Established dual control system: Company for commerce, British Crown through Board of Control for
              political administration.
            </p>
            <ul>
              <li>Greater Crown oversight in Indian affairs.</li>
              <li>Strengthened central policy direction.</li>
              <li>Prepared ground for later centralization.</li>
            </ul>
          </section>

          <section class="resource-section">
            <h4>3. Charter Acts (1793, 1813, 1833, 1853)</h4>
            <p>
              Charter Acts progressively transformed Company rule from trade-centered entity to administrative authority.
            </p>
            <img class="resource-banner" src="http://localhost:8000/assets/local-gov/infographics.svg" alt="Charter Acts timeline">
            <ul>
              <li>1813: Company trade monopoly ended (except tea and China trade initially).</li>
              <li>1833: Governor-General of Bengal became Governor-General of India.</li>
              <li>1853: Legislative and executive functions began separating.</li>
            </ul>
          </section>

          <section class="resource-section">
            <h4>4. Government of India Act, 1858</h4>
            <p>
              After the Revolt of 1857, Company rule ended and power transferred directly to the British Crown.
            </p>
            <ul>
              <li>Secretary of State for India created.</li>
              <li>Viceroy became Crown representative in India.</li>
              <li>Start of formal Crown rule period.</li>
            </ul>
          </section>

          <section class="resource-section">
            <h4>5. Indian Councils Acts (1861, 1892, 1909)</h4>
            <p>
              These acts gradually expanded legislative councils and representation, though real power remained limited.
            </p>
            <ul>
              <li>1861: Legislative councils revived and expanded.</li>
              <li>1892: Indirect election elements introduced.</li>
              <li>1909 (Morley-Minto): Separate electorates introduced.</li>
            </ul>
          </section>

          <section class="resource-section">
            <h4>6. Government of India Act, 1919</h4>
            <p>
              Introduced dyarchy in provinces and expanded participation, but retained strong executive control at
              higher levels.
            </p>
            <ul>
              <li>Central and provincial subjects distinguished.</li>
              <li>Provincial dyarchy: transferred and reserved subjects.</li>
              <li>Bicameralism introduced at center.</li>
            </ul>
          </section>

          <section class="resource-section">
            <h4>7. Government of India Act, 1935</h4>
            <p>
              The most influential pre-independence constitutional framework; many administrative features influenced
              post-independence governance.
            </p>
            <img class="resource-banner" src="http://localhost:8000/assets/judgements/landmark-2.svg" alt="GOI Act 1935">
            <ul>
              <li>Provincial autonomy introduced.</li>
              <li>Federal scheme proposed (not fully implemented).</li>
              <li>Federal Court established.</li>
            </ul>
          </section>

          <section class="resource-section">
            <h4>8. Towards Independence (1940-1947)</h4>
            <ul>
              <li>August Offer (1940)</li>
              <li>Cripps Mission (1942)</li>
              <li>Cabinet Mission Plan (1946)</li>
              <li>Indian Independence Act (1947)</li>
            </ul>
            <p>
              These political-constitutional proposals eventually led to partition and formation of sovereign India.
            </p>
          </section>

          <section class="resource-section">
            <h4>9. Compact Revision Table</h4>
            <table style="width:100%;border-collapse:collapse;font-size:14px">
              <thead>
                <tr>
                  <th style="text-align:left;padding:8px;border:1px solid #d1d5db">Act / Phase</th>
                  <th style="text-align:left;padding:8px;border:1px solid #d1d5db">Core Constitutional Contribution</th>
                </tr>
              </thead>
              <tbody>
                <tr><td style="padding:8px;border:1px solid #d1d5db">1773</td><td style="padding:8px;border:1px solid #d1d5db">Parliamentary supervision begins</td></tr>
                <tr><td style="padding:8px;border:1px solid #d1d5db">1784</td><td style="padding:8px;border:1px solid #d1d5db">Dual control system</td></tr>
                <tr><td style="padding:8px;border:1px solid #d1d5db">1833</td><td style="padding:8px;border:1px solid #d1d5db">Administrative centralization</td></tr>
                <tr><td style="padding:8px;border:1px solid #d1d5db">1858</td><td style="padding:8px;border:1px solid #d1d5db">Crown rule starts</td></tr>
                <tr><td style="padding:8px;border:1px solid #d1d5db">1909</td><td style="padding:8px;border:1px solid #d1d5db">Separate electorates</td></tr>
                <tr><td style="padding:8px;border:1px solid #d1d5db">1919</td><td style="padding:8px;border:1px solid #d1d5db">Dyarchy in provinces</td></tr>
                <tr><td style="padding:8px;border:1px solid #d1d5db">1935</td><td style="padding:8px;border:1px solid #d1d5db">Provincial autonomy + federal blueprint</td></tr>
                <tr><td style="padding:8px;border:1px solid #d1d5db">1947</td><td style="padding:8px;border:1px solid #d1d5db">Sovereign transfer of power</td></tr>
              </tbody>
            </table>
          </section>

          <section class="resource-section">
            <h4>10. PYQ Focus and Mains Framing</h4>
            <ul>
              <li>Prelims: Act-year-feature matching questions.</li>
              <li>Mains: Evolution from colonial governance to democratic constitutionalism.</li>
              <li>Compare 1919 vs 1935 frequently for analytical answers.</li>
            </ul>
          </section>
        </article>
        """.strip()

    if title == "Laxmikanth Summary: Making of the Constitution":
        return """
        <article class="xml-article">
          <section class="resource-section">
            <h4>Laxmikanth Summary: Making of the Constitution</h4>
            <p>
              Full preparation page with chapter notes, timeline memory aids, committee matrix, quick quiz checks,
              and exam-oriented revision flow. This is designed to feel like a live study session.
            </p>
            <img class="resource-banner" src="http://localhost:8000/assets/judgements/landmark-4.svg" alt="Making of the Constitution">
          </section>

          <section class="resource-section">
            <h4>Table of Contents</h4>
            <ul>
              <li>Making of the Constitution: Idea and demand</li>
              <li>Constituent Assembly: composition and elections</li>
              <li>Working of the Assembly</li>
              <li>Committees of the Constituent Assembly</li>
              <li>Enforcement and commencement</li>
              <li>Criticism and evaluation</li>
            </ul>
          </section>

          <section class="resource-section">
            <h4>1. Making of the Constitution: Origin of the Idea</h4>
            <ul>
              <li>The idea of a Constituent Assembly gained momentum in the 1930s.</li>
              <li>National leadership demanded an Indian-made Constitution for a free India.</li>
              <li>Constitutional framing finally moved forward through the Cabinet Mission framework.</li>
            </ul>
            <p>
              In exam terms, remember the sequence: ideological demand -> political negotiation -> institutional setup.
            </p>
          </section>

          <section class="resource-section">
            <h4>2. Constituent Assembly: Composition and Election Method</h4>
            <p>
              The Constituent Assembly had representation from provinces and princely states, with indirect election
              for provincial seats and nomination-based participation from princely states.
            </p>
            <img class="resource-banner" src="http://localhost:8000/assets/polity-guide/revision-2.svg" alt="Constituent Assembly composition">
            <ul>
              <li>Original strength often remembered as 389 (pre-partition context).</li>
              <li>Provincial seats and state seats followed population-linked allocation principles.</li>
              <li>Partition changed the effective total and composition.</li>
            </ul>
          </section>

          <section class="resource-section">
            <h4>3. Working of the Constituent Assembly</h4>
            <ul>
              <li>First meeting: 9 December 1946.</li>
              <li>Temporary presiding arrangement followed by permanent president election.</li>
              <li>Objective Resolution laid ideological foundation for constitutional vision.</li>
              <li>Debates, amendments, and committee reports shaped the final draft.</li>
            </ul>
            <p>
              For prelims, keep dates crisp. For mains, focus on inclusive deliberation and constitutional philosophy.
            </p>
          </section>

          <section class="resource-section">
            <h4>4. Committees of the Constituent Assembly</h4>
            <p>
              Committee system was central to drafting quality. The Drafting Committee synthesized recommendations from
              multiple thematic committees into constitutional text.
            </p>
            <table style="width:100%;border-collapse:collapse;font-size:14px">
              <thead>
                <tr>
                  <th style="text-align:left;padding:8px;border:1px solid #d1d5db">Committee</th>
                  <th style="text-align:left;padding:8px;border:1px solid #d1d5db">Key Role</th>
                </tr>
              </thead>
              <tbody>
                <tr><td style="padding:8px;border:1px solid #d1d5db">Drafting Committee</td><td style="padding:8px;border:1px solid #d1d5db">Final text preparation and legal structuring</td></tr>
                <tr><td style="padding:8px;border:1px solid #d1d5db">Union Powers Committee</td><td style="padding:8px;border:1px solid #d1d5db">Distribution of central powers</td></tr>
                <tr><td style="padding:8px;border:1px solid #d1d5db">Union Constitution Committee</td><td style="padding:8px;border:1px solid #d1d5db">Framework of union governance</td></tr>
                <tr><td style="padding:8px;border:1px solid #d1d5db">Advisory Committee</td><td style="padding:8px;border:1px solid #d1d5db">Rights, minorities and safeguards</td></tr>
              </tbody>
            </table>
          </section>

          <section class="resource-section">
            <h4>5. Enactment and Enforcement</h4>
            <ul>
              <li>Draft discussed through readings and detailed clause scrutiny.</li>
              <li>Constitution adopted on 26 November 1949.</li>
              <li>Constitution came into force on 26 January 1950.</li>
            </ul>
            <img class="resource-banner" src="http://localhost:8000/assets/judgements/landmark-1.svg" alt="Enactment timeline">
          </section>

          <section class="resource-section">
            <h4>6. Criticism and Evaluation</h4>
            <p>
              Common criticisms include limited franchise context and indirect representation at that time. Yet, the
              Assembly is also recognized for depth of debate, accommodation of diversity, and institutional foresight.
            </p>
            <ul>
              <li>Not fully based on universal adult participation in original electoral setup.</li>
              <li>Still included broad ideological and social representation for its time.</li>
              <li>Produced a durable framework balancing rights, governance, and social change.</li>
            </ul>
          </section>

          <section class="resource-section">
            <h4>7. Quick Quiz Check (Live Practice)</h4>
            <div style="padding:12px;border:1px solid #e5e7eb;border-radius:10px;margin-bottom:10px">
              <p style="font-weight:600;margin-bottom:6px">Q1. Which sequence is correct?</p>
              <ul>
                <li>A. Enforcement -> Adoption -> First Meeting</li>
                <li>B. First Meeting -> Adoption -> Enforcement</li>
                <li>C. Adoption -> First Meeting -> Enforcement</li>
                <li>D. None of the above</li>
              </ul>
            </div>
            <div style="padding:12px;border:1px solid #e5e7eb;border-radius:10px">
              <p style="font-weight:600;margin-bottom:6px">Q2. For prelims, most tested area is:</p>
              <ul>
                <li>A. Poetry in debates</li>
                <li>B. Date-event and committee-chairperson mapping</li>
                <li>C. Only personalities</li>
                <li>D. Only chronology without institutions</li>
              </ul>
            </div>
          </section>

          <section class="resource-section">
            <h4>8. Final Revision Sheet</h4>
            <ul>
              <li>First meeting: 9 Dec 1946</li>
              <li>Drafting Committee: 29 Aug 1947</li>
              <li>Adoption: 26 Nov 1949</li>
              <li>Commencement: 26 Jan 1950</li>
              <li>Remember: adoption date is not same as commencement date</li>
            </ul>
          </section>
        </article>
        """.strip()

    resource_type = (resource.get("resource_type") or "document").lower()
    summary = resource.get("summary") or "Topic summary"
    meta_text = resource.get("meta_text") or "Study material"
    content_text = resource.get("content_text") or (
        f'This resource gives a structured preparation path for "{title}" with concept clarity, revision points, and exam focus.'
    )
    image_url = resource.get("thumbnail_url") or "http://localhost:8000/assets/local-gov/cheat-sheet.svg"

    study_flow_block = """
      <section class="resource-section">
        <h4>Study Flow (Live Prep Mode)</h4>
        <ul>
          <li>Step 1: Read the concept note end-to-end once.</li>
          <li>Step 2: Mark high-yield facts and constitutional keywords.</li>
          <li>Step 3: Attempt a quick MCQ check.</li>
          <li>Step 4: Revise with one-page pointers and return to PYQs.</li>
        </ul>
      </section>
    """

    if resource_type == "video":
        mode_block = """
          <section class="resource-section">
            <h4>Video Learning Plan</h4>
            <ul>
              <li>Watch once at normal speed for concept understanding.</li>
              <li>Rewatch key timestamps and build short notes.</li>
              <li>Convert notes into 5 bullet revision points.</li>
            </ul>
          </section>
        """
    elif resource_type == "quiz":
        mode_block = """
          <section class="resource-section">
            <h4>Quiz Attempt Strategy</h4>
            <ul>
              <li>First pass: answer with elimination method.</li>
              <li>Second pass: review wrong answers with reason tags.</li>
              <li>Third pass: revise weak subtopics only.</li>
            </ul>
          </section>
        """
    elif resource_type == "audio":
        mode_block = """
          <section class="resource-section">
            <h4>Audio Revision Strategy</h4>
            <ul>
              <li>Listen once for flow and overall narrative.</li>
              <li>Replay difficult segments and note key terms.</li>
              <li>Use notes for fast pre-exam recap.</li>
            </ul>
          </section>
        """
    elif resource_type == "flashcard":
        mode_block = """
          <section class="resource-section">
            <h4>Flashcard Drill Plan</h4>
            <ul>
              <li>Round 1: complete all cards for recall exposure.</li>
              <li>Round 2: separate weak cards and repeat.</li>
              <li>Round 3: convert weak cards into one-line notes.</li>
            </ul>
          </section>
        """
    else:
        mode_block = """
          <section class="resource-section">
            <h4>Document Reading Strategy</h4>
            <ul>
              <li>First read for structure and sequence.</li>
              <li>Second read for facts, articles, dates, committees.</li>
              <li>Third read for exam framing and PYQ links.</li>
            </ul>
          </section>
        """

    historical_block = ""
    if "historical" in title.lower() or "development" in title.lower():
        historical_block = """
          <section class="resource-section">
            <h4>Historical Timeline Focus</h4>
            <table style="width:100%;border-collapse:collapse;font-size:14px">
              <thead>
                <tr>
                  <th style="text-align:left;padding:8px;border:1px solid #d1d5db">Phase</th>
                  <th style="text-align:left;padding:8px;border:1px solid #d1d5db">What to Remember</th>
                </tr>
              </thead>
              <tbody>
                <tr><td style="padding:8px;border:1px solid #d1d5db">Company Rule</td><td style="padding:8px;border:1px solid #d1d5db">Regulating Act, Pitt's Act, Charter Acts</td></tr>
                <tr><td style="padding:8px;border:1px solid #d1d5db">Crown Rule</td><td style="padding:8px;border:1px solid #d1d5db">1858 transfer of power, councils reforms</td></tr>
                <tr><td style="padding:8px;border:1px solid #d1d5db">Late Colonial</td><td style="padding:8px;border:1px solid #d1d5db">1919, 1935 and constitutional evolution</td></tr>
                <tr><td style="padding:8px;border:1px solid #d1d5db">Transition</td><td style="padding:8px;border:1px solid #d1d5db">1946 Assembly to 1950 commencement</td></tr>
              </tbody>
            </table>
          </section>
        """

    return f"""
    <article class="xml-article">
      <section class="resource-section">
        <h4>{title}</h4>
        <p>{summary} · {meta_text}</p>
        <p>{content_text}</p>
        <img class="resource-banner" src="{image_url}" alt="{title}">
      </section>
      {study_flow_block}
      {mode_block}
      {historical_block}
      <section class="resource-section">
        <h4>Quick Self-Check</h4>
        <div style="padding:12px;border:1px solid #e5e7eb;border-radius:10px;margin-bottom:10px">
          <p style="font-weight:600;margin-bottom:6px">Q1. What is the most testable theme in this topic?</p>
          <ul><li>A. Pure narration</li><li>B. Concept + fact + application</li><li>C. Only current affairs</li><li>D. None</li></ul>
        </div>
        <div style="padding:12px;border:1px solid #e5e7eb;border-radius:10px">
          <p style="font-weight:600;margin-bottom:6px">Q2. Best revision order?</p>
          <ul><li>A. Skip notes</li><li>B. Notes -> MCQ -> PYQ</li><li>C. PYQ only</li><li>D. One read and stop</li></ul>
        </div>
      </section>
      <section class="resource-section">
        <h4>Exam Action Checklist</h4>
        <ul>
          <li>Mark key terms and constitutional/legal anchors.</li>
          <li>Revise this page once in 24 hours.</li>
          <li>Attempt one topic test and one PYQ set.</li>
          <li>Write 5-line mains-ready summary.</li>
        </ul>
      </section>
    </article>
    """.strip()


def build_aside_html(resource: dict[str, Any]) -> str:
    return (
        "<div class=\"resource-sidecard\"><h5>Resource Info</h5>"
        f"<p>{resource.get('summary') or 'Study material'}</p>"
        f"<p style=\"margin-top:8px\">{resource.get('meta_text') or 'Exam preparation content'}</p></div>"
        "<div class=\"resource-sidecard\"><h5>How To Use</h5>"
        "<ul><li>Read complete timeline once.</li><li>Revise table + checklist.</li><li>Solve MCQs and PYQs.</li></ul></div>"
        "<div class=\"resource-sidecard\"><h5>Target</h5>"
        "<p>Finish this page in one focused session and revise again before prelims practice.</p></div>"
    )


def build_sections(resource: dict[str, Any]) -> list[dict[str, Any]]:
    title = resource.get("title") or ""
    if title == "Laxmikanth Summary: Making of the Constitution":
        return [
            {
                "heading": "Overview",
                "body": "This study note explains how the Indian Constitution was framed and why the Constituent Assembly is important.",
                "image_url": resource.get("thumbnail_url"),
                "bullets": [
                    "Cabinet Mission Plan laid the foundation.",
                    "Assembly included jurists and political leaders.",
                    "Drafting and debates were iterative.",
                ],
            }
        ]
    return [
        {
            "heading": "Overview",
            "body": resource.get("content_text")
            or f"This resource covers the core preparation angle for \"{title}\" with exam-oriented framing.",
            "image_url": resource.get("thumbnail_url"),
            "bullets": [
                f"Primary focus: {resource.get('summary') or 'Topic understanding'}",
                f"Study metadata: {resource.get('meta_text') or 'Structured revision'}",
            ],
        }
    ]
