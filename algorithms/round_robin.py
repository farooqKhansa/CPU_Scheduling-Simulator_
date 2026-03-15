from typing import Optional, List

from models.process import Process, ProcessState
from algorithms.base import SchedulingAlgorithm


class RoundRobinScheduler(SchedulingAlgorithm):
    """
    Round Robin (RR) scheduling algorithm.
    Each process gets a small unit of CPU time (time quantum), and after this time has elapsed,
    the process is preempted and added to the end of the ready queue.
    """
    
    def __init__(self, time_quantum: int = 2):
        super().__init__(
            name=f"Round Robin (RR) - Time Quantum: {time_quantum}",
            description=(
                f"Round Robin (RR) is a preemptive scheduling algorithm where each process "
                f"gets a fixed time slice called a time quantum (currently {time_quantum} units). "
                f"After the time quantum expires, the process is preempted and added to the "
                f"end of the ready queue. RR provides good response time for interactive "
                f"processes and ensures fairness, as no process waits too long. However, "
                f"it can lead to higher average waiting times and many context switches."
            )
        )
        self.time_quantum = time_quantum
        self.current_quantum_used = 0
    
    def select_next_process(self) -> Optional[Process]:
        """
        Select the next process based on Round Robin policy.
        Processes are selected in a circular order.
        """
        if not self.ready_queue:
            return None
        
        # If we have a current process that hasn't used its full time quantum,
        # continue with it
        if (self.current_process and 
            not self.current_process.is_completed and 
            self.current_quantum_used < self.time_quantum):
            return self.current_process
        
        # Otherwise, select the first process in the ready queue
        # (which follows FIFO order for Round Robin)
        next_process = self.ready_queue[0]
        self.current_quantum_used = 0
        return next_process
    
    def step(self):
        """
        Override step to implement time quantum logic for Round Robin.
        """
        # Check for new process arrivals
        self._check_arrivals()
        
        # If there's no process in the ready queue
        if not self.ready_queue:
            self._record_history(None, 1)
            self.current_time += 1
            return None, 1
        
        # If we're continuing with the current process
        if (self.current_process and 
            not self.current_process.is_completed and 
            self.current_quantum_used < self.time_quantum):
            executed_process = self.current_process
        else:
            # Time to switch to a new process
            if self.current_process and not self.current_process.is_completed:
                # Current process not finished, move it to the end of ready queue
                self.ready_queue.remove(self.current_process)
                self.current_process.state = ProcessState.READY
                self.ready_queue.append(self.current_process)
            
            # Get the next process (first in ready queue for RR)
            executed_process = self.ready_queue[0] if self.ready_queue else None
            self.current_process = executed_process
            self.current_quantum_used = 0
        
        if executed_process is None:
            self._record_history(None, 1)
            self.current_time += 1
            return None, 1
        
        # Determine execution time: either 1 unit or whatever makes us reach the time quantum
        remaining_quantum = self.time_quantum - self.current_quantum_used
        execution_time = min(1, remaining_quantum)
        
        # Execute the process
        actual_execution = executed_process.execute(self.current_time, execution_time)
        self.current_quantum_used += actual_execution
        
        # Record execution in history
        self._record_history(executed_process, actual_execution)
        
        # Update simulation time
        self.current_time += actual_execution
        
        # If process completed, remove from ready queue
        if executed_process.is_completed:
            if executed_process in self.ready_queue:
                self.ready_queue.remove(executed_process)
            self.current_process = None
            self.current_quantum_used = 0
        
        return executed_process, actual_execution
    
    def reset(self):
        """Reset the simulation state, including time quantum counter."""
        super().reset()
        self.current_quantum_used = 0
    
    def update_time_quantum(self, new_quantum: int):
        """Update the time quantum for the RR scheduler."""
        self.time_quantum = new_quantum
        self.name = f"Round Robin (RR) - Time Quantum: {new_quantum}"
