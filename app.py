import streamlit as st
import pandas as pd
import time
import random

from models.process import Process
from simulation.engine import SimulationEngine
from visualization.gantt import create_gantt_chart, create_live_gantt_chart
from components.process_manager import render_process_manager
from components.algorithm_selector import render_algorithm_selector
from components.educational_info import render_educational_info, render_algorithm_comparison
from components.database_ui import render_database_ui


# Set page config
st.set_page_config(
    page_title="CPU Scheduling Simulator",
    page_icon="🖥️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS to make UI more colorful and interactive
st.markdown("""
<style>
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
    h1 {
        color: #4d5beb;
        background: linear-gradient(to right, #4d5beb, #6873ff);
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 20px;
        font-weight: 700;
    }
    
    h2 {
        color: #4a69dd;
        border-bottom: 2px solid rgba(74, 105, 221, 0.2);
        padding-bottom: 5px;
        margin-top: 30px;
        margin-bottom: 20px;
    }
    
    h3 {
        color: #5677e0;
        margin-top: 25px;
        margin-bottom: 15px;
    }
    
    .stButton>button {
        border-radius: 8px;
        transition: all 0.3s ease;
        background: linear-gradient(135deg, #4568dc, #6677ff) !important;
        color: white !important;
        border: none !important;
        padding: 0.5rem 1rem !important;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1) !important;
        font-weight: 500 !important;
    }
    
    .stButton>button:hover {
        transform: scale(1.05);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15) !important;
        background: linear-gradient(135deg, #3b5bd9, #5566ff) !important;
    }
    
    .stButton>button:active {
        transform: scale(0.98);
    }
    
    .stButton>button[kind="secondary"] {
        background: linear-gradient(135deg, #f6f8fd, #e6eeff) !important;
        color: #4568dc !important;
        border: 1px solid #d0d8ff !important;
    }
    
    .stButton>button[kind="secondary"]:hover {
        background: linear-gradient(135deg, #e6eeff, #d6deff) !important;
    }
    
    /* Colorful process states - more vibrant */
    .running {
        background-color: #2ecc71 !important; /* Brighter green */
        color: white !important;
    }
    
    .ready {
        background-color: #f1c40f !important; /* Brighter yellow */
        color: black !important;
    }
    
    .waiting {
        background-color: #e67e22 !important; /* Brighter orange */
        color: white !important;
    }
    
    .terminated {
        background-color: #7f8c8d !important; /* Slightly brighter gray */
        color: white !important;
    }
    
    .new {
        background-color: #3498db !important; /* Brighter blue */
        color: white !important;
    }
    
    .highlight {
        animation: pulse 1.5s infinite;
    }
    
    /* Custom card styling - more vibrant */
    .algorithm-card {
        border: 1px solid #eee;
        border-radius: 10px;
        padding: 15px;
        margin-bottom: 10px;
        background: linear-gradient(135deg, #f8f9fa 0%, #e6f2ff 100%); /* Light blue gradient */
        box-shadow: 0 3px 6px rgba(0,0,0,0.12);
    }
    
    .algorithm-card:hover {
        background: linear-gradient(135deg, #e6f2ff 0%, #d9ecff 100%); /* Slightly darker on hover */
        box-shadow: 0 5px 15px rgba(0,0,0,0.18);
        transform: translateY(-2px);
        transition: all 0.3s ease;
    }
    
    .metric-card {
        padding: 10px;
        border-radius: 8px;
        background: linear-gradient(135deg, #e3f5ff 0%, #c2e9fb 100%); /* Blue gradient */
        margin-bottom: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.08);
    }
    
    @keyframes pulse {
        0% {
            opacity: 1;
        }
        50% {
            opacity: 0.6;
        }
        100% {
            opacity: 1;
        }
    }
    
    /* Color palette for different algorithms - more vibrant */
    .fcfs-theme {
        border-left: 5px solid #4e44ff; /* Brighter blue */
        background: linear-gradient(to right, rgba(78, 68, 255, 0.1), transparent 50%) !important;
    }
    .sjf-theme {
        border-left: 5px solid #00d68f; /* Brighter green */
        background: linear-gradient(to right, rgba(0, 214, 143, 0.1), transparent 50%) !important;
    }
    .rr-theme {
        border-left: 5px solid #ffc107; /* Brighter yellow */
        background: linear-gradient(to right, rgba(255, 193, 7, 0.1), transparent 50%) !important;
    }
    .priority-theme {
        border-left: 5px solid #ff5252; /* Brighter red */
        background: linear-gradient(to right, rgba(255, 82, 82, 0.1), transparent 50%) !important;
    }
    .mlfq-theme {
        border-left: 5px solid #00bcd4; /* Brighter cyan */
        background: linear-gradient(to right, rgba(0, 188, 212, 0.1), transparent 50%) !important;
    }
    
    /* Colorful dataframe styling - more vibrant */
    div[data-testid="stDataFrame"] div[data-testid="stTable"] {
        background-color: #ffffff !important;
        border-radius: 10px !important;
        overflow: hidden !important;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08) !important;
        border: 1px solid #e0e7ff !important;
    }
    
    div[data-testid="stDataFrame"] th {
        background-color: #4a69dd !important; /* Brighter blue */
        color: white !important;
        padding: 12px 8px !important;
        font-weight: 600 !important;
    }
    
    div[data-testid="stDataFrame"] tr:nth-child(even) {
        background-color: #f0f7ff !important; /* Light blue */
    }
    
    div[data-testid="stDataFrame"] tr:nth-child(odd) {
        background-color: #ffffff !important;
    }
    
    div[data-testid="stDataFrame"] tr:hover {
        background-color: #e0f0ff !important; /* Slightly darker blue on hover */
        transition: background-color 0.2s ease !important;
    }
    
    div[data-testid="stDataFrame"] td {
        padding: 8px !important;
        border-bottom: 1px solid #e6f0ff !important;
    }
</style>
""", unsafe_allow_html=True)

# Initialize application state
if 'simulation' not in st.session_state:
    st.session_state.simulation = SimulationEngine()
    st.session_state.auto_run = False
    st.session_state.simulation_speed = 1.0
    st.session_state.step_number = 0

simulation = st.session_state.simulation

# Main page header
st.title("🖥️ Interactive CPU Scheduling Simulator")
st.markdown("""
This simulator allows you to experiment with different CPU scheduling algorithms
and visualize their behavior in real-time. Add processes, select algorithms, and
observe how they perform.
""")

# Create layout with sidebar
with st.sidebar:
    st.header("Simulation Controls")
    
    # Simulation control buttons
    st.subheader("Execution Controls")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("▶️ Run", disabled=simulation.is_running and not simulation.is_paused):
            simulation.start_simulation()
            st.session_state.auto_run = True
    
    with col2:
        if st.button("⏸️ Pause", disabled=not simulation.is_running or simulation.is_paused):
            simulation.pause_simulation()
            st.session_state.auto_run = False
    
    with col1:
        if st.button("⏭️ Step", disabled=simulation.is_running and not simulation.is_paused):
            simulation.step_simulation()
            st.session_state.step_number += 1
    
    with col2:
        if st.button("🔄 Reset", type="secondary"):
            simulation.reset_simulation()
            st.session_state.auto_run = False
            st.session_state.step_number = 0
    
    # Simulation speed control
    st.subheader("Simulation Speed")
    speed = st.slider("Speed", min_value=0.25, max_value=2.0, value=st.session_state.simulation_speed, step=0.25)
    st.session_state.simulation_speed = speed
    
    # Run to completion
    if st.button("Run to Completion", type="secondary"):
        with st.spinner("Running simulation to completion..."):
            simulation.run_to_completion()
        st.success("Simulation completed!")
        st.rerun()
    
    # Display simulation metrics
    st.subheader("Performance Metrics")
    
    # Get current metrics
    metrics = simulation.get_metrics()
    
    # Format and display metrics
    st.metric("Avg. Waiting Time", f"{metrics['avg_waiting_time']:.2f}")
    st.metric("Avg. Turnaround Time", f"{metrics['avg_turnaround_time']:.2f}")
    st.metric("Avg. Response Time", f"{metrics['avg_response_time']:.2f}")
    st.metric("CPU Utilization", f"{metrics['cpu_utilization']:.2f}%")
    st.metric("Throughput", f"{metrics['throughput']:.4f}")
    
    # Simulation status
    st.subheader("Simulation Status")
    
    st.write(f"Current Time: {simulation.current_algorithm.current_time}")
    st.write(f"Processes: {len(simulation.current_algorithm.all_processes)}")
    st.write(f"Ready Queue: {len(simulation.current_algorithm.ready_queue)}")
    
    # Show current running process
    if simulation.current_algorithm.current_process:
        process = simulation.current_algorithm.current_process
        st.write(f"Running: {process.name} (Remaining: {process.remaining_time})")
    else:
        st.write("Running: None (CPU Idle)")

# Main content layout
tab1, tab2, tab3 = st.tabs(["Simulation", "Algorithm Learning", "Advanced Analytics"])

with tab1:
    # Top row - Process Management and Algorithm Selection
    col1, col2 = st.columns([1, 1])
    
    with col1:
        render_process_manager(simulation)
    
    with col2:
        render_algorithm_selector(simulation)
    
    # Middle row - Visualization
    st.subheader("Simulation Visualization")
    
    # Get current state for visualization
    current_state = simulation.get_current_state()
    
    # Gantt chart visualization
    if len(simulation.current_algorithm.execution_history) > 0:
        st.write("### CPU Utilization Gantt Chart")
        gantt_chart = create_live_gantt_chart(simulation.current_algorithm)
        st.altair_chart(gantt_chart, use_container_width=True)
    else:
        st.info("Start the simulation to see the CPU scheduling visualization.")
    
    # Process state timeline
    if len(simulation.current_algorithm.all_processes) > 0:
        st.write("### Process State Timeline")
        timeline_chart = create_process_timeline(simulation.current_algorithm)
        st.altair_chart(timeline_chart, use_container_width=True)
    
    # Bottom row - Currently Running Process Details
    if simulation.current_algorithm.current_process:
        st.subheader("Currently Running Process Details")
        process = simulation.current_algorithm.current_process
        
        # Create columns for process details
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Process", process.name)
        
        with col2:
            st.metric("Burst Time", process.burst_time)
        
        with col3:
            st.metric("Remaining Time", process.remaining_time)
        
        with col4:
            st.metric("Priority", process.priority)
    
    # Auto-run logic - if running, advance simulation
    if st.session_state.auto_run and not simulation.is_paused:
        if not simulation.current_algorithm.is_simulation_complete():
            # Execute a step
            simulation.step_simulation()
            st.session_state.step_number += 1
            
            # Control simulation speed
            time.sleep(1.0 / st.session_state.simulation_speed)
            
            # Rerun to update UI
            st.rerun()
        else:
            # If simulation completes, stop auto-run
            st.session_state.auto_run = False
            st.success("Simulation completed!")

with tab2:
    # Educational content
    st.header("CPU Scheduling Learning Center")
    
    # Algorithm explanation
    st.subheader("Current Algorithm")
    render_educational_info(simulation)
    
    # Algorithm comparison
    render_algorithm_comparison(simulation)
    
    # General CPU Scheduling Education
    with st.expander("CPU Scheduling Fundamentals", expanded=False):
        st.subheader("What is CPU Scheduling?")
        st.write("""
        CPU scheduling is the process of determining which process in the ready queue gets 
        the CPU for execution. The main goal is to maximize CPU utilization and provide a 
        reasonable response time to all programs.
        
        CPU scheduling decisions may take place when a process:
        1. Switches from running to waiting state (e.g., for I/O)
        2. Switches from running to ready state (e.g., when an interrupt occurs)
        3. Switches from waiting to ready (e.g., completion of I/O)
        4. Terminates
        
        Scheduling algorithms differ in how they handle these transitions and which metrics they optimize for.
        """)
        
        st.subheader("Key Scheduling Metrics")
        
        st.write("""
        * **CPU Utilization**: Keep the CPU as busy as possible (0-100%)
        * **Throughput**: Number of processes completed per unit time
        * **Turnaround Time**: Time from submission to completion of a process
        * **Waiting Time**: Total time a process spends in the ready queue
        * **Response Time**: Time from submission until the first response
        
        Different algorithms optimize for different metrics. No single algorithm is universally best.
        """)
        
        st.subheader("Types of Scheduling")
        
        st.write("""
        * **Preemptive Scheduling**: CPU can be taken away from a process before it completes execution
        * **Non-preemptive Scheduling**: Once the CPU is allocated to a process, it keeps it until termination or blocking
        
        Modern operating systems primarily use preemptive scheduling to ensure responsiveness and fair resource allocation.
        """)

with tab3:
    # Advanced analytics and insights
    st.header("Advanced Scheduling Analytics")
    
    # Get metrics for analysis
    metrics = simulation.get_metrics()
    
    # Simulation insights
    if len(simulation.current_algorithm.all_processes) > 0:
        st.subheader("Scheduling Performance Insights")
        
        # Calculate some insights based on the current simulation
        completion_percentage = sum(1 for p in simulation.current_algorithm.all_processes if p.is_completed) / len(simulation.current_algorithm.all_processes) * 100
        
        # Progress bar showing completion
        st.progress(completion_percentage / 100)
        st.write(f"Simulation progress: {completion_percentage:.1f}% complete")
        
        # Create insights based on metrics
        if metrics['avg_waiting_time'] > 10:
            st.warning("📈 High average waiting time detected. Consider a different scheduling algorithm.")
        else:
            st.success("✅ Average waiting time is within acceptable range.")
        
        if metrics['cpu_utilization'] < 50:
            st.warning("📉 Low CPU utilization. The system might be I/O bound or there are gaps in the schedule.")
        else:
            st.success("✅ Good CPU utilization.")
        
        # Algorithm-specific insights
        current_algo = simulation.current_algorithm
        algo_name = current_algo.name
        
        if "Round Robin" in algo_name:
            # Check time quantum efficiency
            time_quantum = getattr(current_algo, "time_quantum", 0)
            avg_burst = sum(p.burst_time for p in current_algo.all_processes) / len(current_algo.all_processes)
            
            if time_quantum > 2 * avg_burst:
                st.warning(f"⚠️ Time quantum ({time_quantum}) might be too large compared to average burst time ({avg_burst:.2f}).")
            elif time_quantum < avg_burst / 3:
                st.warning(f"⚠️ Time quantum ({time_quantum}) might be too small compared to average burst time ({avg_burst:.2f}).")
            else:
                st.success(f"✅ Time quantum ({time_quantum}) seems appropriate for the workload.")
        
        if "Priority" in algo_name:
            # Check for potential starvation
            priorities = [p.priority for p in current_algo.all_processes]
            if max(priorities) - min(priorities) > 7:
                st.warning("⚠️ Wide range of priorities might lead to starvation of low-priority processes.")
        
        if "MLFQ" in algo_name:
            # Check queue distribution
            queues = getattr(current_algo, "queues", [])
            if queues:
                distribution = [len(q['processes']) for q in queues]
                if distribution and max(distribution) > sum(distribution) * 0.8:
                    st.warning("⚠️ Processes are not well-distributed across MLFQ queues.")
    
    # Execution history analysis
    st.subheader("Execution History Analysis")
    
    execution_history = simulation.current_algorithm.execution_history
    if execution_history:
        # Convert to DataFrame for analysis
        df = pd.DataFrame(execution_history)
        
        # Calculate context switches
        if len(df) > 1:
            context_switches = sum(1 for i in range(1, len(df)) if df.iloc[i]['process_id'] != df.iloc[i-1]['process_id'])
            st.metric("Context Switches", context_switches)
            
            # Calculate idle periods
            idle_periods = sum(1 for entry in execution_history if entry['process_id'] is None)
            idle_time = sum(entry['duration'] for entry in execution_history if entry['process_id'] is None)
            
            st.metric("Idle Periods", idle_periods)
            st.metric("Total Idle Time", idle_time)
            
            # Process execution distribution
            if 'process_name' in df.columns:
                process_execution = df[df['process_name'] != 'Idle'].groupby('process_name')['duration'].sum()
                
                st.write("### Process Execution Distribution")
                st.bar_chart(process_execution)
        else:
            st.info("Run the simulation to generate execution history analysis.")
    else:
        st.info("No execution history data available. Start the simulation first.")
    
    # Suggested optimizations
    st.subheader("Suggested Optimizations")
    
    # Get suggested algorithm
    suggested_algo = simulation.suggest_algorithm()
    current_algo_key = next((k for k, v in simulation.available_algorithms.items() 
                           if v.__name__ == simulation.current_algorithm.__class__.__name__), None)
    
    if suggested_algo and suggested_algo != current_algo_key:
        st.info(f"💡 Based on workload analysis, switching to {suggested_algo.upper()} might improve performance.")
        
        if st.button("Apply Suggested Algorithm"):
            simulation.set_algorithm(suggested_algo)
            st.success(f"Switched to {suggested_algo.upper()}")
            st.rerun()
    
    # Workload-specific suggestions
    if len(simulation.current_algorithm.all_processes) > 0:
        st.write("### Workload-Specific Suggestions")
        
        # Get workload characteristics
        processes = simulation.current_algorithm.all_processes
        burst_times = [p.burst_time for p in processes]
        arrival_times = [p.arrival_time for p in processes]
        
        # Analyze burst time distribution
        burst_range = max(burst_times) - min(burst_times) if burst_times else 0
        
        if burst_range > 10:
            st.write("📊 Your workload has a wide range of burst times.")
            st.write("- Consider SJF/SRTF for better average waiting time")
            st.write("- Or MLFQ to balance between short and long processes")
        
        # Analyze arrival pattern
        if arrival_times:
            arrival_gaps = [arrival_times[i+1] - arrival_times[i] for i in range(len(arrival_times)-1)]
            if arrival_gaps and any(gap > 5 for gap in arrival_gaps):
                st.write("⏱️ Your workload has sporadic process arrivals.")
                st.write("- Consider algorithms that adapt well to varying loads")
                st.write("- Round Robin or MLFQ would be good choices")
    
    # Database Management UI
    st.markdown("---")
    st.header("Database Management")
    st.markdown("Save and load simulation results and workloads for later reference and comparison.")
    
    # Render database UI
    render_database_ui(simulation)

# Footer
st.markdown("""
---
📚 **Interactive CPU Scheduling Simulator** | Created with Streamlit

This simulator is designed to help you understand how different CPU scheduling algorithms work 
and their impact on system performance. Experiment with different algorithms, process sets, 
and parameters to see how they affect important metrics like waiting time and response time.
""")
