-- Operation Data Detective Database Schema
-- Run this script to initialize the database

-- Teams table: Store team registrations
CREATE TABLE IF NOT EXISTS teams (
    id SERIAL PRIMARY KEY,
    team_name TEXT UNIQUE NOT NULL,
    participant1 TEXT NOT NULL,
    participant2 TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Sessions table: Track game sessions and progress
CREATE TABLE IF NOT EXISTS sessions (
    id SERIAL PRIMARY KEY,
    team_id INTEGER REFERENCES teams(id) ON DELETE CASCADE,
    current_question INTEGER DEFAULT 1,
    final_stage_started_at TIMESTAMP NULL,
    game_completed_at TIMESTAMP NULL,
    outcome TEXT NULL,  -- 'win' or 'lose'
    created_at TIMESTAMP DEFAULT NOW()
);

-- Questions table: Store expected clues for Q1-Q5
CREATE TABLE IF NOT EXISTS questions (
    id SERIAL PRIMARY KEY,
    question_number INTEGER UNIQUE NOT NULL,
    expected_clue TEXT NOT NULL,
    hint_text TEXT  -- Optional hint text
);

-- Final challenges table: Store final stage challenges
CREATE TABLE IF NOT EXISTS final_challenges (
    id SERIAL PRIMARY KEY,
    challenge_number INTEGER UNIQUE NOT NULL,
    expected_clue TEXT NOT NULL,
    time_window_seconds INTEGER DEFAULT 300  -- 5 minutes = 300 seconds
);

-- Clue submissions table: Log all clue submissions
CREATE TABLE IF NOT EXISTS clue_submissions (
    id SERIAL PRIMARY KEY,
    session_id INTEGER REFERENCES sessions(id) ON DELETE CASCADE,
    question_number INTEGER NOT NULL,  -- 1-5 for regular questions, 101-102 for final challenges
    submitted_clue TEXT NOT NULL,
    correct BOOLEAN NOT NULL,
    submitted_at TIMESTAMP DEFAULT NOW()
);

-- Query log table: Log all SQL queries executed by users
CREATE TABLE IF NOT EXISTS query_log (
    id SERIAL PRIMARY KEY,
    session_id INTEGER REFERENCES sessions(id) ON DELETE CASCADE,
    sql_text TEXT NOT NULL,
    executed_at TIMESTAMP DEFAULT NOW()
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_sessions_team_id ON sessions(team_id);
CREATE INDEX IF NOT EXISTS idx_clue_submissions_session_id ON clue_submissions(session_id);
CREATE INDEX IF NOT EXISTS idx_clue_submissions_question_number ON clue_submissions(question_number);
CREATE INDEX IF NOT EXISTS idx_query_log_session_id ON query_log(session_id);
CREATE INDEX IF NOT EXISTS idx_sessions_outcome ON sessions(outcome);

