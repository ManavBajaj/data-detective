"""
Question Page

Handles Q1-Q5 with SQL console and clue submission.
"""
import streamlit as st
import pandas as pd
from utils.db_connections import get_read_engine, execute_read_query
from utils.query_validator import validate_query
from utils.game_logic import (
    get_current_question, validate_clue, advance_question, log_query
)
from utils.question_prompts import QUESTION_PROMPTS


st.set_page_config(
    page_title="Question - Operation Data Detective",
    page_icon="❓",
    layout="wide"
)

# Check if registered
if "team_id" not in st.session_state or "session_id" not in st.session_state:
    st.warning("⚠️ Please register your team first.")
    st.switch_page("pages/00_register.py")

session_id = st.session_state.session_id

# Get current question
current_q = get_current_question(session_id)

# Check if past Q5
if current_q > 5:
    st.info("✅ You've completed all 5 questions! Redirecting to story twist...")
    st.switch_page("pages/03_story_twist.py")

# Display progress
progress = current_q / 5
st.progress(progress, text=f"Progress: {current_q}/5 questions completed")

# Display question prompt
if current_q in QUESTION_PROMPTS:
    prompt_data = QUESTION_PROMPTS[current_q]
    st.title(prompt_data["title"])
    st.markdown("---")
    st.markdown(prompt_data["prompt"])
    st.markdown("---")
else:
    st.title(f"Question {current_q} of 5")

# SQL Console Section
st.header("🔍 SQL Console")
st.markdown("Use the SQL console below to investigate the database and find clues.")

try:
    read_engine = get_read_engine()
except Exception as e:
    st.error(f"❌ Database connection error: {str(e)}")
    st.stop()

# SQL input
sql_query = st.text_area(
    "Enter SQL Query",
    height=200,
    placeholder="SELECT * FROM system_config_index LIMIT 10;",
    help="Enter a SELECT query to explore the database. Only SELECT queries are allowed.",
    key=f"sql_input_{current_q}"
)

# Run query button
col1, col2 = st.columns([1, 5])
with col1:
    run_button = st.button("🚀 Run Query", type="primary", use_container_width=True, key=f"run_query_{current_q}")

# Execute query
if run_button:
    if not sql_query.strip():
        st.warning("⚠️ Please enter a SQL query.")
    else:
        # Validate query
        is_valid, error_msg = validate_query(sql_query)
        
        if not is_valid:
            st.error(f"❌ {error_msg}")
        else:
            # Log query
            log_query(session_id, sql_query)
            
            # Show loading spinner
            with st.spinner("Executing query..."):
                try:
                    rows, columns = execute_read_query(sql_query, read_engine)
                    
                    # Convert to DataFrame
                    df = pd.DataFrame(rows, columns=columns)
                    
                    st.success("✅ Query executed successfully!")
                    
                    # Display results
                    if df is not None and not df.empty:
                        st.subheader("Query Results")
                        st.dataframe(df, use_container_width=True)
                        st.info(f"📊 Returned {len(df)} row(s) with {len(df.columns)} column(s).")
                    else:
                        st.info("ℹ️ Query executed successfully but returned no results.")
                        
                except Exception as e:
                    error_msg = str(e)
                    if "timeout" in error_msg.lower() or "statement_timeout" in error_msg.lower():
                        error_msg = "Query execution timed out (3 second limit). Please optimize your query."
                    st.error(f"❌ Query execution failed: {error_msg}")

# Clue Submission Section
st.header("🎯 Submit Clue")
st.markdown("Once you've found the clue, enter it below to progress to the next question.")

with st.form(f"clue_form_{current_q}"):
    clue_input = st.text_input(
        "Enter Clue",
        placeholder="Enter the clue you found",
        help="The clue is case-insensitive and whitespace will be trimmed."
    )
    
    submit_clue = st.form_submit_button("✅ Submit Clue", type="primary", use_container_width=True)
    
    if submit_clue:
        if not clue_input.strip():
            st.warning("⚠️ Please enter a clue.")
        else:
            is_correct, already_correct = validate_clue(session_id, current_q, clue_input)
            
            if already_correct:
                st.info("ℹ️ You've already submitted the correct clue for this question.")
            elif is_correct:
                st.success("✅ Correct clue! Advancing to next question...")
                advance_question(session_id)
                st.balloons()
                
                # Check if we've completed all questions
                new_q = get_current_question(session_id)
                if new_q > 5:
                    st.info("🎉 Congratulations! You've completed all 5 questions!")
                    st.switch_page("pages/03_story_twist.py")
                else:
                    # Refresh to show next question
                    st.rerun()
            else:
                st.error("❌ Wrong clue. Keep investigating!")

# Sidebar with instructions
with st.sidebar:
    st.header("📋 Instructions")
    st.markdown(f"""
    **Current Question:** {current_q} of 5
    
    **How to Play:**
    1. Use the SQL console to explore the database
    2. Find the clue hidden in the data
    3. Submit the correct clue to progress
    
    **Important:**
    - SQL queries help you investigate but don't affect progression
    - Only correct clue submissions advance you
    - Clue comparison is case-insensitive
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
    
    st.header("🔒 Security")
    st.markdown("""
    - Only SELECT queries allowed
    - 3 second query timeout
    - Read-only database access
    """)

