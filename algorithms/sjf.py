from typing import Optional

from models.process import Process
from algorithms.base import SchedulingAlgorithm


class SJFScheduler(SchedulingAlgorithm):
    """
    Shortest Job First (SJF) scheduling algorithm.
    Non-preemptive version: once a process starts executing, it continues until completion.
    Processes are selected based on their total burst time.
    """
    
    def __init__(self):
        super().__init__(
            name="Shortest Job First (SJF)",
            description=(
                "Shortest Job First (SJF) selects the process with the smallest burst time "
                "to execute next. This implementation is non-preemptive, meaning once a process "
                "starts executing, it runs until completion. SJF is optimal in terms of average "
                "waiting time but requires knowledge of the burst time in advance, which is "
                "often not available in real systems. It can also lead to starvation of "
                "longer processes if shorter ones keep arriving."
            )
        )
    
    def select_next_process(self) -> Optional[Process]:
        """
        Select the process with the shortest burst time (remaining time).
        """
        if not self.ready_queue:
            return None
        
        # Sort ready queue by remaining burst time
        return min(self.ready_queue, key=lambda p: p.remaining_time)


class SRTFScheduler(SchedulingAlgorithm):
    """
    Shortest Remaining Time First (SRTF) scheduling algorithm.
    Preemptive version of SJF: if a new process arrives with a shorter burst time
    than the remaining time of the currently executing process, it preempts the current process.
    """
    
    def __init__(self):
        super().__init__(
            name="Shortest Remaining Time First (SRTF)",
            description=(
                "Shortest Remaining Time First (SRTF) is the preemptive version of SJF. "
                "It selects the process with the smallest remaining execution time. "
                "If a new process arrives with a burst time less than the remaining time "
                "of the current executing process, the CPU is preempted to the newly arrived "
                "process. SRTF is optimal in terms of average waiting time but has higher "
                "overhead due to frequent context switches and can lead to starvation "
                "of longer processes."
            )
        )
    
    def select_next_process(self) -> Optional[Process]:
        """
        Select the process with the shortest remaining execution time.
        """
        if not self.ready_queue:
            return None
        
        # Sort ready queue by remaining time
        return min(self.ready_queue, key=lambda p: p.remaining_time)
    
    def step(self):
        """
        Override step to implement preemption when a new process arrives.
        """
        # Check new arrivals first
        self._check_arrivals()
        
        # Select the process with the shortest remaining time
        next_process = self.select_next_process()
        
        # If the currently running process is not the one with shortest remaining time, preempt it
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
