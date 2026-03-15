from typing import Dict, List, Optional, Any, Type, Tuple
import pandas as pd
import numpy as np
from collections import defaultdict

from models.process import Process
from algorithms.base import SchedulingAlgorithm
from algorithms.fcfs import FCFSScheduler
from algorithms.sjf import SJFScheduler, SRTFScheduler
from algorithms.round_robin import RoundRobinScheduler
from algorithms.priority import PriorityScheduler, PreemptivePriorityScheduler
from algorithms.mlfq import MLFQScheduler
from simulation.metrics import calculate_metrics


class SimulationEngine:
    """
    Core simulation engine that manages the CPU scheduling simulation.
    """
    
    def __init__(self):
        # Available algorithms
        self.available_algorithms = {
            'fcfs': FCFSScheduler,
            'sjf': SJFScheduler,
            'srtf': SRTFScheduler,
            'priority': PriorityScheduler,
            'priority_preemptive': PreemptivePriorityScheduler,
            'round_robin': RoundRobinScheduler,
            'mlfq': MLFQScheduler
        }
        
        # Default to FCFS
        self.current_algorithm = FCFSScheduler()
        
        # Simulation controls
        self.is_running = False
        self.is_paused = False
        self.step_by_step = False
        
        # Simulation history for all algorithm runs
        self.algorithm_history = {}
        
        # For auto-suggestion feature
        self.workload_characteristics = {
            'avg_burst_time': 0,
            'burst_time_variance': 0,
            'avg_priority': 0,
            'priority_variance': 0,
            'process_arrival_pattern': 'uniform'  # 'uniform', 'burst', 'sporadic'
        }
    
    def set_algorithm(self, algorithm_key: str, **kwargs) -> None:
        """
        Set the current scheduling algorithm.
        
        Args:
            algorithm_key: Key of the algorithm to use
            **kwargs: Additional parameters for algorithm initialization
        """
        if algorithm_key not in self.available_algorithms:
            raise ValueError(f"Unknown algorithm: {algorithm_key}")
        
        # Save current state if we were running a simulation
        if self.is_running and not self.is_paused:
            self._save_current_algorithm_state()
        
        # Initialize the new algorithm
        self.current_algorithm = self.available_algorithms[algorithm_key](**kwargs)
        
        # Transfer processes to the new algorithm
        if hasattr(self, '_saved_processes'):
            for process in self._saved_processes:
                self.current_algorithm.add_process(process)
    
    def _save_current_algorithm_state(self) -> None:
        """Save the current state of the algorithm for later comparison."""
        algo_name = self.current_algorithm.name
        self.algorithm_history[algo_name] = {
            'execution_history': self.current_algorithm.execution_history.copy(),
            'metrics': calculate_metrics(self.current_algorithm)
        }
        self._saved_processes = self.current_algorithm.all_processes.copy()
    
    def add_process(self, name: str, arrival_time: int, burst_time: int, priority: int = 0) -> Process:
        """
        Add a new process to the simulation.
        
        Args:
            name: Process name
            arrival_time: Arrival time
            burst_time: CPU burst time
            priority: Priority (higher value = higher priority)
            
        Returns:
            The created Process object
        """
        process = Process.create(name, arrival_time, burst_time, priority)
        self.current_algorithm.add_process(process)
        
        # Update workload characteristics
        self._update_workload_characteristics()
        
        return process
    
    def remove_process(self, process_id: str) -> bool:
        """Remove a process from the simulation."""
        result = self.current_algorithm.remove_process(process_id)
        if result:
            self._update_workload_characteristics()
        return result
    
    def update_process(self, process_id: str, **kwargs) -> bool:
        """Update a process's attributes."""
        result = self.current_algorithm.update_process(process_id, **kwargs)
        if result and ('burst_time' in kwargs or 'priority' in kwargs):
            self._update_workload_characteristics()
        return result
    
    def start_simulation(self) -> None:
        """Start or resume the simulation."""
        self.is_running = True
        self.is_paused = False
    
    def pause_simulation(self) -> None:
        """Pause the simulation."""
        self.is_paused = True
    
    def reset_simulation(self) -> None:
        """Reset the simulation to its initial state."""
        self.current_algorithm.reset()
        self.is_running = False
        self.is_paused = False
    
    def step_simulation(self) -> Tuple[Optional[Process], int]:
        """
        Execute a single step of the simulation.
        
        Returns:
            Tuple of (executed_process, execution_time)
        """
        return self.current_algorithm.step()
    
    def run_to_completion(self) -> None:
        """Run the simulation until all processes are complete."""
        while not self.current_algorithm.is_simulation_complete():
            self.current_algorithm.step()
    
    def get_current_state(self) -> Dict[str, Any]:
        """Get the current state of the simulation."""
        return self.current_algorithm.get_current_state()
    
    def get_execution_history(self) -> List[Dict[str, Any]]:
        """Get the execution history of the current algorithm."""
        return self.current_algorithm.execution_history
    
    def get_metrics(self) -> Dict[str, float]:
        """Calculate and return performance metrics for the current algorithm."""
        return calculate_metrics(self.current_algorithm)
    
    def compare_algorithms(self) -> Dict[str, Dict[str, Any]]:
        """Compare the performance of all algorithms that have been run."""
        results = {}
        
        # Add current algorithm if it's running
        if self.is_running:
            algo_name = self.current_algorithm.name
            results[algo_name] = {
                'metrics': calculate_metrics(self.current_algorithm)
            }
        
        # Add historical algorithms
        for algo_name, data in self.algorithm_history.items():
            if algo_name not in results:
                results[algo_name] = {
                    'metrics': data['metrics']
                }
        
        return results
    
    def suggest_algorithm(self) -> str:
        """
        Suggest the best algorithm based on workload characteristics.
        This is a simple heuristic and could be improved with more sophisticated analysis.
        """
        # Get workload characteristics
        avg_burst = self.workload_characteristics['avg_burst_time']
        burst_variance = self.workload_characteristics['burst_time_variance']
        priority_variance = self.workload_characteristics['priority_variance']
        arrival_pattern = self.workload_characteristics['process_arrival_pattern']
        
        # Simple heuristic rules for algorithm suggestion
        if burst_variance > 5 and avg_burst < 10:
            # Highly variable short bursts - SJF or SRTF works well
            return 'srtf'
        elif priority_variance > 3:
            # Significant difference in priorities
            return 'priority_preemptive'
        elif arrival_pattern == 'burst':
            # Processes arrive in bursts - Round Robin is fair
            return 'round_robin'
        elif avg_burst > 15:
            # Long running processes - MLFQ provides good balance
            return 'mlfq'
        else:
            # Default to Round Robin for balanced performance
            return 'round_robin'
    
    def _update_workload_characteristics(self) -> None:
        """
        Update workload characteristics based on current processes.
        These are used for algorithm suggestions.
        """
        processes = self.current_algorithm.all_processes
        if not processes:
            return
        
        # Calculate burst time statistics
        burst_times = [p.burst_time for p in processes]
        self.workload_characteristics['avg_burst_time'] = np.mean(burst_times)
        self.workload_characteristics['burst_time_variance'] = np.var(burst_times) if len(burst_times) > 1 else 0
        
        # Calculate priority statistics
        priorities = [p.priority for p in processes]
        self.workload_characteristics['avg_priority'] = np.mean(priorities)
        self.workload_characteristics['priority_variance'] = np.var(priorities) if len(priorities) > 1 else 0
        
        # Analyze arrival pattern
        arrivals = [p.arrival_time for p in processes]
        if len(arrivals) > 3:
            diffs = [arrivals[i+1] - arrivals[i] for i in range(len(arrivals)-1)]
            if np.var(diffs) > 10:
                self.workload_characteristics['process_arrival_pattern'] = 'sporadic'
            elif max(diffs) - min(diffs) < 3:
                self.workload_characteristics['process_arrival_pattern'] = 'burst'
            else:
                self.workload_characteristics['process_arrival_pattern'] = 'uniform'
