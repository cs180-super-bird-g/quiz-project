
import sqlite3
import time
import json
from pathlib import Path


def seed_database():

    # Database location
    db_dir = Path(__file__).resolve().parent.parent / "db"
    db_dir.mkdir(parents=True, exist_ok=True)
    db_path = db_dir / "db.sqlite"

    print(f"Seeding database at: {db_path}")

    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()

        cursor.execute("PRAGMA foreign_keys = ON;")

        # Create Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Users (
                UserId INTEGER PRIMARY KEY AUTOINCREMENT,
                Username TEXT NOT NULL
            );
        """)

        # Create Quizes table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Quizes (
                QuizId INTEGER PRIMARY KEY AUTOINCREMENT,
                Title TEXT NOT NULL,
                Description TEXT NOT NULL DEFAULT '',
                OwnerId INTEGER NOT NULL REFERENCES Users(UserId)
                    ON DELETE RESTRICT,
                TimeCreated INTEGER NOT NULL,
                TimeUpdated INTEGER NOT NULL,
                Visibility INTEGER NOT NULL DEFAULT 0
                    CHECK (Visibility IN (0, 1, 2)),
                Views INTEGER NOT NULL DEFAULT 0,
                PracticePlays INTEGER NOT NULL DEFAULT 0,
                QuizData TEXT NOT NULL DEFAULT '{"questions": []}'
            );
        """)

        # Create tag_map table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tag_map (
                tag TEXT NOT NULL,
                quiz_id INTEGER NOT NULL REFERENCES Quizes(QuizId)
                    ON DELETE CASCADE,
                PRIMARY KEY (tag, quiz_id)
            );
        """)

        # Insert test user
        cursor.execute("""
            INSERT OR IGNORE INTO Users (UserId, Username)
            VALUES (1, 'TestCreator');
        """)

        # Sample quiz data
        sample_quiz_data = {
            "questions": [
                {
                    "question": "What is HTML used for?",
                    "answers": [
                        "Creating web page structure",
                        "Managing databases",
                        "Styling web pages",
                        "Programming servers"
                    ]
                },
                {
                    "question": "What does CSS stand for?",
                    "answers": [
                        "Computer Style Sheets",
                        "Cascading Style Sheets",
                        "Creative Style System",
                        "Colorful Style Sheets"
                    ]
                }
            ]
        }

        current_time = int(time.time())

        # Remove previous copy of this test quiz
        cursor.execute("""
            DELETE FROM Quizes
            WHERE Title = ?
        """, ("Web Development Basics",))

        # Insert test quiz
        cursor.execute("""
            INSERT INTO Quizes (
                Title,
                Description,
                OwnerId,
                TimeCreated,
                TimeUpdated,
                Visibility,
                Views,
                PracticePlays,
                QuizData
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            "Web Development Basics",
            "A quick starter quiz to test your frontend knowledge.",
            1,
            current_time,
            current_time,
            0,
            0,
            0,
            json.dumps(sample_quiz_data)
        ))

        quiz_id = cursor.lastrowid

        conn.commit()

        print("Database successfully seeded!")
        print(f"Test Quiz ID: {quiz_id}")
        print(f"Database: {db_path}")


if __name__ == "__main__":
    seed_database()
