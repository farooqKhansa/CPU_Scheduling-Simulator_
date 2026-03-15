from typing import Dict, List, Any
import pandas as pd
import numpy as np

from algorithms.base import SchedulingAlgorithm


def calculate_metrics(algorithm: SchedulingAlgorithm) -> Dict[str, float]:
    """
    Calculate performance metrics for a scheduling algorithm.
    
    Args:
        algorithm: The scheduling algorithm with completed execution
        
    Returns:
        Dictionary with metrics including:
        - Average waiting time
        - Average turnaround time
        - Average response time
        - Throughput
        - CPU utilization
    """
    metrics = {}
    processes = algorithm.all_processes
    
    if not processes:
        return {
            'avg_waiting_time': 0,
            'avg_turnaround_time': 0,
            'avg_response_time': 0,
            'throughput': 0,
            'cpu_utilization': 0
        }
    
    # Calculate metrics only for completed processes
    completed_processes = [p for p in processes if p.finish_time is not None]
    
    # If no processes completed yet, return zeros
    if not completed_processes:
        return {
            'avg_waiting_time': 0,
            'avg_turnaround_time': 0,
            'avg_response_time': 0,
            'throughput': 0,
            'cpu_utilization': 0
        }
    
    # Average waiting time
    waiting_times = [p.waiting_time for p in completed_processes if p.waiting_time is not None]
    metrics['avg_waiting_time'] = np.mean(waiting_times) if waiting_times else 0
    
    # Average turnaround time
    turnaround_times = [p.turnaround_time for p in completed_processes if p.turnaround_time is not None]
    metrics['avg_turnaround_time'] = np.mean(turnaround_times) if turnaround_times else 0
    
    # Average response time
    response_times = [p.response_time for p in completed_processes if p.response_time is not None]
    metrics['avg_response_time'] = np.mean(response_times) if response_times else 0
    
    # Throughput (processes completed per unit time)
    if algorithm.current_time > 0:
        metrics['throughput'] = len(completed_processes) / algorithm.current_time
    else:
        metrics['throughput'] = 0
    
    # CPU utilization (time CPU was busy / total time)
    total_time = algorithm.current_time
    busy_time = 0
    
    for entry in algorithm.execution_history:
        if entry['process_id'] is not None:
            busy_time += entry['duration']
    
    if total_time > 0:
        metrics['cpu_utilization'] = (busy_time / total_time) * 100
    else:
        metrics['cpu_utilization'] = 0
    
    return metrics


def calculate_detailed_metrics(algorithm: SchedulingAlgorithm) -> Dict[str, Any]:
    """
    Calculate detailed metrics for each process and overall scheduling algorithm.
    
    Args:
        algorithm: The scheduling algorithm
        
    Returns:
        Dictionary with detailed metrics
    """
    overall_metrics = calculate_metrics(algorithm)
    
    # Calculate per-process metrics
    process_metrics = []
    for process in algorithm.all_processes:
        if process.finish_time is not None:  # Only include completed processes
            process_metrics.append({
                'pid': process.pid,
                'name': process.name,
                'arrival_time': process.arrival_time,
                'burst_time': process.burst_time,
                'finish_time': process.finish_time,
                'response_time': process.response_time,
                'waiting_time': process.waiting_time,
                'turnaround_time': process.turnaround_time
            })
    
    # Calculate execution timeline statistics
    timeline_stats = _analyze_execution_timeline(algorithm.execution_history)
    
    return {
        'overall': overall_metrics,
        'per_process': process_metrics,
        'timeline': timeline_stats
    }


def _analyze_execution_timeline(execution_history: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyze the execution timeline to extract useful statistics.
    
    Args:
        execution_history: List of execution history entries
        
    Returns:
        Dictionary with timeline statistics
    """
    if not execution_history:
        return {
            'context_switches': 0,
            'idle_periods': 0,
            'total_idle_time': 0,
            'longest_continuous_execution': 0
        }
    
    # Count context switches (when the process changes)
    context_switches = 0
    current_process = None
    for entry in execution_history:
        if entry['process_id'] != current_process:
            context_switches += 1
            current_process = entry['process_id']
    
    # Adjust context switch count (first process assignment isn't a context switch)
    context_switches = max(0, context_switches - 1)
    
    # Count idle periods and total idle time
    idle_periods = 0
    total_idle_time = 0
    for entry in execution_history:
        if entry['process_id'] is None:
            idle_periods += 1
            total_idle_time += entry['duration']
    
    # Find longest continuous execution of a single process
    longest_execution = 0
    current_execution = 0
    current_process = None
    
    for entry in execution_history:
        if entry['process_id'] == current_process and current_process is not None:
            current_execution += entry['duration']
        else:
            longest_execution = max(longest_execution, current_execution)
            current_execution = entry['duration'] if entry['process_id'] is not None else 0
            current_process = entry['process_id']
    
    # Check the last sequence
    longest_execution = max(longest_execution, current_execution)
    
    return {
        'context_switches': context_switches,
        'idle_periods': idle_periods,
        'total_idle_time': total_idle_time,
        'longest_continuous_execution': longest_execution
    }
