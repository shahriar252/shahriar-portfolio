import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "portfolio.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            image_url TEXT NOT NULL,
            tech_stack TEXT NOT NULL,
            github_url TEXT NOT NULL,
            live_url TEXT DEFAULT '#'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS blogs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            summary TEXT NOT NULL,
            published_date TEXT NOT NULL,
            read_url TEXT DEFAULT '#'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT NOT NULL,
            subject TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Auto-seed initial projects if table is empty
    cursor.execute("SELECT COUNT(*) FROM projects")
    if cursor.fetchone()[0] == 0:
        projects = [
            (
                "Pizza Sales Analysis",
                "Analyzed pizza sales data to understand revenue performance, customer ordering patterns, and product-level trends.",
                "assets/images/pizza-dashboard.png",
                "SQL,Power BI,Data Analysis",
                "https://github.com/shahriar252/Sales-Analysis-of-Supper-Store-.git",
                "#"
            ),
            (
                "Starbucks Daily Sales Analysis",
                "Analyzed daily sales data to identify hourly sales trends, popular products, customer demographics, and payment preferences.",
                "assets/images/starbucks-dashboard.png",
                "Power BI,Excel,Data Visualization",
                "https://github.com/shahriar252/Starbucks-Daily-Sales-Analysis.git",
                "#"
            )
        ]
        cursor.executemany("""
            INSERT INTO projects (title, description, image_url, tech_stack, github_url, live_url)
            VALUES (?, ?, ?, ?, ?, ?)
        """, projects)

    conn.commit()
    conn.close()