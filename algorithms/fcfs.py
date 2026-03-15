from typing import Optional

from models.process import Process
from algorithms.base import SchedulingAlgorithm


class FCFSScheduler(SchedulingAlgorithm):
    """
    First-Come, First-Served (FCFS) scheduling algorithm.
    Processes are executed in the order they arrive in the ready queue.
    """
    
    def __init__(self):
        super().__init__(
            name="First-Come, First-Served (FCFS)",
            description=(
                "FCFS is the simplest scheduling algorithm. Processes are executed "
                "in the order they arrive in the ready queue. It's a non-preemptive "
                "algorithm, meaning once a process is assigned to the CPU, it runs until "
                "completion without interruption. FCFS is easy to implement but can lead "
                "to poor performance due to the convoy effect, where short processes get "
                "stuck waiting behind long processes."
            )
        )
    
    def select_next_process(self) -> Optional[Process]:
        """
        Select the next process based on FCFS policy.
        Processes are selected in the order they arrived.
        """
        if not self.ready_queue:
            return None
        
        # Sort ready queue by arrival time (although for true FCFS we wouldn't need to sort
        # each time as processes are added to the queue in arrival order)
        self.ready_queue.sort(key=lambda p: p.arrival_time)
        
        return self.ready_queue[0]
