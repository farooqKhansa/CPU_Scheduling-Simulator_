"""
Database models for the CPU Scheduling Simulator.
"""
import json
from datetime import datetime
from typing import Dict, List

from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship

from database.connection import Base

class SimulationRun(Base):
    """Model for storing simulation runs."""
    __tablename__ = 'simulation_runs'
    
    id = Column(Integer, primary_key=True)
    algorithm_name = Column(String(50), nullable=False)
    description = Column(String(200), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    avg_waiting_time = Column(Float, nullable=True)
    avg_turnaround_time = Column(Float, nullable=True)
    avg_response_time = Column(Float, nullable=True)
    cpu_utilization = Column(Float, nullable=True)
    throughput = Column(Float, nullable=True)
    
    # Relationships
    processes = relationship("ProcessRecord", back_populates="simulation", cascade="all, delete-orphan")
    execution_steps = relationship("ExecutionStep", back_populates="simulation", cascade="all, delete-orphan")
    
    def to_dict(self) -> Dict:
        """Convert model to dictionary."""
        return {
            'id': self.id,
            'algorithm_name': self.algorithm_name,
            'description': self.description,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'avg_waiting_time': self.avg_waiting_time,
            'avg_turnaround_time': self.avg_turnaround_time,
            'avg_response_time': self.avg_response_time,
            'cpu_utilization': self.cpu_utilization,
            'throughput': self.throughput,
            'processes_count': len(self.processes)
        }


class ProcessRecord(Base):
    """Model for storing process information."""
    __tablename__ = 'process_records'
    
    id = Column(Integer, primary_key=True)
    simulation_id = Column(Integer, ForeignKey('simulation_runs.id', ondelete='CASCADE'), nullable=False)
    process_id = Column(String(50), nullable=False)
    name = Column(String(100), nullable=True)
    arrival_time = Column(Integer, nullable=False)
    burst_time = Column(Integer, nullable=False)
    priority = Column(Integer, nullable=True)
    completion_time = Column(Integer, nullable=True)
    waiting_time = Column(Integer, nullable=True)
    turnaround_time = Column(Integer, nullable=True)
    response_time = Column(Integer, nullable=True)
    state = Column(String(20), nullable=True)
    
    # Relationships
    simulation = relationship("SimulationRun", back_populates="processes")
    
    def to_dict(self) -> Dict:
        """Convert model to dictionary."""
        return {
            'id': self.id,
            'process_id': self.process_id,
            'name': self.name,
            'arrival_time': self.arrival_time,
            'burst_time': self.burst_time,
            'priority': self.priority,
            'completion_time': self.completion_time,
            'waiting_time': self.waiting_time,
            'turnaround_time': self.turnaround_time,
            'response_time': self.response_time,
            'state': self.state
        }


class ExecutionStep(Base):
    """Model for storing simulation execution history."""
    __tablename__ = 'execution_steps'
    
    id = Column(Integer, primary_key=True)
    simulation_id = Column(Integer, ForeignKey('simulation_runs.id', ondelete='CASCADE'), nullable=False)
    time = Column(Integer, nullable=False)
    duration = Column(Integer, nullable=False)
    process_id = Column(String(50), nullable=True)
    process_name = Column(String(100), nullable=True)
    state = Column(String(20), nullable=True)
    
    # Relationships
    simulation = relationship("SimulationRun", back_populates="execution_steps")
    
    def to_dict(self) -> Dict:
        """Convert model to dictionary."""
        return {
            'id': self.id,
            'time': self.time,
            'duration': self.duration,
            'process_id': self.process_id,
            'process_name': self.process_name,
            'state': self.state
        }


class SavedWorkload(Base):
    """Model for storing saved process workloads."""
    __tablename__ = 'saved_workloads'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(String(200), nullable=True)
    creation_date = Column(DateTime, default=datetime.utcnow)
    process_data = Column(Text, nullable=False)  # JSON string
    is_predefined = Column(Boolean, default=False)
    
    # Alias for backward compatibility
    @property
    def timestamp(self):
        return self.creation_date
        
    @property
    def processes_data(self):
        return self.process_data
        
    @processes_data.setter
    def processes_data(self, value):
        self.process_data = value
    
    def set_processes(self, processes: List[Dict]) -> None:
        """Convert and store process dictionaries as JSON string."""
        self.process_data = json.dumps(processes)
    
    def get_processes(self) -> List[Dict]:
        """Retrieve processes from JSON string."""
        return json.loads(self.process_data) if self.process_data else []
    
    def to_dict(self) -> Dict:
        """Convert model to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'processes': self.get_processes(),
            'is_predefined': self.is_predefined
        }