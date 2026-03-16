"""
Script to create GitHub milestones, labels, and issues for the NEW_AI project.
Run via GitHub Actions or locally with a GITHUB_TOKEN that has repo write access.

Usage:
    GITHUB_TOKEN=<token> python3 scripts/create_project_issues.py
"""

import os
import sys
import time
import urllib.request
import urllib.error
import json

OWNER = os.environ.get("GITHUB_REPOSITORY_OWNER", "HuynhHa17")
REPO_FULL = os.environ.get("GITHUB_REPOSITORY", "HuynhHa17/NEW_AI")
REPO = REPO_FULL.split("/")[-1]
TOKEN = os.environ.get("GITHUB_TOKEN", "")

if not TOKEN:
    print("ERROR: GITHUB_TOKEN environment variable is not set.")
    sys.exit(1)

BASE_URL = f"https://api.github.com/repos/{OWNER}/{REPO}"

HEADERS = {
    "Authorization": f"token {TOKEN}",
    "Accept": "application/vnd.github.v3+json",
    "Content-Type": "application/json",
}


def api_request(method, url, data=None):
    body = json.dumps(data).encode("utf-8") if data else None
    req = urllib.request.Request(url, data=body, headers=HEADERS, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))


# ---- Milestones ----

SPRINTS = [f"SPRINT-{i}" for i in range(1, 9)]


def create_milestones():
    print("=== Creating Milestones ===")
    milestone_ids = {}

    # Get existing milestones
    status, existing = api_request("GET", f"{BASE_URL}/milestones?state=all&per_page=100")
    if status == 200:
        for m in existing:
            milestone_ids[m["title"]] = m["number"]

    for sprint in SPRINTS:
        if sprint in milestone_ids:
            print(f"  Already exists: {sprint} (#{milestone_ids[sprint]})")
            continue
        status, resp = api_request("POST", f"{BASE_URL}/milestones", {"title": sprint})
        if status == 201:
            milestone_ids[sprint] = resp["number"]
            print(f"  Created: {sprint} (#{resp['number']})")
        else:
            print(f"  ERROR creating {sprint}: {status} {resp}")
        time.sleep(0.3)

    return milestone_ids


# ---- Labels ----

LABEL_COLORS = {
    "backend": "0075ca",
    "devops": "e4e669",
    "database": "d73a4a",
    "auth": "a2eeef",
    "news": "008672",
    "crawler": "e99695",
    "pipeline": "f9d0c4",
    "ai": "7057ff",
    "feature": "84b6eb",
    "realtime": "0e8a16",
    "security": "b60205",
    "release": "cfd3d7",
}


def create_labels():
    print("\n=== Creating Labels ===")

    # Get existing labels
    status, existing = api_request("GET", f"{BASE_URL}/labels?per_page=100")
    existing_names = set()
    if status == 200:
        existing_names = {lbl["name"] for lbl in existing}

    for label, color in LABEL_COLORS.items():
        if label in existing_names:
            print(f"  Already exists: {label}")
            continue
        status, resp = api_request("POST", f"{BASE_URL}/labels", {"name": label, "color": color})
        if status == 201:
            print(f"  Created: {label}")
        else:
            print(f"  ERROR creating label {label}: {status} {resp}")
        time.sleep(0.2)


# ---- Issues ----

ISSUES = [
    # SPRINT-1
    ("Setup FastAPI Project", "Khởi tạo project backend FastAPI và cấu trúc thư mục app/api/services/models/database. Kiến thức: FastAPI basics, Python virtual environment", "backend", "SPRINT-1"),
    ("Setup Docker Compose", "Tạo docker-compose cho backend postgres redis qdrant. Kiến thức: Docker và containerization", "devops", "SPRINT-1"),
    ("Setup PostgreSQL", "Kết nối FastAPI với PostgreSQL. Kiến thức: PostgreSQL connection và pooling", "database", "SPRINT-1"),
    ("Setup SQLAlchemy", "Cài ORM SQLAlchemy và tạo BaseModel. Kiến thức: ORM concept", "backend", "SPRINT-1"),
    ("Setup Alembic Migration", "Thiết lập migration database. Kiến thức: Alembic và migration workflow", "database", "SPRINT-1"),
    ("Logging System", "Thiết lập logging cho backend. Kiến thức: Python logging", "backend", "SPRINT-1"),
    ("Config System", "Tạo file settings và .env config. Kiến thức: environment variables", "backend", "SPRINT-1"),
    ("API Router Structure", "Tổ chức router auth news ai watchlist. Kiến thức: FastAPI routing", "backend", "SPRINT-1"),
    ("Error Middleware", "Tạo middleware xử lý lỗi API. Kiến thức: middleware pattern", "backend", "SPRINT-1"),
    ("Health Check Endpoint", "Tạo endpoint GET /health cho monitoring", "backend", "SPRINT-1"),
    # SPRINT-2
    ("Create User Model", "Thiết kế bảng users gồm email password role plan. Kiến thức: relational database design", "auth", "SPRINT-2"),
    ("Password Hashing", "Hash password bằng bcrypt. Kiến thức: password security", "auth", "SPRINT-2"),
    ("Register API", "POST /auth/register cho user đăng ký. Kiến thức: input validation", "auth", "SPRINT-2"),
    ("Login API", "POST /auth/login tạo access token. Kiến thức: authentication flow", "auth", "SPRINT-2"),
    ("JWT Authentication", "Triển khai JWT token. Kiến thức: JWT security", "auth", "SPRINT-2"),
    ("Auth Middleware", "Bảo vệ API bằng middleware auth", "auth", "SPRINT-2"),
    ("Current User API", "GET /auth/me trả thông tin user", "auth", "SPRINT-2"),
    ("Refresh Token", "Tạo refresh token logic", "auth", "SPRINT-2"),
    ("Logout System", "Invalidate token khi logout", "auth", "SPRINT-2"),
    ("Rate Limiting", "Giới hạn request bằng Redis", "security", "SPRINT-2"),
    # SPRINT-3
    ("News Model", "Tạo bảng news gồm title content source published_at", "news", "SPRINT-3"),
    ("News Service Layer", "Tạo service xử lý logic news", "news", "SPRINT-3"),
    ("News List API", "GET /news trả danh sách bài báo", "news", "SPRINT-3"),
    ("News Detail API", "GET /news/{slug} chi tiết bài báo", "news", "SPRINT-3"),
    ("Search News API", "GET /news/search tìm kiếm bài báo", "news", "SPRINT-3"),
    ("News Crawler", "Crawler tin tức từ vnexpress cafef cointelegraph. Kiến thức: web scraping", "crawler", "SPRINT-3"),
    ("HTML Parsing", "Parse HTML bằng BeautifulSoup", "crawler", "SPRINT-3"),
    ("Crawler Scheduler", "Cron job crawl tin định kỳ", "crawler", "SPRINT-3"),
    ("News Cleaning Pipeline", "Clean HTML và text processing", "pipeline", "SPRINT-3"),
    ("News Deduplication", "Loại bỏ tin trùng bằng hash", "pipeline", "SPRINT-3"),
    # SPRINT-4
    ("AI Service Structure", "Tạo module ai summarizer sentiment entity", "ai", "SPRINT-4"),
    ("AI Summary", "AI tóm tắt bài báo. Kiến thức: prompt engineering", "ai", "SPRINT-4"),
    ("Sentiment Analysis", "Phân tích sentiment tài chính bằng FinBERT", "ai", "SPRINT-4"),
    ("Entity Extraction", "Extract company coin sector từ text", "ai", "SPRINT-4"),
    ("AI Pipeline Workflow", "News → AI pipeline processing", "ai", "SPRINT-4"),
    ("Store AI Results", "Lưu summary sentiment entities", "ai", "SPRINT-4"),
    ("AI Queue Worker", "Background worker xử lý AI", "ai", "SPRINT-4"),
    ("AI Logs", "Log AI processing", "ai", "SPRINT-4"),
    ("AI Cache", "Cache kết quả AI bằng Redis", "ai", "SPRINT-4"),
    ("AI Monitoring", "Theo dõi usage AI", "ai", "SPRINT-4"),
    # SPRINT-5
    ("Setup Vector DB", "Cài Qdrant vector database", "ai", "SPRINT-5"),
    ("Generate Embeddings", "Tạo embeddings từ news", "ai", "SPRINT-5"),
    ("Store News Vectors", "Lưu vectors vào Qdrant", "ai", "SPRINT-5"),
    ("Semantic Search API", "API semantic search", "ai", "SPRINT-5"),
    ("RAG System", "Xây dựng RAG retrieval system", "ai", "SPRINT-5"),
    ("Context Builder", "Build context cho LLM", "ai", "SPRINT-5"),
    ("Prompt Template", "Thiết kế prompt template", "ai", "SPRINT-5"),
    ("Query Pipeline", "User query → RAG pipeline", "ai", "SPRINT-5"),
    ("RAG Testing", "Test chất lượng search", "ai", "SPRINT-5"),
    ("Optimize RAG", "Optimize retrieval quality", "ai", "SPRINT-5"),
    # SPRINT-6
    ("Watchlist Model", "Tạo bảng watchlist user_id symbol type", "feature", "SPRINT-6"),
    ("Add Watchlist API", "POST /watchlist", "feature", "SPRINT-6"),
    ("List Watchlist API", "GET /watchlist", "feature", "SPRINT-6"),
    ("Remove Watchlist", "Delete symbol khỏi watchlist", "feature", "SPRINT-6"),
    ("Watchlist News Matching", "Match news với watchlist", "feature", "SPRINT-6"),
    ("Alert Model", "Tạo bảng alerts", "feature", "SPRINT-6"),
    ("Alert Generator", "Sinh alert khi có tin mới", "feature", "SPRINT-6"),
    ("Alert API", "GET /alerts", "feature", "SPRINT-6"),
    ("Mark Alert Read", "Đánh dấu alert đã đọc", "feature", "SPRINT-6"),
    ("Alert History", "Lưu lịch sử alert", "feature", "SPRINT-6"),
    # SPRINT-7
    ("WebSocket Server", "Endpoint websocket /ws", "realtime", "SPRINT-7"),
    ("WebSocket Auth", "Xác thực websocket bằng token", "realtime", "SPRINT-7"),
    ("Connection Manager", "Quản lý client connections", "realtime", "SPRINT-7"),
    ("Alert Channel", "Push alert realtime", "realtime", "SPRINT-7"),
    ("Market Update Channel", "Push market data realtime", "realtime", "SPRINT-7"),
    ("Redis PubSub", "Redis pubsub cho event realtime", "realtime", "SPRINT-7"),
    ("Event Bus", "Event-driven architecture", "realtime", "SPRINT-7"),
    ("WebSocket Testing", "Test realtime websocket", "realtime", "SPRINT-7"),
    ("Reconnect Logic", "Client reconnect logic", "realtime", "SPRINT-7"),
    ("Load Handling", "Handle multiple clients", "realtime", "SPRINT-7"),
    # SPRINT-8
    ("AI Chat Endpoint", "POST /ai/chat", "ai", "SPRINT-8"),
    ("RAG Chat Pipeline", "Chat AI dùng RAG", "ai", "SPRINT-8"),
    ("Market Analysis Engine", "Phân tích sentiment thị trường", "ai", "SPRINT-8"),
    ("Risk Scoring", "Tính risk score", "ai", "SPRINT-8"),
    ("Portfolio Analysis", "Phân tích watchlist user", "ai", "SPRINT-8"),
    ("Trend Detection", "Detect market trend", "ai", "SPRINT-8"),
    ("Daily Market Briefing", "Generate daily report", "ai", "SPRINT-8"),
    ("Finance Explain AI", "AI giải thích thuật ngữ tài chính", "ai", "SPRINT-8"),
    ("AI Recommendations", "AI gợi ý insight", "ai", "SPRINT-8"),
    ("Final Integration", "Kết nối toàn bộ hệ thống", "release", "SPRINT-8"),
]


def create_issues(milestone_ids):
    print(f"\n=== Creating {len(ISSUES)} Issues ===")

    # Get existing issue titles to avoid duplicates
    status, existing = api_request("GET", f"{BASE_URL}/issues?state=all&per_page=100")
    existing_titles = set()
    if status == 200:
        existing_titles = {issue["title"] for issue in existing}

    created = 0
    skipped = 0
    failed = 0

    for title, body, label, sprint in ISSUES:
        if title in existing_titles:
            print(f"  Skipped (exists): {title}")
            skipped += 1
            continue

        milestone_num = milestone_ids.get(sprint)
        payload = {
            "title": title,
            "body": body,
            "labels": [label],
        }
        if milestone_num:
            payload["milestone"] = milestone_num

        status, resp = api_request("POST", f"{BASE_URL}/issues", payload)
        if status == 201:
            print(f"  Created #{resp['number']}: {title} [{label}] ({sprint})")
            created += 1
        else:
            print(f"  ERROR: {title}: {status} {resp}")
            failed += 1
        time.sleep(0.5)

    print(f"\n=== Summary ===")
    print(f"  Created: {created}, Skipped: {skipped}, Failed: {failed}")
    return failed == 0


def main():
    milestone_ids = create_milestones()
    create_labels()
    success = create_issues(milestone_ids)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
