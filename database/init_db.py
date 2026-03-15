"""
Database initialization script for CPU Scheduling Simulator.
"""
import os
from database.connection import init_db, engine
from database.models import SimulationRun, ProcessRecord, ExecutionStep, SavedWorkload

def initialize_database():
    """Initialize the database and create tables."""
    print("Initializing database...")
    if not engine:
        print("Error: Database engine not available. Check DATABASE_URL environment variable.")
        return False
    
    # Create tables
    success = init_db()
    
    if success:
        print("Database tables created successfully.")
        return True
    else:
        print("Failed to create database tables.")
        return False

def create_predefined_workloads():
    """Create predefined workloads for users to experiment with."""
    from database.repository import save_workload, get_saved_workloads
    
    # Check if we already have some predefined workloads
    existing = get_saved_workloads()
    predefined_count = sum(1 for w in existing if w.get('is_predefined', False))
    
    if predefined_count > 0:
        print(f"Found {predefined_count} existing predefined workloads.")
        return
    
    print("Creating predefined workloads...")
    
    # Interactive System Workload
    interactive_processes = [
        {
            'name': 'Text Editor',
            'arrival_time': 0,
            'burst_time': 3,
            'priority': 3
        },
        {
            'name': 'Web Browser',
            'arrival_time': 1,
            'burst_time': 5,
            'priority': 2
        },
        {
            'name': 'Music Player',
            'arrival_time': 2,
            'burst_time': 2,
            'priority': 1
        },
        {
            'name': 'File Manager',
            'arrival_time': 4,
            'burst_time': 1,
            'priority': 3
        },
        {
            'name': 'Email Client',
            'arrival_time': 6,
            'burst_time': 4,
            'priority': 2
        }
    ]
    
    save_workload(
        name="Interactive System",
        processes=interactive_processes,
        description="A typical workload for an interactive desktop system with multiple applications",
        is_predefined=True
    )
    
    # Batch Processing Workload
    batch_processes = [
        {
            'name': 'Data Import',
            'arrival_time': 0,
            'burst_time': 8,
            'priority': 2
        },
        {
            'name': 'Calculation',
            'arrival_time': 0,
            'burst_time': 12,
            'priority': 3
        },
        {
            'name': 'Report Gen',
            'arrival_time': 0,
            'burst_time': 6,
            'priority': 1
        },
        {
            'name': 'Backup',
            'arrival_time': 5,
            'burst_time': 10,
            'priority': 1
        }
    ]
    
    save_workload(
        name="Batch Processing",
        processes=batch_processes,
        description="Long-running batch processing tasks with minimal interactivity",
        is_predefined=True
    )
    
    # Mixed Workload
    mixed_processes = [
        {
            'name': 'System Service',
            'arrival_time': 0,
            'burst_time': 2,
            'priority': 5
        },
        {
            'name': 'User App 1',
            'arrival_time': 1,
            'burst_time': 4,
            'priority': 3
        },
        {
            'name': 'Background 1',
            'arrival_time': 2,
            'burst_time': 8,
            'priority': 1
        },
        {
            'name': 'User App 2',
            'arrival_time': 3,
            'burst_time': 3,
            'priority': 3
        },
        {
            'name': 'Background 2',
            'arrival_time': 5,
            'burst_time': 7,
            'priority': 1
        },
        {
            'name': 'System Update',
            'arrival_time': 7,
            'burst_time': 6,
            'priority': 4
        }
    ]
    
    save_workload(
        name="Mixed Workload",
        processes=mixed_processes,
        description="Mix of interactive applications and background services",
        is_predefined=True
    )
    
    print("Predefined workloads created successfully.")

if __name__ == "__main__":
    if initialize_database():
        create_predefined_workloads()