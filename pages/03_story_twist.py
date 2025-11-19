"""
Story Twist Page

Displays the story twist after completing Q1-Q5.
"""
import streamlit as st
from utils.story_content import STORY_TWIST
from utils.game_logic import get_current_question, start_final_stage


st.set_page_config(
    page_title="Story Twist - Operation Data Detective",
    page_icon="🔄",
    layout="wide"
)

# Check if registered
if "team_id" not in st.session_state or "session_id" not in st.session_state:
    st.warning("⚠️ Please register your team first.")
    st.switch_page("pages/00_register.py")

session_id = st.session_state.session_id

# Check if completed Q5
current_q = get_current_question(session_id)
if current_q <= 5:
    st.warning("⚠️ You must complete all 5 questions first.")
    st.switch_page("pages/02_question.py")

# Display story twist
st.markdown(STORY_TWIST)

# Start final stage button
col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    if st.button("🚀 Start Final Stage", type="primary", use_container_width=True):
        start_final_stage(session_id)
        st.success("✅ Final stage started! The timer is now running.")
        st.switch_page("pages/04_final_stage.py")

