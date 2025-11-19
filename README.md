# Operation Data Detective

A gamified SQL puzzle website where teams solve 5 SQL-based challenges and 2 final-stage challenges using a read-only SQL console and manually entered clues. Built with Streamlit and PostgreSQL on Neon.tech.

## 🎮 Game Overview

**Operation Data Detective** is an interactive game where teams:
- Investigate a database using SQL queries
- Solve 5 challenging questions by finding clues in the data
- Face a final timed challenge (10 minutes, both clues must be submitted within first 5 minutes)
- Compete on the leaderboard

## ✨ Features

- 🔒 **Secure SQL Console**: Read-only database access with query validation
- 🎯 **Clue-Based Progression**: SQL queries help investigate, but only correct clue submissions advance you
- ⏰ **Timed Final Stage**: 10-minute countdown with critical 5-minute window
- 📊 **Leaderboard**: Teams ranked by highest level reached, then fastest time
- 🎨 **Story-Driven**: Immersive narrative with twists and turns
- 📝 **Query Logging**: All SQL queries are logged for analysis

## 🛠️ Tech Stack

- **Frontend**: Streamlit
- **Backend**: Python 3.13+ with SQLAlchemy
- **Database**: PostgreSQL on Neon.tech
  - Read-only connection for user SQL queries
  - Write-enabled connection for game state management
- **Deployment**: Streamlit Cloud

## 📋 Prerequisites

- Python 3.13+
- [uv](https://github.com/astral-sh/uv) package manager
- Neon.tech PostgreSQL database account
- Streamlit Cloud account (for deployment)

## 🚀 Local Setup

### 1. Install Dependencies

```bash
uv sync
```

This will create a virtual environment and install all required dependencies.

### 2. Database Setup

#### Create Database Schema

1. Connect to your Neon database using your preferred PostgreSQL client
2. Run the schema initialization script:

```bash
# Using psql
psql "your-connection-string" -f database/schema.sql
```

Or execute the contents of `database/schema.sql` in your database client.

#### Seed Game Data

1. **Important**: Edit `database/seed_data.sql` and replace the placeholder answers with your actual expected clues:
   - Update `expected_clue` values for questions 1-5
   - Update `expected_clue` values for final challenges 1-2

2. Run the seed data script:

```bash
psql "your-connection-string" -f database/seed_data.sql
```

Or execute the contents in your database client.

#### Database Connection Strings

You'll need **two** connection strings from Neon:

1. **Read-only connection** (`DB_URL`): For executing user SQL queries
   - Use the read-only endpoint from Neon dashboard
   - This connection should have SELECT permissions only

2. **Write-enabled connection** (`DB_URL_WRITE`): For storing game state
   - Use the write-enabled endpoint from Neon dashboard
   - This connection needs INSERT, UPDATE permissions

### 3. Configure Secrets

Create or update `.streamlit/secrets.toml`:

```toml
# Read-only connection: For executing user SQL queries
DB_URL = "postgresql://user:password@readonly-endpoint.region.aws.neon.tech/dbname?sslmode=require"

# Write-enabled connection: For storing game state, sessions, clues, etc.
DB_URL_WRITE = "postgresql://user:password@write-endpoint.region.aws.neon.tech/dbname?sslmode=require"
```

**Important**: 
- Replace with your actual Neon connection strings
- Use the read-only endpoint for `DB_URL`
- Use the write-enabled endpoint for `DB_URL_WRITE`
- Never commit `secrets.toml` to version control (it's in `.gitignore`)

### 4. Run the Application

```bash
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`.

## 🎯 Game Flow

1. **Registration** (`pages/00_register.py`): Teams register with unique team names
2. **Story Intro** (`pages/01_story_intro.py`): Introduction to the game story
3. **Questions** (`pages/02_question.py`): Solve Q1-Q5 using SQL console and clue submission
4. **Story Twist** (`pages/03_story_twist.py`): Plot twist after completing all questions
5. **Final Stage** (`pages/04_final_stage.py`): Timed final challenge (10 minutes, 5-minute window)
6. **Results** (`pages/05_results.py`): Win/lose outcome and statistics
7. **Leaderboard** (`pages/06_leaderboard.py`): Team rankings

## 🗄️ Database Tables

The game uses the following tables in the `Sample` database:

- `blueprint_integrity_report` - Blueprint integrity and validation data
- `core_diagnostics_log` - System diagnostics and logging information
- `di_file_registry` - File registry and metadata
- `override_protocol_matrix` - Override protocol configurations
- `power_subsystems_map` - Power subsystem mappings and configurations
- `security_event_archive` - Security event logs and archives
- `system_config_index` - System configuration parameters and settings

Players will query these tables to find clues hidden in the data.

## 📁 Project Structure

```
.
├── app.py                      # Main entry point
├── pages/                      # Streamlit pages
│   ├── 00_register.py         # Team registration
│   ├── 01_story_intro.py      # Story introduction
│   ├── 02_question.py         # Question page (Q1-Q5)
│   ├── 03_story_twist.py      # Story twist
│   ├── 04_final_stage.py      # Final timed challenge
│   ├── 05_results.py          # Results page
│   └── 06_leaderboard.py      # Leaderboard
├── utils/                      # Utility modules
│   ├── db_connections.py      # Database connection management
│   ├── query_validator.py     # SQL query validation
│   ├── game_logic.py          # Game state and logic
│   ├── story_content.py       # Story text content
│   └── database_info.py       # Database table information
├── database/                   # Database scripts
│   ├── schema.sql             # Database schema
│   └── seed_data.sql          # Seed data (questions, challenges)
├── .streamlit/
│   └── secrets.toml           # Database credentials (gitignored)
├── pyproject.toml             # Project dependencies (uv)
├── requirements.txt           # Requirements for Streamlit Cloud
└── README.md                  # This file
```

## 🔒 Security Features

- **Read-only SQL connection**: User queries execute on read-only database
- **Query validation**: Blocks INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE, GRANT, REVOKE, CALL, DO
- **Statement timeout**: 3-second limit on all queries
- **Separate connections**: Read-only for queries, write-enabled for game state (never executes user SQL)
- **Server-authoritative timestamps**: Final stage timing validated server-side

## 🚀 Deployment to Streamlit Cloud

### 1. Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit: Operation Data Detective"
git branch -M main
git remote add origin <your-github-repo-url>
git push -u origin main
```

### 2. Deploy on Streamlit Cloud

1. Go to [Streamlit Cloud](https://streamlit.io/cloud)
2. Sign in with your GitHub account
3. Click "New app"
4. Select your repository and branch
5. Set the main file path to `app.py`
6. Click "Deploy"

### 3. Configure Secrets in Streamlit Cloud

1. In your Streamlit Cloud app settings, go to "Secrets"
2. Add the following secrets:

```toml
DB_URL = "postgresql://user:password@readonly-endpoint.region.aws.neon.tech/dbname?sslmode=require"
DB_URL_WRITE = "postgresql://user:password@write-endpoint.region.aws.neon.tech/dbname?sslmode=require"
```

Replace with your actual Neon connection strings.

### 4. Initialize Database

After deployment, make sure to:
1. Run `database/schema.sql` on your Neon database
2. Run `database/seed_data.sql` with your actual clues

## 🎮 Game Rules

### Question Rounds (Q1-Q5)
- Users can run unlimited SELECT queries
- SQL correctness does NOT matter for progression
- Progress depends ONLY on correct clue submission
- Clue comparison is case-insensitive and whitespace-trimmed
- On correct clue: advance to next question
- On incorrect clue: stay on same page with error message

### Final Stage
- Triggered only after all 5 clues are correct
- 10-minute countdown timer (server-authoritative)
- 2 final clues must be submitted
- **Both clues must be submitted within the first 5 minutes to win**
- Game ends when:
  - Both clues correct within window → WIN
  - Time expires without correct clues → LOSE

### Scoring
- Reaching Q1..Q5 gives progression
- Final challenge success = automatic win
- If no team wins: higher progression wins
- If tie: earlier completion time wins

## 🐛 Troubleshooting

### Connection Errors
- Verify both `DB_URL` and `DB_URL_WRITE` in secrets are correct
- Ensure you're using the correct endpoints (read-only vs write-enabled)
- Check that database credentials are valid

### Query Timeout
- Queries are limited to 3 seconds
- Optimize queries with proper WHERE clauses
- Use LIMIT to restrict result sets

### Game State Issues
- Check that database schema is initialized
- Verify seed data is populated
- Ensure write connection has proper permissions

### Session Issues
- Clear browser cache and cookies
- Restart Streamlit app
- Check that session state is persisting

## 📝 Development Notes

- **Session State**: Uses `st.session_state` to track team_id, session_id, and team_name
- **Page Routing**: Uses `st.switch_page()` for navigation
- **Query Logging**: All SQL queries are logged to `query_log` table
- **Clue Validation**: Case-insensitive, whitespace-trimmed comparison
- **Timer**: Final stage timer auto-refreshes every second

## 📄 License

This project is provided as-is for educational and development purposes.

## 🤝 Contributing

This is a game project. For modifications, ensure:
- Database schema changes are reflected in `schema.sql`
- New questions/challenges are added to `seed_data.sql`
- Security validations remain in place
- Both database connections are properly configured
