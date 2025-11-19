"""
Team Registration Page

Allows teams to register with unique team names.
"""
import streamlit as st
from sqlalchemy import text
from utils.db_connections import get_write_engine
from utils.game_logic import get_or_create_session


st.set_page_config(
    page_title="Register - Operation Data Detective",
    page_icon="📝",
    layout="wide"
)

st.title("📝 Team Registration")
st.markdown("Register your team to begin Operation Data Detective")

# Check if already registered
if "team_id" in st.session_state and "session_id" in st.session_state:
    st.info("✅ You are already registered! Redirecting to your game...")
    st.switch_page("pages/01_story_intro.py")

# Registration form
with st.form("registration_form"):
    team_name = st.text_input("Team Name *", placeholder="Enter your team name", help="Must be unique")
    participant1 = st.text_input("Participant 1 Name *", placeholder="Enter first participant's name")
    participant2 = st.text_input("Participant 2 Name *", placeholder="Enter second participant's name")
    
    submitted = st.form_submit_button("Register Team", type="primary")
    
    if submitted:
        # Validation
        if not team_name.strip():
            st.error("❌ Team name is required.")
        elif not participant1.strip():
            st.error("❌ Participant 1 name is required.")
        elif not participant2.strip():
            st.error("❌ Participant 2 name is required.")
        else:
            try:
                engine = get_write_engine()
                
                with engine.connect() as conn:
                    # Check if team name already exists
                    result = conn.execute(
                        text("SELECT id FROM teams WHERE team_name = :team_name"),
                        {"team_name": team_name.strip()}
                    )
                    existing = result.fetchone()
                    
                    if existing:
                        st.error(f"❌ Team name '{team_name}' is already taken. Please choose a different name.")
                    else:
                        # Create team
                        result = conn.execute(
                            text("""
                                INSERT INTO teams (team_name, participant1, participant2)
                                VALUES (:team_name, :p1, :p2)
                                RETURNING id
                            """),
                            {
                                "team_name": team_name.strip(),
                                "p1": participant1.strip(),
                                "p2": participant2.strip()
                            }
                        )
                        team_id = result.fetchone()[0]
                        conn.commit()
                        
                        # Create session
                        session_id = get_or_create_session(team_id)
                        
                        # Store in session state
                        st.session_state.team_id = team_id
                        st.session_state.session_id = session_id
                        st.session_state.team_name = team_name.strip()
                        
                        st.success(f"✅ Team '{team_name}' registered successfully!")
                        st.balloons()
                        st.info("Redirecting to story introduction...")
                        st.switch_page("pages/01_story_intro.py")
                        
            except Exception as e:
                st.error(f"❌ Registration failed: {str(e)}")

# Instructions
with st.expander("ℹ️ Registration Instructions"):
    st.markdown("""
    - **Team Name**: Must be unique. If your preferred name is taken, try adding numbers or variations.
    - **Participants**: Enter the names of both team members.
    - After registration, you'll be redirected to the story introduction.
    - Each team can only have one active session.
    """)

