"""
Story Introduction Page

Displays the story introduction and allows players to proceed to the first question.
"""
import streamlit as st
from utils.story_content import STORY_INTRO
from utils.game_logic import get_current_question


st.set_page_config(
    page_title="Story - Operation Data Detective",
    page_icon="📖",
    layout="wide"
)

# Check if registered
if "team_id" not in st.session_state or "session_id" not in st.session_state:
    st.warning("⚠️ Please register your team first.")
    st.switch_page("pages/00_register.py")

session_id = st.session_state.session_id

# Display story
st.markdown(STORY_INTRO)

# Continue button
col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    if st.button("🚀 Continue to First Question", type="primary", use_container_width=True):
        # Get current question to determine where to go
        current_q = get_current_question(session_id)
        if current_q <= 5:
            st.switch_page("pages/02_question.py")
        elif current_q > 5:
            # Already past questions, go to story twist
            st.switch_page("pages/03_story_twist.py")

