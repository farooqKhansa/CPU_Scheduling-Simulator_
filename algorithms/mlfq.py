from typing import Optional, List, Dict, Any
from collections import deque

from models.process import Process, ProcessState
from algorithms.base import SchedulingAlgorithm


class MLFQScheduler(SchedulingAlgorithm):
    """
    Multi-Level Feedback Queue (MLFQ) scheduling algorithm.
    
    MLFQ uses multiple queues with different priorities and time slices.
    - Processes start in the highest priority queue
    - If a process uses its time quantum, it moves to a lower priority queue
    - If a process blocks for I/O, it stays in the same queue
    - Periodically, all processes are moved to the highest priority queue (aging mechanism)
    """
    
    def __init__(self, num_queues: int = 3, base_quantum: int = 2, quantum_multiplier: int = 2):
        name = f"Multi-Level Feedback Queue ({num_queues} levels)"
        
        description = (
            "Multi-Level Feedback Queue (MLFQ) combines multiple scheduling techniques to balance "
            "between responsiveness and throughput. Processes start in the highest priority queue "
            "with a short time quantum. If a process uses its full time quantum, it's moved to a "
            "lower priority queue with a larger time quantum. This favors short interactive processes "
            "while still ensuring progress for long CPU-bound processes. MLFQ also includes "
            "mechanisms to prevent starvation, such as periodic boosting of all processes to "
            "the highest queue."
        )
        
        super().__init__(name=name, description=description)
        
        self.num_queues = num_queues
        self.base_quantum = base_quantum
        self.quantum_multiplier = quantum_multiplier
        
        # Initialize queues - each queue has different priority and time quantum
        self.queues = []
        for i in range(num_queues):
            quantum = base_quantum * (quantum_multiplier ** i)
            self.queues.append({
                'level': i,
                'quantum': quantum,
                'processes': []
            })
            
        self.current_queue_idx = 0
        self.current_quantum_used = 0
        self.aging_interval = 50  # Time units after which all processes move to top queue
        self.last_aging_time = 0
    
    def add_process(self, process: Process) -> None:
        """Add process to the simulation and place it in the highest priority queue."""
        super().add_process(process)
        
        # New processes go to the highest priority queue (queue 0)
        process.queue_level = 0
        process.time_quantum = self.queues[0]['quantum']
        
        # Make sure the process is in the right queue
        self._update_process_queue_assignment(process)
    
    def select_next_process(self) -> Optional[Process]:
        """
        Select the next process based on MLFQ policy.
        Check queues from highest to lowest priority and select the first process found.
        """
        # Check if it's time for aging (boost all processes to top queue)
        if self.current_time - self.last_aging_time >= self.aging_interval:
            self._apply_aging()
        
        # If we have a current process that hasn't used its full time quantum,
        # continue with it
        if (self.current_process and 
            not self.current_process.is_completed and 
            self.current_quantum_used < self.current_process.time_quantum):
            return self.current_process
        
        # Otherwise, find the highest priority queue with ready processes
        for queue in self.queues:
            if queue['processes']:
                # Get the first process from this queue (FIFO within each queue)
                next_process = queue['processes'][0]
                self.current_queue_idx = queue['level']
                self.current_quantum_used = 0
                return next_process
        
        # No process found in any queue
        return None
    
    def step(self):
        """
        Execute one step of the MLFQ simulation.
        """
        # Check for new process arrivals and update queue assignments
        self._check_arrivals()
        
        # Select the next process to execute
        next_process = self.select_next_process()
        
        # If there's no process to run
        if next_process is None:
            self._record_history(None, 1)
            self.current_time += 1
            return None, 1
        
        # If we're switching to a new process
        if self.current_process != next_process:
            # If current process exists and isn't completed, demote it to a lower queue
            if (self.current_process and 
                not self.current_process.is_completed and 
                self.current_quantum_used >= self.current_process.time_quantum):
                self._demote_process(self.current_process)
            
            self.current_process = next_process
            self.current_quantum_used = 0
        
        # Execute the process for 1 time unit
        execution_time = 1
        actual_execution = self.current_process.execute(self.current_time, execution_time)
        
        self.current_quantum_used += actual_execution
        
        # Record the execution in history
        self._record_history(self.current_process, actual_execution)
        
        # Update simulation time
        self.current_time += actual_execution
        
        # If process completed, remove it from its queue
        if self.current_process.is_completed:
            queue = self.queues[self.current_process.queue_level]
            if self.current_process in queue['processes']:
                queue['processes'].remove(self.current_process)
            if self.current_process in self.ready_queue:
                self.ready_queue.remove(self.current_process)
            self.current_process = None
            self.current_quantum_used = 0
        
        # If process used its entire quantum, it will be demoted in the next step
        
        return self.current_process, actual_execution
    
    def _check_arrivals(self) -> None:
        """Check for new processes and add them to the top queue."""
        for process in self.all_processes:
            if (process.state == ProcessState.NEW and 
                process.arrival_time <= self.current_time and
                process not in self.ready_queue):
                process.state = ProcessState.READY
                process.queue_level = 0
                process.time_quantum = self.queues[0]['quantum']
                self.ready_queue.append(process)
                self.queues[0]['processes'].append(process)
    
    def _demote_process(self, process: Process) -> None:
        """Move a process to a lower priority queue after it uses its time quantum."""
        # Remove process from current queue
        current_level = process.queue_level
        if process in self.queues[current_level]['processes']:
            self.queues[current_level]['processes'].remove(process)
        
        # Move to next lower level if not already at lowest
        new_level = min(current_level + 1, self.num_queues - 1)
        process.queue_level = new_level
        process.time_quantum = self.queues[new_level]['quantum']
        
        # Add to the new queue
        self.queues[new_level]['processes'].append(process)
    
    def _apply_aging(self) -> None:
        """
        Apply aging mechanism to prevent starvation.
        Move all processes to the top queue.
        """
        # Move all processes to the highest priority queue
        for i in range(1, self.num_queues):
            for process in list(self.queues[i]['processes']):
                # Remove from current queue
                self.queues[i]['processes'].remove(process)
                
                # Update process attributes
                process.queue_level = 0
                process.time_quantum = self.queues[0]['quantum']
                
                # Add to top queue
                self.queues[0]['processes'].append(process)
        
        self.last_aging_time = self.current_time
    
    def _update_process_queue_assignment(self, process: Process) -> None:
        """Ensure a process is in the correct queue based on its queue_level attribute."""
        # First, remove from any queues it might be in
        for queue in self.queues:
            if process in queue['processes']:
                queue['processes'].remove(process)
        
        # Add to the correct queue
        level = process.queue_level
        if 0 <= level < self.num_queues:
            self.queues[level]['processes'].append(process)
    
    def reset(self) -> None:
        """Reset the simulation state."""
        super().reset()
        
        # Clear all queues
        for queue in self.queues:
            queue['processes'] = []
        
        self.current_queue_idx = 0
        self.current_quantum_used = 0
        self.last_aging_time = 0
        
        # Reset process queue assignments
        for process in self.all_processes:
            process.queue_level = 0
            process.time_quantum = self.queues[0]['quantum']
    
    def get_current_state(self) -> Dict[str, Any]:
        """Get the current state of the MLFQ simulation including queue information."""
        state = super().get_current_state()
        
        # Add queue information
        queue_info = []
        for queue in self.queues:
            queue_info.append({
                'level': queue['level'],
                'quantum': queue['quantum'],
                'processes': [p.to_dict() for p in queue['processes']]
            })
        
        state['queues'] = queue_info
        return state
