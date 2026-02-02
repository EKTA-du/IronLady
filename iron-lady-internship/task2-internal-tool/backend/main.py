from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import sqlite3
import uuid

app = FastAPI(title="Iron Lady Mentor Management System")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database setup
def get_db():
    conn = sqlite3.connect('mentors.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS mentors (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            expertise TEXT NOT NULL,
            experience_years INTEGER,
            availability TEXT,
            status TEXT DEFAULT 'active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS mentorship_sessions (
            id TEXT PRIMARY KEY,
            mentor_id TEXT,
            mentee_name TEXT NOT NULL,
            mentee_email TEXT NOT NULL,
            session_date TIMESTAMP NOT NULL,
            duration_hours INTEGER,
            topic TEXT,
            status TEXT DEFAULT 'scheduled',
            notes TEXT,
            FOREIGN KEY (mentor_id) REFERENCES mentors (id)
        )
    ''')
    conn.commit()

# Models
class MentorCreate(BaseModel):
    name: str
    email: str
    expertise: str
    experience_years: int
    availability: str

class MentorResponse(MentorCreate):
    id: str
    status: str
    created_at: str

class MentorshipSessionCreate(BaseModel):
    mentor_id: str
    mentee_name: str
    mentee_email: str
    session_date: str
    duration_hours: int
    topic: str

class MentorshipSessionResponse(MentorshipSessionCreate):
    id: str
    status: str
    notes: Optional[str] = None

# Initialize database
init_db()

# CRUD Endpoints
@app.post("/mentors/", response_model=MentorResponse)
def create_mentor(mentor: MentorCreate):
    conn = get_db()
    cursor = conn.cursor()
    
    mentor_id = str(uuid.uuid4())
    
    cursor.execute('''
        INSERT INTO mentors (id, name, email, expertise, experience_years, availability)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (mentor_id, mentor.name, mentor.email, mentor.expertise, 
          mentor.experience_years, mentor.availability))
    
    conn.commit()
    
    # Return created mentor
    cursor.execute('SELECT * FROM mentors WHERE id = ?', (mentor_id,))
    created_mentor = cursor.fetchone()
    
    return dict(created_mentor)

@app.get("/mentors/", response_model=List[MentorResponse])
def read_mentors(status: Optional[str] = None):
    conn = get_db()
    cursor = conn.cursor()
    
    if status:
        cursor.execute('SELECT * FROM mentors WHERE status = ?', (status,))
    else:
        cursor.execute('SELECT * FROM mentors')
    
    mentors = cursor.fetchall()
    return [dict(mentor) for mentor in mentors]

@app.get("/mentors/{mentor_id}", response_model=MentorResponse)
def read_mentor(mentor_id: str):
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM mentors WHERE id = ?', (mentor_id,))
    mentor = cursor.fetchone()
    
    if not mentor:
        raise HTTPException(status_code=404, detail="Mentor not found")
    
    return dict(mentor)

@app.put("/mentors/{mentor_id}", response_model=MentorResponse)
def update_mentor(mentor_id: str, mentor_update: MentorCreate):
    conn = get_db()
    cursor = conn.cursor()
    
    # Check if mentor exists
    cursor.execute('SELECT * FROM mentors WHERE id = ?', (mentor_id,))
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Mentor not found")
    
    # Update mentor
    cursor.execute('''
        UPDATE mentors 
        SET name = ?, email = ?, expertise = ?, experience_years = ?, availability = ?
        WHERE id = ?
    ''', (mentor_update.name, mentor_update.email, mentor_update.expertise,
          mentor_update.experience_years, mentor_update.availability, mentor_id))
    
    conn.commit()
    
    # Return updated mentor
    cursor.execute('SELECT * FROM mentors WHERE id = ?', (mentor_id,))
    updated_mentor = cursor.fetchone()
    
    return dict(updated_mentor)

@app.delete("/mentors/{mentor_id}")
def delete_mentor(mentor_id: str):
    conn = get_db()
    cursor = conn.cursor()
    
    # Soft delete (change status to inactive)
    cursor.execute('''
        UPDATE mentors 
        SET status = 'inactive'
        WHERE id = ?
    ''', (mentor_id,))
    
    conn.commit()
    
    return {"message": f"Mentor {mentor_id} marked as inactive"}

# Mentorship session endpoints
@app.post("/sessions/", response_model=MentorshipSessionResponse)
def create_session(session: MentorshipSessionCreate):
    conn = get_db()
    cursor = conn.cursor()
    
    session_id = str(uuid.uuid4())
    
    cursor.execute('''
        INSERT INTO mentorship_sessions 
        (id, mentor_id, mentee_name, mentee_email, session_date, duration_hours, topic)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (session_id, session.mentor_id, session.mentee_name, session.mentee_email,
          session.session_date, session.duration_hours, session.topic))
    
    conn.commit()
    
    cursor.execute('SELECT * FROM mentorship_sessions WHERE id = ?', (session_id,))
    created_session = cursor.fetchone()
    
    return dict(created_session)

@app.get("/sessions/", response_model=List[MentorshipSessionResponse])
def read_sessions(mentor_id: Optional[str] = None):
    conn = get_db()
    cursor = conn.cursor()
    
    if mentor_id:
        cursor.execute('SELECT * FROM mentorship_sessions WHERE mentor_id = ?', (mentor_id,))
    else:
        cursor.execute('SELECT * FROM mentorship_sessions')
    
    sessions = cursor.fetchall()
    return [dict(session) for session in sessions]

@app.get("/")
def root():
    return {
        "message": "Iron Lady Mentor Management System",
        "version": "1.0",
        "endpoints": {
            "mentors": "/mentors/",
            "sessions": "/sessions/",
            "docs": "/docs"
        }
    }