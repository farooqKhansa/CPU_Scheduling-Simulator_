import uuid
from enum import Enum
from dataclasses import dataclass
from typing import List, Optional, Dict, Any

class ProcessState(Enum):
    """Enum representing the possible states of a process."""
    NEW = "New"
    READY = "Ready"
    RUNNING = "Running"
    WAITING = "Waiting"
    TERMINATED = "Terminated"

@dataclass
class Process:
    """
    Represents a process in the CPU scheduling simulation.
    """
    pid: str
    name: str
    arrival_time: int
    burst_time: int
    priority: int = 0
    remaining_time: int = None
    state: ProcessState = ProcessState.NEW
    start_time: Optional[int] = None
    finish_time: Optional[int] = None
    response_time: Optional[int] = None
    waiting_time: Optional[int] = None
    turnaround_time: Optional[int] = None
    
    # For Round Robin and MLFQ
    time_quantum: Optional[int] = None
    queue_level: Optional[int] = None
    
    # For visualization
    color: str = "#3498db"
    
    def __post_init__(self):
        if self.remaining_time is None:
            self.remaining_time = self.burst_time
    
    @property
    def is_completed(self) -> bool:
        """Check if the process has completed execution."""
        return self.remaining_time <= 0
    
    def execute(self, time: int, duration: int = 1) -> int:
        """
        Execute the process for the given duration.
        
        Args:
            time: Current simulation time
            duration: Duration to execute
            
        Returns:
            The actual amount of time executed
        """
        if self.state != ProcessState.RUNNING:
            self.state = ProcessState.RUNNING
        
        if self.start_time is None:
            self.start_time = time
            self.response_time = time - self.arrival_time
            
        execution_time = min(self.remaining_time, duration)
        self.remaining_time -= execution_time
        
        if self.is_completed:
            self.state = ProcessState.TERMINATED
            self.finish_time = time + execution_time
            self.turnaround_time = self.finish_time - self.arrival_time
            self.waiting_time = self.turnaround_time - self.burst_time
            
        return execution_time
    
    def reset(self):
        """Reset the process to its initial state."""
        self.remaining_time = self.burst_time
        self.state = ProcessState.NEW
        self.start_time = None
        self.finish_time = None
        self.response_time = None
        self.waiting_time = None
        self.turnaround_time = None
    
    @classmethod
    def create(cls, name: str, arrival_time: int, burst_time: int, priority: int = 0) -> 'Process':
        """Create a new process with a unique ID."""
        return cls(
            pid=str(uuid.uuid4())[:8],
            name=name,
            arrival_time=arrival_time,
            burst_time=burst_time,
            priority=priority
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the process to a dictionary for data manipulation."""
        return {
            "pid": self.pid,
            "name": self.name,
            "arrival_time": self.arrival_time,
            "burst_time": self.burst_time,
            "priority": self.priority,
            "remaining_time": self.remaining_time,
            "state": self.state.value,
            "start_time": self.start_time,
            "finish_time": self.finish_time,
            "response_time": self.response_time,
            "waiting_time": self.waiting_time,
            "turnaround_time": self.turnaround_time,
            "time_quantum": self.time_quantum,
            "queue_level": self.queue_level,
            "color": self.color
        }
