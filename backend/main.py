import os
import smtplib
from email.message import EmailMessage
from pathlib import Path
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, EmailStr
from database import get_connection, init_db

app = FastAPI(title="Shahriar Portfolio API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent.parent

# Environment variables (set these locally or in Render dashboard)
ADMIN_KEY = os.getenv("ADMIN_KEY", "shahriar-secret-2026")
SMTP_EMAIL = os.getenv("SMTP_EMAIL", "shahriarshihab701@gmail.com")
SMTP_APP_PASSWORD = os.getenv("SMTP_APP_PASSWORD", "")  # 16-char Google App Password


@app.on_event("startup")
def startup():
    init_db()


# --- Pydantic Models ---
class ContactForm(BaseModel):
    name: str
    phone: str
    email: EmailStr
    subject: str
    message: str


class ProjectCreate(BaseModel):
    title: str
    description: str
    image_url: str
    tech_stack: str
    github_url: str
    live_url: str = "#"


# --- Background Email Helper ---
def send_email_notification(form: ContactForm):
    if not SMTP_APP_PASSWORD:
        print("SMTP_APP_PASSWORD not set; skipping email notification.")
        return

    msg = EmailMessage()
    msg["Subject"] = f"Portfolio Contact: {form.subject}"
    msg["From"] = SMTP_EMAIL
    msg["To"] = SMTP_EMAIL
    msg["Reply-To"] = form.email
    msg.set_content(
        f"New message from your portfolio website:\n\n"
        f"Name:    {form.name}\n"
        f"Email:   {form.email}\n"
        f"Phone:   {form.phone}\n"
        f"Subject: {form.subject}\n\n"
        f"Message:\n{form.message}\n"
    )

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(SMTP_EMAIL, SMTP_APP_PASSWORD)
            smtp.send_message(msg)
        print("Email notification sent successfully.")
    except Exception as e:
        print(f"Failed to send email: {e}")


# --- Public & Admin API Endpoints ---
@app.get("/api/projects")
def get_projects():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM projects ORDER BY id DESC").fetchall()
    conn.close()
    return [
        {
            "id": r["id"],
            "title": r["title"],
            "description": r["description"],
            "image_url": r["image_url"],
            "tech_stack": r["tech_stack"].split(","),
            "github_url": r["github_url"],
            "live_url": r["live_url"],
        }
        for r in rows
    ]


@app.post("/api/projects")
def add_project(project: ProjectCreate, admin_key: str):
    if admin_key != ADMIN_KEY:
        raise HTTPException(status_code=401, detail="Invalid admin key")
    conn = get_connection()
    conn.execute(
        """INSERT INTO projects (title, description, image_url, tech_stack, github_url, live_url)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            project.title,
            project.description,
            project.image_url,
            project.tech_stack,
            project.github_url,
            project.live_url,
        ),
    )
    conn.commit()
    conn.close()
    return {"status": "Project added"}


@app.delete("/api/projects/{project_id}")
def delete_project(project_id: int, admin_key: str):
    if admin_key != ADMIN_KEY:
        raise HTTPException(status_code=401, detail="Invalid admin key")
    conn = get_connection()
    conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
    conn.commit()
    conn.close()
    return {"status": f"Project {project_id} deleted"}


@app.get("/api/blogs")
def get_blogs():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM blogs ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.post("/api/contact")
def submit_contact(form: ContactForm, background_tasks: BackgroundTasks):
    conn = get_connection()
    conn.execute(
        """INSERT INTO messages (name, phone, email, subject, message)
           VALUES (?, ?, ?, ?, ?)""",
        (form.name, form.phone, form.email, form.subject, form.message),
    )
    conn.commit()
    conn.close()

    background_tasks.add_task(send_email_notification, form)
    return {"status": "success", "message": "Thank you! Your message has been received."}


# --- Admin Endpoints: View & Delete Messages ---
@app.get("/api/admin/messages")
def view_messages(admin_key: str):
    if admin_key != ADMIN_KEY:
        raise HTTPException(status_code=401, detail="Invalid admin key")
    conn = get_connection()
    rows = conn.execute("SELECT * FROM messages ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.delete("/api/admin/messages/{message_id}")
def delete_message(message_id: int, admin_key: str):
    if admin_key != ADMIN_KEY:
        raise HTTPException(status_code=401, detail="Invalid admin key")
    conn = get_connection()
    conn.execute("DELETE FROM messages WHERE id = ?", (message_id,))
    conn.commit()
    conn.close()
    return {"status": f"Message {message_id} deleted"}


# --- Serve Static Frontend ---
app.mount("/assets", StaticFiles(directory=BASE_DIR / "assets"), name="assets")
app.mount("/css", StaticFiles(directory=BASE_DIR / "css"), name="css")
app.mount("/js", StaticFiles(directory=BASE_DIR / "js"), name="js")


@app.get("/")
def serve_home():
    return FileResponse(BASE_DIR / "index.html")