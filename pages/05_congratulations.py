"""
Congratulations Page

Displayed after successfully completing the final stage.
"""
import streamlit as st
from utils.game_logic import get_session_stats


st.set_page_config(
    page_title="Congratulations - Operation Data Detective",
    page_icon="🎉",
    layout="wide"
)

# Check if registered
if "team_id" not in st.session_state or "session_id" not in st.session_state:
    st.warning("⚠️ Please register your team first.")
    st.switch_page("pages/00_register.py")

session_id = st.session_state.session_id

# Get session stats
try:
    stats = get_session_stats(session_id)
    
    # Check if game was actually won
    if stats.get("outcome") != "win":
        st.warning("⚠️ You haven't completed the game yet. Complete the final stage to see this page.")
        st.switch_page("pages/04_final_stage.py")
        st.stop()
except Exception as e:
    st.error(f"Error loading stats: {str(e)}")
    st.stop()

# Congratulations content
st.title("🎉 Congratulations! 🎉")
st.markdown("---")

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown("""
    <div style="text-align: center; padding: 40px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 20px; color: white;">
        <h1 style="font-size: 64px; margin: 20px 0;">🏆 VICTORY! 🏆</h1>
        <p style="font-size: 24px; margin: 20px 0;">
            You have successfully completed<br>
            <strong>Operation Data Detective: The Final Override</strong>
        </p>
    </div>
    """, unsafe_allow_html=True)

st.balloons()

st.markdown("---")

# Story conclusion
st.markdown("""
## 🎊 Mission Accomplished!

You successfully found the override command and stopped the Confusion-Inator just in time!

> *Doof:* "You did it! You actually did it! I can't believe it! Wait, what were we doing again?"

> *Monogram (over comms):* "Excellent work, Agent P. The O.W.C.A. is in your debt. All agents have been restored to normal. The Confusion-Inator has been neutralized."

> *Doof:* "Oh right! The Confusion-Inator! Well, I guess I'll just have to come up with a new evil scheme. Maybe next Tuesday?"

You've proven yourself as a master Data Detective, using SQL queries to uncover the truth and save the day!

---

## 📊 Your Performance Stats
""")

# Display stats
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="Total Queries Executed",
        value=stats.get("query_count", 0)
    )

with col2:
    time_taken_minutes = int(stats.get("time_taken_seconds", 0) // 60)
    time_taken_seconds = int(stats.get("time_taken_seconds", 0) % 60)
    st.metric(
        label="Total Time",
        value=f"{time_taken_minutes}m {time_taken_seconds}s"
    )

with col3:
    outcome_emoji = "🏆" if stats.get("outcome") == "win" else "❌"
    st.metric(
        label="Outcome",
        value=f"{outcome_emoji} {stats.get('outcome', 'N/A').upper()}"
    )

st.markdown("---")

# Navigation
st.markdown("### 🎮 What's Next?")

col1, col2 = st.columns([1, 1])

with col1:
    if st.button("🏠 Return to Home", use_container_width=True):
        st.switch_page("app.py")

with col2:
    if st.button("📖 View Story Again", use_container_width=True):
        st.switch_page("pages/01_story_intro.py")

# Sidebar
with st.sidebar:
    st.header("🎉 Achievement Unlocked!")
    st.markdown("""
    **Master Data Detective**
    
    You've successfully:
    - ✅ Solved all 5 investigation questions
    - ✅ Completed the final timed challenge
    - ✅ Stopped the Confusion-Inator
    - ✅ Saved all O.W.C.A. agents
    
    **Congratulations on your victory!**
    """)
    
    st.header("👥 Team Info")
    st.info(f"Team: **{st.session_state.get('team_name', 'Unknown')}**")
    
    st.header("📝 Game Summary")
    st.markdown(f"""
    - **Queries:** {stats.get("query_count", 0)}
    - **Time:** {int(stats.get("time_taken_seconds", 0) // 60)}m {int(stats.get("time_taken_seconds", 0) % 60)}s
    - **Status:** Completed ✅
    """)

