"""
Repository methods for database operations.
"""
import json
import traceback
from typing import List, Dict, Optional

from sqlalchemy.exc import SQLAlchemyError

from database.connection import get_session
from database.models import SimulationRun, ProcessRecord, ExecutionStep, SavedWorkload

def save_simulation_run(algorithm_name: str, 
                       processes: List[Dict],
                       execution_history: List[Dict],
                       metrics: Dict[str, float],
                       description: str = None) -> Optional[int]:
    """
    Save a complete simulation run to the database.
    
    Args:
        algorithm_name: Name of the algorithm used
        processes: List of process dictionaries with their final states
        execution_history: List of execution steps
        metrics: Dictionary of calculated metrics
        description: Optional description of this run
        
    Returns:
        ID of the saved simulation run or None if error
    """
    try:
        session = get_session()
        
        # Create simulation record
        simulation = SimulationRun(
            algorithm_name=algorithm_name,
            description=description,
            avg_waiting_time=metrics.get('avg_waiting_time'),
            avg_turnaround_time=metrics.get('avg_turnaround_time'),
            avg_response_time=metrics.get('avg_response_time'),
            cpu_utilization=metrics.get('cpu_utilization'),
            throughput=metrics.get('throughput')
        )
        
        # Add process records
        for process_data in processes:
            process = ProcessRecord(
                process_id=process_data.get('pid'),
                name=process_data.get('name'),
                arrival_time=process_data.get('arrival_time'),
                burst_time=process_data.get('burst_time'),
                priority=process_data.get('priority'),
                completion_time=process_data.get('completion_time'),
                waiting_time=process_data.get('waiting_time'),
                turnaround_time=process_data.get('turnaround_time'),
                response_time=process_data.get('response_time'),
                state=process_data.get('state')
            )
            simulation.processes.append(process)
        
        # Add execution steps
        for step_data in execution_history:
            step = ExecutionStep(
                time=step_data.get('time'),
                duration=step_data.get('duration'),
                process_id=step_data.get('process_id'),
                process_name=step_data.get('process_name'),
                state=step_data.get('state')
            )
            simulation.execution_steps.append(step)
        
        # Save to database
        session.add(simulation)
        session.commit()
        
        simulation_id = simulation.id
        session.close()
        
        return simulation_id
        
    except Exception as e:
        print(f"Error saving simulation run: {e}")
        traceback.print_exc()
        
        try:
            session.rollback()
            session.close()
        except:
            pass
            
        return None


def get_simulation_runs(limit: int = 10) -> List[Dict]:
    """
    Get a list of saved simulation runs.
    
    Args:
        limit: Maximum number of runs to retrieve
        
    Returns:
        List of simulation run dictionaries
    """
    try:
        session = get_session()
        
        # Query simulations with limit, ordered by most recent first
        simulations = session.query(SimulationRun).order_by(
            SimulationRun.timestamp.desc()
        ).limit(limit).all()
        
        # Convert to dictionaries
        result = [sim.to_dict() for sim in simulations]
        
        session.close()
        return result
        
    except Exception as e:
        print(f"Error retrieving simulation runs: {e}")
        traceback.print_exc()
        
        try:
            session.close()
        except:
            pass
            
        return []


def get_simulation_details(simulation_id: int) -> Optional[Dict]:
    """
    Get detailed information about a specific simulation run.
    
    Args:
        simulation_id: ID of the simulation run
        
    Returns:
        Dictionary with simulation details or None if not found
    """
    try:
        session = get_session()
        
        # Get simulation record
        simulation = session.query(SimulationRun).filter(
            SimulationRun.id == simulation_id
        ).first()
        
        if not simulation:
            session.close()
            return None
        
        # Get associated processes and execution steps
        processes = [p.to_dict() for p in simulation.processes]
        execution_steps = [s.to_dict() for s in simulation.execution_steps]
        
        # Create result dictionary
        result = simulation.to_dict()
        result['processes'] = processes
        result['execution_steps'] = execution_steps
        
        session.close()
        return result
        
    except Exception as e:
        print(f"Error retrieving simulation details: {e}")
        traceback.print_exc()
        
        try:
            session.close()
        except:
            pass
            
        return None


def save_workload(name: str, processes: List[Dict], description: str = None, is_predefined: bool = False) -> Optional[int]:
    """
    Save a collection of processes as a named workload.
    
    Args:
        name: Name of the workload
        processes: List of process dictionaries
        description: Optional description
        is_predefined: Whether this is a predefined workload
        
    Returns:
        ID of the saved workload or None if error
    """
    try:
        session = get_session()
        
        # Create workload record
        workload = SavedWorkload(
            name=name,
            description=description,
            is_predefined=is_predefined
        )
        
        # Set processes data
        workload.set_processes(processes)
        
        # Save to database
        session.add(workload)
        session.commit()
        
        workload_id = workload.id
        session.close()
        
        return workload_id
        
    except Exception as e:
        print(f"Error saving workload: {e}")
        traceback.print_exc()
        
        try:
            session.rollback()
            session.close()
        except:
            pass
            
        return None


def get_saved_workloads() -> List[Dict]:
    """
    Get all saved workloads.
    
    Returns:
        List of workload dictionaries
    """
    try:
        session = get_session()
        
        # Query all workloads ordered by predefined first, then by name
        workloads = session.query(SavedWorkload).order_by(
            SavedWorkload.is_predefined.desc(),
            SavedWorkload.name
        ).all()
        
        # Convert to dictionaries
        result = [wl.to_dict() for wl in workloads]
        
        session.close()
        return result
        
    except Exception as e:
        print(f"Error retrieving workloads: {e}")
        traceback.print_exc()
        
        try:
            session.close()
        except:
            pass
            
        return []


def delete_workload(workload_id: int) -> bool:
    """
    Delete a saved workload.
    
    Args:
        workload_id: ID of the workload to delete
        
    Returns:
        True if deleted successfully, False otherwise
    """
    try:
        session = get_session()
        
        # Get workload
        workload = session.query(SavedWorkload).filter(
            SavedWorkload.id == workload_id
        ).first()
        
        if not workload:
            session.close()
            return False
        
        # Don't allow deleting predefined workloads
        if workload.is_predefined:
            session.close()
            return False
        
        # Delete workload
        session.delete(workload)
        session.commit()
        
        session.close()
        return True
        
    except Exception as e:
        print(f"Error deleting workload: {e}")
        traceback.print_exc()
        
        try:
            session.rollback()
            session.close()
        except:
            pass
            
        return False


def delete_simulation(simulation_id: int) -> bool:
    """
    Delete a simulation run and all associated records.
    
    Args:
        simulation_id: ID of the simulation to delete
        
    Returns:
        True if deleted successfully, False otherwise
    """
    try:
        session = get_session()
        
        # Get simulation
        simulation = session.query(SimulationRun).filter(
            SimulationRun.id == simulation_id
        ).first()
        
        if not simulation:
            session.close()
            return False
        
        # Delete simulation (will cascade to associated records)
        session.delete(simulation)
        session.commit()
        
        session.close()
        return True
        
    except Exception as e:
        print(f"Error deleting simulation: {e}")
        traceback.print_exc()
        
        try:
            session.rollback()
            session.close()
        except:
            pass
            
        return False