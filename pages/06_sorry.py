"""
Sorry Page

Displayed when time runs out in the final stage.
"""
import streamlit as st
from utils.game_logic import get_session_stats


st.set_page_config(
    page_title="Time's Up - Operation Data Detective",
    page_icon="⏰",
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
except Exception as e:
    st.error(f"Error loading stats: {str(e)}")
    st.stop()

# Sorry content
st.title("⏰ Time's Up!")
st.markdown("---")

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown("""
    <div style="text-align: center; padding: 40px; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); border-radius: 20px; color: white;">
        <h1 style="font-size: 64px; margin: 20px 0;">😔 GAME OVER</h1>
        <p style="font-size: 24px; margin: 20px 0;">
            You ran out of time!<br>
            <strong>The Confusion-Inator activated...</strong>
        </p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# Story conclusion
st.markdown("""
## 💔 Mission Failed

The timer reached zero before you could submit both correct answers. The Confusion-Inator activated, and all O.W.C.A. agents remain confused.

> *Doof:* "Oh no! The machine activated! I'm so sorry! I should have helped more! Or less! I don't know which would have been better!"

> *Monogram (over comms):* "Agent P, we've lost this battle. But your efforts were not in vain. You've learned valuable skills in data investigation. Perhaps next time..."

> *Doof:* "Wait, what were we doing again? I'm so confused... Oh right! The Confusion-Inator! Well, at least it works!"

Don't give up! You've come so far. Review your approach and try to be faster next time!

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
    outcome_emoji = "⏰" if stats.get("outcome") == "lose" else "❌"
    st.metric(
        label="Outcome",
        value=f"{outcome_emoji} TIME'S UP"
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
    st.header("⏰ Time's Up!")
    st.markdown("""
    **The 10-minute timer expired**
    
    You needed to:
    - ✅ Solve both final challenges
    - ✅ Submit both correct answers
    - ⏰ All within 10 minutes
    
    **Better luck next time!**
    """)
    
    st.header("👥 Team Info")
    st.info(f"Team: **{st.session_state.get('team_name', 'Unknown')}**")
    
    st.header("📝 Game Summary")
    st.markdown(f"""
    - **Queries:** {stats.get("query_count", 0)}
    - **Time:** {int(stats.get("time_taken_seconds", 0) // 60)}m {int(stats.get("time_taken_seconds", 0) % 60)}s
    - **Status:** Time Expired ⏰
    """)

