"""
Operation Data Detective - Main Entry Point

Gamified SQL puzzle website where teams solve challenges using SQL queries.
"""
import streamlit as st
from utils.game_logic import get_current_question


st.set_page_config(
    page_title="Operation Data Detective",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🔍 Operation Data Detective: The Final Override")
st.markdown("### A Gamified SQL Puzzle Adventure")

# Check session state and route accordingly
if "team_id" in st.session_state and "session_id" in st.session_state:
    # User is registered, show navigation
    st.success(f"✅ Welcome back, **{st.session_state.get('team_name', 'Team')}**!")
    
    # Get current progress
    try:
        current_q = get_current_question(st.session_state.session_id)
        
        st.info(f"📊 Your Progress: Question {current_q} of 5")
        
        # Navigation buttons
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📖 Story", use_container_width=True):
                st.switch_page("pages/01_story_intro.py")
        
        with col2:
            if current_q <= 5:
                if st.button("❓ Questions", use_container_width=True):
                    st.switch_page("pages/02_question.py")
            else:
                if st.button("🔄 Story Twist", use_container_width=True):
                    st.switch_page("pages/03_story_twist.py")
                
    except Exception as e:
        st.error(f"Error loading progress: {str(e)}")
else:
    # Not registered, show registration prompt
    st.markdown("""
    Welcome to **Operation Data Detective: The Final Override**!
    
    You are **Agent P** (Perry the Platypus). Your mission:
    - Investigate Doofenshmirtz's lab using SQL queries
    - Find clues hidden in encrypted database files
    - Solve 5 challenging questions to uncover the truth
    - Face a final timed challenge to stop the Confusion-Inator
    
    **The fate of O.W.C.A. agents depends on you. Register your team to begin!**
    """)
    
    if st.button("📝 Register Your Team", type="primary", use_container_width=True):
        st.switch_page("pages/00_register.py")

# Sidebar with game info
with st.sidebar:
    st.header("🎮 How to Play")
    st.markdown("""
    1. **Register** your team (2 participants)
    2. **Read** the story introduction
    3. **Solve** 5 questions using SQL queries
    4. **Submit** clues to progress
    5. **Complete** the final timed challenge
    """)
    
    st.header("🔒 Security")
    st.markdown("""
    - Read-only database for queries
    - Only SELECT statements allowed
    - 3 second query timeout
    - All queries are logged
    """)
    
    st.header("📊 Navigation")
    st.markdown("""
    - Use the buttons above to navigate
    - Or use the Streamlit sidebar menu
    - Your progress is automatically saved
    """)
