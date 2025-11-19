"""
Database connection management for Operation Data Detective.

Provides two separate connections:
- Read-only: For executing user SQL queries
- Write-enabled: For storing game state, sessions, clues, etc.
"""
import streamlit as st
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine


# Cache engines in Streamlit session state
@st.cache_resource
def get_read_engine() -> Engine:
    """
    Get read-only database engine for user SQL queries.
    This connection should NEVER be used for writes.
    """
    if "DB_URL" not in st.secrets:
        raise ValueError("DB_URL not found in Streamlit secrets. Please configure the read-only database connection.")
    
    db_url = st.secrets["DB_URL"]
    
    engine = create_engine(
        db_url,
        pool_pre_ping=True,  # Verify connections before using
        pool_size=5,
        max_overflow=10
    )
    
    return engine


@st.cache_resource
def get_write_engine() -> Engine:
    """
    Get write-enabled database engine for game state management.
    This connection should NEVER execute user-provided SQL.
    """
    if "DB_URL_WRITE" not in st.secrets:
        raise ValueError("DB_URL_WRITE not found in Streamlit secrets. Please configure the write-enabled database connection.")
    
    db_url = st.secrets["DB_URL_WRITE"]
    
    engine = create_engine(
        db_url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10
    )
    
    return engine


def execute_read_query(query: str, engine: Engine):
    """
    Execute a read-only query using the read engine.
    This is a helper function for executing user queries.
    """
    from sqlalchemy import text
    
    with engine.connect() as conn:
        # Set statement timeout to 3000ms (3 seconds)
        conn.execute(text("SET statement_timeout = '3000'"))
        
        # Execute the query
        result = conn.execute(text(query))
        
        # Fetch all results
        rows = result.fetchall()
        columns = result.keys()
        
        return rows, columns

