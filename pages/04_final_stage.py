"""
Final Stage Page

Final challenges with 10-minute timer. Both clues must be submitted within first 5 minutes.
"""
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta, timezone
from utils.db_connections import get_read_engine, execute_read_query
from utils.query_validator import validate_query
from utils.game_logic import (
    get_final_stage_start_time, submit_final_clue, check_final_stage_win,
    complete_game, log_query
)
from utils.db_connections import get_write_engine
from utils.question_prompts import FINAL_PROMPTS


st.set_page_config(
    page_title="Final Stage - Operation Data Detective",
    page_icon="⏰",
    layout="wide"
)

# Check if registered
if "team_id" not in st.session_state or "session_id" not in st.session_state:
    st.warning("⚠️ Please register your team first.")
    st.switch_page("pages/00_register.py")

# Check if we should redirect (check before anything else)
if st.session_state.get("redirect_to_congrats", False):
    st.session_state["redirect_to_congrats"] = False
    st.switch_page("pages/05_congratulations.py")
    st.stop()

if st.session_state.get("redirect_to_sorry", False):
    st.session_state["redirect_to_sorry"] = False
    st.switch_page("pages/06_sorry.py")
    st.stop()

session_id = st.session_state.session_id

# Check if final stage started
start_time = get_final_stage_start_time(session_id)
if not start_time:
    st.warning("⚠️ Final stage has not started. Please complete all questions first.")
    st.switch_page("pages/03_story_twist.py")

# Calculate elapsed time using database time to avoid timezone mismatches
# Query the database for current time in UTC to ensure consistent timezone handling
from sqlalchemy import text
write_engine = get_write_engine()
with write_engine.connect() as conn:
    # Use AT TIME ZONE 'UTC' to get a naive UTC timestamp
    # Cast to TIMESTAMP to ensure it's naive (no timezone info)
    result = conn.execute(text("SELECT (NOW() AT TIME ZONE 'UTC')::TIMESTAMP"))
    db_now = result.fetchone()[0]

# Normalize both timestamps to naive UTC for accurate comparison
# Handle all possible timezone combinations
def normalize_to_naive_utc(dt):
    """Convert datetime to naive UTC datetime."""
    if dt is None:
        return None
    if dt.tzinfo is not None:
        # Timezone-aware: convert to UTC and make naive
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    else:
        # Naive: assume it's already in UTC (database server timezone)
        return dt

# Normalize both timestamps before subtraction
try:
    start_time_utc = normalize_to_naive_utc(start_time)
    db_now_utc = normalize_to_naive_utc(db_now)
    
    # Final safety check: ensure both are truly naive
    if start_time_utc is not None and start_time_utc.tzinfo is not None:
        start_time_utc = start_time_utc.replace(tzinfo=None)
    if db_now_utc is not None and db_now_utc.tzinfo is not None:
        db_now_utc = db_now_utc.replace(tzinfo=None)
    
    # Calculate elapsed time (both are now guaranteed to be naive UTC timestamps)
    elapsed = (db_now_utc - start_time_utc).total_seconds()
except TypeError as e:
    # If we still get a timezone error, provide helpful debugging info
    st.error(f"Timezone error: start_time type={type(start_time)}, tzinfo={start_time.tzinfo if start_time else None}, "
             f"db_now type={type(db_now)}, tzinfo={db_now.tzinfo if db_now else None}")
    st.error(f"Error details: {e}")
    st.stop()
except Exception as e:
    st.error(f"Error calculating elapsed time: {e}")
    st.stop()

# Ensure elapsed is not negative (start_time should not be in the future)
# If it is, reset to 0 (shouldn't happen, but safety check)
if elapsed < 0:
    elapsed = 0

total_time = 600  # 10 minutes = 600 seconds
remaining = max(0, total_time - elapsed)

# Check if time expired (with small buffer to prevent immediate redirects due to clock skew)
# Only redirect if time has actually expired (more than 1 second past)
if remaining <= -1:
    complete_game(session_id, "lose")
    st.session_state["redirect_to_sorry"] = True
    st.switch_page("pages/06_sorry.py")
    st.stop()

# Display timer
st.title("⏰ Final Stage")
st.markdown("### You have 10 minutes to complete the final challenges!")

# Timer display
minutes = int(remaining // 60)
seconds = int(remaining % 60)
# Color based on remaining time: green if >5min, yellow if 2-5min, red if <2min
timer_color = "🟢" if remaining > 300 else "🟡" if remaining > 120 else "🔴"
border_color = "green" if remaining > 300 else "orange" if remaining > 120 else "red"

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown(f"""
    <div style="text-align: center; padding: 20px; border: 3px solid {border_color}; border-radius: 10px;">
        <h1 style="font-size: 48px; margin: 0;">{timer_color} {minutes:02d}:{seconds:02d}</h1>
        <p style="font-size: 18px; margin: 10px 0 0 0;">
            {'⏳ Time remaining' if remaining > 0 else '⏰ Time expired'}
        </p>
    </div>
    """, unsafe_allow_html=True)

# Story context
st.markdown("""
---

## THE RACE AGAINST TIME

You rush to the nearest terminal. Doof, panicking, tries to help.

> *Doof:* "Okay okay—let's think— Monogram must have hidden the override command in the deepest, messiest corner of the system. Like where I put my laundry!"

You begin searching through the files:
- corrupted directories
- mislabeled folders  
- misleading filenames
- logs inside logs
- decoys
- traps
- encrypted SQL tables

Each wrong query wastes precious seconds. The timer keeps dropping.

Doof is frantically running around flipping switches that do absolutely nothing.

> *Doof:* "I don't know what I'm doing!! But it looks helpful!!!"

You must find the override command hidden in the encrypted files. The machine activates in 10 minutes, and you must submit both final clues correctly within that time to stop it.

---

## SQL Console

Use the SQL console to investigate and find the final clues.
""")

try:
    read_engine = get_read_engine()
except Exception as e:
    st.error(f"❌ Database connection error: {str(e)}")
    st.stop()

# SQL input
sql_query = st.text_area(
    "Enter SQL Query",
    height=200,
    placeholder="SELECT * FROM override_protocol_matrix LIMIT 10;",
    help="Enter a SELECT query to explore the database.",
    key="sql_input_final"
)

# Run query button
col1, col2 = st.columns([1, 5])
with col1:
    run_button = st.button("🚀 Run Query", type="primary", use_container_width=True, key="run_query_final")

# Execute query
if run_button:
    # Update interaction time to prevent auto-refresh during query execution
    st.session_state.last_interaction_time = datetime.now()
    
    if not sql_query.strip():
        st.warning("⚠️ Please enter a SQL query.")
    else:
        is_valid, error_msg = validate_query(sql_query)
        
        if not is_valid:
            st.error(f"❌ {error_msg}")
        else:
            log_query(session_id, sql_query)
            
            with st.spinner("Executing query..."):
                try:
                    rows, columns = execute_read_query(sql_query, read_engine)
                    df = pd.DataFrame(rows, columns=columns)
                    
                    st.success("✅ Query executed successfully!")
                    
                    if df is not None and not df.empty:
                        st.subheader("Query Results")
                        st.dataframe(df, use_container_width=True)
                        st.info(f"📊 Returned {len(df)} row(s) with {len(df.columns)} column(s).")
                    else:
                        st.info("ℹ️ Query executed successfully but returned no results.")
                        
                except Exception as e:
                    error_msg = str(e)
                    if "timeout" in error_msg.lower():
                        error_msg = "Query execution timed out (3 second limit)."
                    st.error(f"❌ Query execution failed: {error_msg}")

# Final Challenge Clue Submissions
st.header("🎯 Final Challenges")
st.markdown("**Both clues must be submitted correctly within 10 minutes to win!**")
st.markdown("---")

# Display Final Puzzle A
if 1 in FINAL_PROMPTS:
    puzzle_a = FINAL_PROMPTS[1]
    st.subheader(puzzle_a["title"])
    st.markdown(puzzle_a["prompt"])
    st.markdown("---")

# Display Final Puzzle B
if 2 in FINAL_PROMPTS:
    puzzle_b = FINAL_PROMPTS[2]
    st.subheader(puzzle_b["title"])
    st.markdown(puzzle_b["prompt"])
    st.markdown("---")

with st.form("final_clues_form"):
    st.markdown("### Submit Your Answers")
    st.markdown("**Enter both clues below. Both must be correct and submitted within 10 minutes!**")
    
    clue1 = st.text_input(
        "Fragment A Answer", 
        placeholder="Enter the answer for Fragment A", 
        key="clue1",
        help="Answer from Final Puzzle A"
    )
    
    clue2 = st.text_input(
        "Fragment B Answer", 
        placeholder="Enter the answer for Fragment B", 
        key="clue2",
        help="Answer from Final Puzzle B"
    )
    
    submit_final = st.form_submit_button("🚀 Submit Both Clues", type="primary", use_container_width=True)
    
    if submit_final:
        # Update interaction time to prevent auto-refresh during form submission
        st.session_state.last_interaction_time = datetime.now()
        
        if not clue1.strip() or not clue2.strip():
            st.warning("⚠️ Please enter both clues.")
        else:
            # Submit both clues
            submission_time = datetime.now()
            is_correct1, time1 = submit_final_clue(session_id, 1, clue1)
            is_correct2, time2 = submit_final_clue(session_id, 2, clue2)
            
            # Check if both challenges have been correctly answered at any point
            # (not just in this submission)
            write_engine = get_write_engine()
            with write_engine.connect() as conn:
                # Check if challenge 1 has any correct submission
                result1 = conn.execute(
                    text("""
                        SELECT COUNT(*) FROM clue_submissions
                        WHERE session_id = :session_id
                        AND question_number = 101
                        AND correct = TRUE
                    """),
                    {"session_id": session_id}
                )
                challenge1_has_correct = result1.fetchone()[0] > 0
                
                # Check if challenge 2 has any correct submission
                result2 = conn.execute(
                    text("""
                        SELECT COUNT(*) FROM clue_submissions
                        WHERE session_id = :session_id
                        AND question_number = 102
                        AND correct = TRUE
                    """),
                    {"session_id": session_id}
                )
                challenge2_has_correct = result2.fetchone()[0] > 0
            
            # Show results based on current submission
            if is_correct1:
                st.success("✅ Challenge 1: Correct!")
            else:
                # Check if it was correct before
                if challenge1_has_correct:
                    st.info("ℹ️ Challenge 1: This submission is incorrect, but you've already submitted a correct answer for Challenge 1.")
                else:
                    st.error("❌ Challenge 1: Incorrect")
            
            if is_correct2:
                st.success("✅ Challenge 2: Correct!")
            else:
                # Check if it was correct before
                if challenge2_has_correct:
                    st.info("ℹ️ Challenge 2: This submission is incorrect, but you've already submitted a correct answer for Challenge 2.")
                else:
                    st.error("❌ Challenge 2: Incorrect")
            
            # Check if won (both challenges must have correct submissions)
            if challenge1_has_correct and challenge2_has_correct:
                has_won, message = check_final_stage_win(session_id)
                
                if has_won:
                    complete_game(session_id, "win")
                    st.success("🎉 " + message)
                    st.balloons()
                    st.info("🎊 Congratulations! You have successfully completed the game!")
                    # Redirect to congratulations page after a short delay
                    st.session_state["redirect_to_congrats"] = True
                    st.rerun()
                else:
                    st.error("❌ " + message)
            else:
                if not challenge1_has_correct:
                    st.warning("⚠️ Challenge 1 must be correct to win.")
                if not challenge2_has_correct:
                    st.warning("⚠️ Challenge 2 must be correct to win.")

# Sidebar
with st.sidebar:
    st.header("⏰ Timer Info")
    st.markdown(f"""
    **Total Time:** 10 minutes
    
    **Time Elapsed:** {int(elapsed // 60)}m {int(elapsed % 60)}s
    
    **Time Remaining:** {int(remaining // 60)}m {int(remaining % 60)}s
    
    **Status:** {'🟢 Time remaining' if remaining > 0 else '🔴 Time expired'}
    """)
    
    st.header("🗄️ Available Tables")
    st.markdown("""
    - `blueprint_integrity_report`
    - `core_diagnostics_log`
    - `di_file_registry`
    - `override_protocol_matrix`
    - `power_subsystems_map`
    - `security_event_archive`
    - `system_config_index`
    """)
    
    st.header("📋 Rules")
    st.markdown("""
    1. You have 10 minutes total
    2. Both clues must be correct
    3. Both must be submitted within 10 minutes
    4. Use SQL console to investigate
    """)

# Smart auto-refresh: Only refresh if no user interaction is happening
# Use session state to track last refresh and last user interaction to prevent interrupting user actions
if "last_refresh_time" not in st.session_state:
    st.session_state.last_refresh_time = datetime.now()
if "last_interaction_time" not in st.session_state:
    st.session_state.last_interaction_time = datetime.now()

# Check if we should auto-refresh (only if enough time has passed and no recent interactions)
current_time = datetime.now()
time_since_refresh = (current_time - st.session_state.last_refresh_time).total_seconds()
time_since_interaction = (current_time - st.session_state.last_interaction_time).total_seconds()

# Only auto-refresh if:
# 1. Time is remaining
# 2. At least 2 seconds have passed since last refresh (prevents rapid refreshes)
# 3. At least 3 seconds have passed since last user interaction (prevents interrupting user)
# 4. Not redirecting to congratulations or sorry page
should_refresh = (
    remaining > 0 and 
    time_since_refresh >= 2.0 and
    time_since_interaction >= 3.0 and
    not st.session_state.get("redirect_to_congrats", False) and
    not st.session_state.get("redirect_to_sorry", False)
)

if should_refresh:
    # Update refresh time before rerun
    st.session_state.last_refresh_time = current_time
    st.rerun()

