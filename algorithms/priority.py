from typing import Optional

from models.process import Process, ProcessState
from algorithms.base import SchedulingAlgorithm


class PriorityScheduler(SchedulingAlgorithm):
    """
    Priority scheduling algorithm.
    Processes are executed based on their priority values (higher value = higher priority).
    This implementation is non-preemptive.
    """
    
    def __init__(self):
        super().__init__(
            name="Priority Scheduling (Non-preemptive)",
            description=(
                "Priority Scheduling assigns a priority value to each process and the "
                "CPU is allocated to the process with the highest priority. This "
                "implementation is non-preemptive, meaning once a process starts "
                "executing, it runs until completion. Priority can be determined by "
                "various factors like memory requirements, time requirements, etc. "
                "A major issue with priority scheduling is starvation of lower "
                "priority processes."
            )
        )
    
    def select_next_process(self) -> Optional[Process]:
        """
        Select the next process with the highest priority.
        Higher priority value means higher priority.
        """
        if not self.ready_queue:
            return None
        
        # Select the process with highest priority
        return max(self.ready_queue, key=lambda p: p.priority)


class PreemptivePriorityScheduler(SchedulingAlgorithm):
    """
    Preemptive Priority scheduling algorithm.
    If a new process arrives with a higher priority than the currently running process,
    the current process is preempted.
    """
    
    def __init__(self):
        super().__init__(
            name="Priority Scheduling (Preemptive)",
            description=(
                "Preemptive Priority Scheduling is a variant where the CPU is allocated to "
                "the process with the highest priority, and if a new process with higher "
                "priority arrives, the current process is preempted. This ensures that "
                "high-priority tasks always get immediate attention but can lead to "
                "increased context switching overhead and potentially starvation of "
                "lower priority processes."
            )
        )
    
    def select_next_process(self) -> Optional[Process]:
        """
        Select the next process with the highest priority.
        Higher priority value means higher priority.
        """
        if not self.ready_queue:
            return None
        
        # Select the process with highest priority
        return max(self.ready_queue, key=lambda p: p.priority)
    
    def step(self):
        """
        Override step to implement preemption based on priority.
        """
        # Check new arrivals first
        self._check_arrivals()
        
        # Select the process with the highest priority
        next_process = self.select_next_process()
        
        # If the currently running process is not the one with highest priority, preempt it
        if (self.current_process and 
            not self.current_process.is_completed and 
            next_process != self.current_process):
            self.current_process.state = ProcessState.READY
            self.current_process = next_process
        else:
            self.current_process = next_process
        
        # If no process available, just increment time
        if self.current_process is None:
            self._record_history(None, 1)
            self.current_time += 1
            return None, 1
        
        # Execute the process for 1 time unit
        execution_time = self.current_process.execute(self.current_time)
        
        # Record execution in history
        self._record_history(self.current_process, execution_time)
        
        # Update simulation time
        self.current_time += execution_time
        
        # If process completed, remove from ready queue
        if self.current_process.is_completed:
            if self.current_process in self.ready_queue:
                self.ready_queue.remove(self.current_process)
            self.current_process = None
        
        return self.current_process, execution_time
