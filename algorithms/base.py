from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Tuple, Any
import pandas as pd

from models.process import Process, ProcessState

class SchedulingAlgorithm(ABC):
    """Base abstract class for CPU scheduling algorithms."""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.current_time = 0
        self.current_process: Optional[Process] = None
        self.execution_history: List[Dict[str, Any]] = []
        self.ready_queue: List[Process] = []
        self.all_processes: List[Process] = []
        
    @abstractmethod
    def select_next_process(self) -> Optional[Process]:
        """
        Select the next process to execute based on the scheduling algorithm.
        Returns None if no process is available to run.
        """
        pass
    
    def add_process(self, process: Process) -> None:
        """Add a new process to the simulation."""
        self.all_processes.append(process)
        if process.arrival_time <= self.current_time:
            process.state = ProcessState.READY
            self.ready_queue.append(process)
    
    def remove_process(self, process_id: str) -> bool:
        """Remove a process from the simulation by ID."""
        for i, process in enumerate(self.all_processes):
            if process.pid == process_id:
                if process in self.ready_queue:
                    self.ready_queue.remove(process)
                del self.all_processes[i]
                return True
        return False
    
    def update_process(self, process_id: str, **kwargs) -> bool:
        """Update properties of a process by ID."""
        for process in self.all_processes:
            if process.pid == process_id:
                for key, value in kwargs.items():
                    if hasattr(process, key):
                        setattr(process, key, value)
                return True
        return False
    
    def step(self) -> Tuple[Optional[Process], int]:
        """
        Execute one step of the simulation.
        
        Returns:
            Tuple containing the executed process and the execution time
        """
        # Check if new processes have arrived
        self._check_arrivals()
        
        # If there's a process still running, continue with it
        if self.current_process and not self.current_process.is_completed:
            executed_process = self.current_process
        else:
            # Get the next process to execute
            executed_process = self.select_next_process()
            self.current_process = executed_process
        
        # If no process available, just increment time
        if executed_process is None:
            self._record_history(None, 1)
            self.current_time += 1
            return None, 1
        
        # Execute the process for 1 time unit
        execution_time = executed_process.execute(self.current_time)
        
        # Record execution in history
        self._record_history(executed_process, execution_time)
        
        # Update simulation time
        self.current_time += execution_time
        
        # If process completed, remove from ready queue
        if executed_process.is_completed:
            if executed_process in self.ready_queue:
                self.ready_queue.remove(executed_process)
            self.current_process = None
        
        return executed_process, execution_time
    
    def reset(self) -> None:
        """Reset the simulation to its initial state."""
        self.current_time = 0
        self.current_process = None
        self.execution_history = []
        self.ready_queue = []
        
        # Reset all processes
        for process in self.all_processes:
            process.reset()
    
    def _check_arrivals(self) -> None:
        """Check for new process arrivals at the current time."""
        for process in self.all_processes:
            if (process.state == ProcessState.NEW and 
                process.arrival_time <= self.current_time and
                process not in self.ready_queue):
                process.state = ProcessState.READY
                self.ready_queue.append(process)
    
    def _record_history(self, process: Optional[Process], duration: int) -> None:
        """Record a step in the execution history."""
        self.execution_history.append({
            'time': self.current_time,
            'duration': duration,
            'process_id': process.pid if process else None,
            'process_name': process.name if process else 'Idle',
            'state': process.state.value if process else 'Idle'
        })
    
    def get_execution_history_df(self) -> pd.DataFrame:
        """Return execution history as a DataFrame for visualization."""
        return pd.DataFrame(self.execution_history)
    
    def is_simulation_complete(self) -> bool:
        """Check if all processes are completed."""
        return all(p.is_completed for p in self.all_processes) and len(self.all_processes) > 0
    
    def get_current_state(self) -> Dict[str, Any]:
        """Get the current state of the simulation."""
        return {
            'time': self.current_time,
            'current_process': self.current_process.to_dict() if self.current_process else None,
            'ready_queue': [p.to_dict() for p in self.ready_queue],
            'all_processes': [p.to_dict() for p in self.all_processes]
        }
