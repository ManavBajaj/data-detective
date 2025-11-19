"""
Game logic and state management for Operation Data Detective.

Handles sessions, clue validation, question progression, and game completion.
"""
from datetime import datetime, timedelta, timezone
from sqlalchemy import text
from utils.db_connections import get_write_engine


def get_or_create_session(team_id: int) -> int:
    """
    Get existing session for team or create a new one.
    Returns session_id.
    """
    engine = get_write_engine()
    
    with engine.connect() as conn:
        # Check if session exists
        result = conn.execute(
            text("SELECT id FROM sessions WHERE team_id = :team_id"),
            {"team_id": team_id}
        )
        session = result.fetchone()
        
        if session:
            return session[0]
        
        # Create new session
        result = conn.execute(
            text("""
                INSERT INTO sessions (team_id, current_question)
                VALUES (:team_id, 1)
                RETURNING id
            """),
            {"team_id": team_id}
        )
        session_id = result.fetchone()[0]
        conn.commit()
        
        return session_id


def get_current_question(session_id: int) -> int:
    """Get current question number for a session."""
    engine = get_write_engine()
    
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT current_question FROM sessions WHERE id = :session_id"),
            {"session_id": session_id}
        )
        row = result.fetchone()
        return row[0] if row else 1


def validate_clue(session_id: int, question_number: int, submitted_clue: str) -> tuple[bool, bool]:
    """
    Validate a clue submission.
    Returns (is_correct, already_submitted_correctly)
    
    Clue comparison is case-insensitive and whitespace-trimmed.
    """
    engine = get_write_engine()
    
    # Normalize submitted clue
    submitted_clue_normalized = submitted_clue.strip().lower()
    
    with engine.connect() as conn:
        # Get expected clue from questions table
        result = conn.execute(
            text("SELECT expected_clue FROM questions WHERE question_number = :q_num"),
            {"q_num": question_number}
        )
        row = result.fetchone()
        
        if not row:
            return False, False
        
        expected_clue_normalized = row[0].strip().lower()
        
        # Check if already submitted correctly
        result = conn.execute(
            text("""
                SELECT COUNT(*) FROM clue_submissions
                WHERE session_id = :session_id
                AND question_number = :q_num
                AND correct = TRUE
            """),
            {"session_id": session_id, "q_num": question_number}
        )
        already_correct = result.fetchone()[0] > 0
        
        is_correct = submitted_clue_normalized == expected_clue_normalized
        
        # Log the submission
        conn.execute(
            text("""
                INSERT INTO clue_submissions 
                (session_id, question_number, submitted_clue, correct)
                VALUES (:session_id, :q_num, :clue, :correct)
            """),
            {
                "session_id": session_id,
                "q_num": question_number,
                "clue": submitted_clue,
                "correct": is_correct
            }
        )
        conn.commit()
        
        return is_correct, already_correct


def advance_question(session_id: int):
    """Advance to the next question."""
    engine = get_write_engine()
    
    with engine.connect() as conn:
        conn.execute(
            text("""
                UPDATE sessions
                SET current_question = current_question + 1
                WHERE id = :session_id
            """),
            {"session_id": session_id}
        )
        conn.commit()


def log_query(session_id: int, sql_text: str):
    """Log a SQL query to the query_log table."""
    engine = get_write_engine()
    
    with engine.connect() as conn:
        conn.execute(
            text("""
                INSERT INTO query_log (session_id, sql_text)
                VALUES (:session_id, :sql_text)
            """),
            {"session_id": session_id, "sql_text": sql_text}
        )
        conn.commit()


def start_final_stage(session_id: int):
    """Start the final stage by setting final_stage_started_at timestamp."""
    engine = get_write_engine()
    
    with engine.connect() as conn:
        conn.execute(
            text("""
                UPDATE sessions
                SET final_stage_started_at = NOW()
                WHERE id = :session_id
            """),
            {"session_id": session_id}
        )
        conn.commit()


def get_final_stage_start_time(session_id: int) -> datetime | None:
    """Get the timestamp when final stage started."""
    engine = get_write_engine()
    
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT final_stage_started_at FROM sessions WHERE id = :session_id"),
            {"session_id": session_id}
        )
        row = result.fetchone()
        return row[0] if row and row[0] else None


def submit_final_clue(session_id: int, challenge_number: int, clue: str) -> tuple[bool, datetime]:
    """
    Submit a final stage clue.
    Returns (is_correct, submission_timestamp)
    """
    engine = get_write_engine()
    submission_time = datetime.now()
    
    # Normalize clue
    clue_normalized = clue.strip().lower()
    
    with engine.connect() as conn:
        # Get expected clue
        result = conn.execute(
            text("SELECT expected_clue FROM final_challenges WHERE challenge_number = :ch_num"),
            {"ch_num": challenge_number}
        )
        row = result.fetchone()
        
        if not row:
            return False, submission_time
        
        expected_clue_normalized = row[0].strip().lower()
        is_correct = clue_normalized == expected_clue_normalized
        
        # Log submission (using question_number field for challenge_number)
        conn.execute(
            text("""
                INSERT INTO clue_submissions 
                (session_id, question_number, submitted_clue, correct)
                VALUES (:session_id, :ch_num, :clue, :correct)
            """),
            {
                "session_id": session_id,
                "ch_num": challenge_number + 100,  # Use 100+ for final challenges
                "clue": clue,
                "correct": is_correct
            }
        )
        conn.commit()
        
        return is_correct, submission_time


def check_final_stage_win(session_id: int) -> tuple[bool, str]:
    """
    Check if both final clues were submitted correctly within 10 minutes.
    Returns (has_won, message)
    """
    engine = get_write_engine()
    
    with engine.connect() as conn:
        # Get final stage start time
        start_time = get_final_stage_start_time(session_id)
        if not start_time:
            return False, "Final stage has not started."
        
        # Get both final challenge submissions
        result = conn.execute(
            text("""
                SELECT question_number, correct, submitted_at
                FROM clue_submissions
                WHERE session_id = :session_id
                AND question_number IN (101, 102)
                ORDER BY submitted_at
            """),
            {"session_id": session_id}
        )
        submissions = result.fetchall()
        
        if len(submissions) < 2:
            return False, "Both clues must be submitted."
        
        # Check if both challenges have at least one correct submission
        # (not all submissions need to be correct, just need one correct for each challenge)
        challenge1_correct = any(sub[0] == 101 and sub[1] for sub in submissions)
        challenge2_correct = any(sub[0] == 102 and sub[1] for sub in submissions)
        
        if not challenge1_correct or not challenge2_correct:
            return False, "Both clues must be correct."
        
        # Find the earliest correct submission time for each challenge
        challenge1_correct_times = [sub[2] for sub in submissions if sub[0] == 101 and sub[1]]
        challenge2_correct_times = [sub[2] for sub in submissions if sub[0] == 102 and sub[1]]
        
        if not challenge1_correct_times or not challenge2_correct_times:
            return False, "Both clues must be correct."
        
        # Check if both were submitted correctly within 10 minutes
        # Use the latest of the two first correct submission times
        first_correct_time_challenge1 = min(challenge1_correct_times)
        first_correct_time_challenge2 = min(challenge2_correct_times)
        last_submission_time = max(first_correct_time_challenge1, first_correct_time_challenge2)
        
        # Normalize both timestamps to naive UTC to avoid timezone mismatch errors
        def normalize_to_naive_utc(dt):
            """Convert datetime to naive UTC datetime."""
            if dt is None:
                return None
            if dt.tzinfo is not None:
                return dt.astimezone(timezone.utc).replace(tzinfo=None)
            else:
                return dt
        
        start_time_utc = normalize_to_naive_utc(start_time)
        last_submission_time_utc = normalize_to_naive_utc(last_submission_time)
        time_diff = (last_submission_time_utc - start_time_utc).total_seconds()
        
        if time_diff > 600:  # 10 minutes = 600 seconds
            return False, f"Both clues must be submitted within 10 minutes. Time taken: {time_diff:.0f} seconds."
        
        return True, "Congratulations! You completed the final stage!"


def complete_game(session_id: int, outcome: str):
    """
    Mark game as completed with outcome (win/lose).
    """
    engine = get_write_engine()
    
    with engine.connect() as conn:
        conn.execute(
            text("""
                UPDATE sessions
                SET game_completed_at = NOW(), outcome = :outcome
                WHERE id = :session_id
            """),
            {"session_id": session_id, "outcome": outcome}
        )
        conn.commit()


def get_session_stats(session_id: int) -> dict:
    """Get statistics for a session."""
    engine = get_write_engine()
    
    with engine.connect() as conn:
        # Get session info
        result = conn.execute(
            text("""
                SELECT current_question, final_stage_started_at, 
                       game_completed_at, outcome, created_at
                FROM sessions
                WHERE id = :session_id
            """),
            {"session_id": session_id}
        )
        session = result.fetchone()
        
        if not session:
            return {}
        
        # Get query count
        result = conn.execute(
            text("SELECT COUNT(*) FROM query_log WHERE session_id = :session_id"),
            {"session_id": session_id}
        )
        query_count = result.fetchone()[0]
        
        # Calculate time taken
        start_time = session[4]  # created_at
        end_time = session[2] if session[2] else datetime.now()  # game_completed_at or now
        time_taken = (end_time - start_time).total_seconds()
        
        return {
            "current_question": session[0],
            "final_stage_started_at": session[1],
            "game_completed_at": session[2],
            "outcome": session[3],
            "query_count": query_count,
            "time_taken_seconds": time_taken
        }

