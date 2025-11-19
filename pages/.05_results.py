"""
Results Page

Shows win/lose outcome, time taken, and query statistics.
"""
import streamlit as st
from datetime import timedelta
from utils.game_logic import get_session_stats
from utils.story_content import STORY_WIN, STORY_LOSE


st.set_page_config(
    page_title="Results - Operation Data Detective",
    page_icon="🏆",
    layout="wide"
)

# Check if registered
if "team_id" not in st.session_state or "session_id" not in st.session_state:
    st.warning("⚠️ Please register your team first.")
    st.switch_page("pages/00_register.py")

session_id = st.session_state.session_id

# Get session stats
stats = get_session_stats(session_id)

if not stats:
    st.error("❌ Session not found.")
    st.switch_page("pages/00_register.py")

# Display outcome
outcome = stats.get("outcome", "unknown")

if outcome == "win":
    st.markdown(STORY_WIN)
    st.balloons()
elif outcome == "lose":
    st.markdown(STORY_LOSE)
else:
    st.info("ℹ️ Game in progress or outcome not determined.")

# Display statistics
st.header("📊 Your Statistics")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Final Question", stats.get("current_question", 0))

with col2:
    time_taken = stats.get("time_taken_seconds", 0)
    minutes = int(time_taken // 60)
    seconds = int(time_taken % 60)
    st.metric("Time Taken", f"{minutes}m {seconds}s")

with col3:
    st.metric("Queries Executed", stats.get("query_count", 0))

# Detailed stats
with st.expander("📈 Detailed Statistics"):
    st.write(f"**Team:** {st.session_state.get('team_name', 'Unknown')}")
    st.write(f"**Session ID:** {session_id}")
    st.write(f"**Questions Completed:** {min(stats.get('current_question', 0) - 1, 5)}/5")
    st.write(f"**Final Stage Started:** {stats.get('final_stage_started_at', 'N/A')}")
    st.write(f"**Game Completed:** {stats.get('game_completed_at', 'N/A')}")

# Navigation
st.markdown("---")
col1, col2, col3 = st.columns([1, 1, 1])

with col1:
    if st.button("🏠 Home", use_container_width=True):
        st.switch_page("app.py")

with col2:
    if st.button("📊 Leaderboard", use_container_width=True):
        st.switch_page("pages/_leaderboard.py")

with col3:
    if st.button("🔄 Play Again", use_container_width=True):
        # Clear session state to start fresh
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.switch_page("pages/00_register.py")

