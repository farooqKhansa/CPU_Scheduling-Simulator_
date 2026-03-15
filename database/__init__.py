"""
Database module for CPU Scheduling Simulator.
This module initializes the database and provides access to the repository.
"""
from database.connection import init_db
from database.repository import (
    save_simulation_run,
    get_simulation_runs,
    get_simulation_details,
    save_workload,
    get_saved_workloads,
    delete_workload,
    delete_simulation
)

# Initialize database on import
from database.init_db import initialize_database, create_predefined_workloads

# Initialize database and create predefined workloads
if initialize_database():
    create_predefined_workloads()