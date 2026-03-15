"""
Database connection and utilities for the CPU Scheduling Simulator.
"""
import os
import traceback
from sqlalchemy import create_engine
from sqlalchemy import MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, scoped_session

# Get database URL from environment variables
DATABASE_URL = os.environ.get('DATABASE_URL')

# Create SQLAlchemy engine, session factory, and base class
engine = None
session_factory = None
Session = None
Base = declarative_base()

if DATABASE_URL:
    try:
        # Create engine
        engine = create_engine(DATABASE_URL)
        
        # Create session factory
        session_factory = sessionmaker(bind=engine)
        Session = scoped_session(session_factory)
        
        print("Database connection initialized successfully.")
    except Exception as e:
        print(f"Error initializing database connection: {e}")
        traceback.print_exc()
else:
    print("DATABASE_URL environment variable not set. Database functionality will be disabled.")

def get_session():
    """Get a new database session."""
    if Session:
        return Session()
    raise Exception("Database not properly initialized. Check DATABASE_URL environment variable.")

def init_db():
    """Initialize database tables."""
    if engine:
        try:
            # Import all models to ensure they're registered with Base
            from database.models import SimulationRun, ProcessRecord, ExecutionStep, SavedWorkload
            
            # Create tables
            Base.metadata.create_all(engine)
            print("Database tables created successfully.")
            return True
        except Exception as e:
            print(f"Error creating database tables: {e}")
            traceback.print_exc()
            return False
    else:
        print("Database engine not available. Tables not created.")
        return False