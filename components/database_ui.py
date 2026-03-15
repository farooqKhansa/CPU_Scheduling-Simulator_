"""
UI components for database operations in the CPU Scheduling Simulator.
"""
import streamlit as st
import pandas as pd
from datetime import datetime
import altair as alt

from database import (
    save_simulation_run,
    get_simulation_runs,
    get_simulation_details,
    save_workload,
    get_saved_workloads,
    delete_workload,
    delete_simulation
)
from models.process import Process
from simulation.engine import SimulationEngine


def render_database_ui(simulation: SimulationEngine) -> None:
    """
    Render the database management UI component.
    
    Args:
        simulation: The simulation engine
    """
    with st.expander("💾 Simulation History & Workload Management", expanded=False):
        st.markdown("<h3 style='color:#3366cc;'>Database Management</h3>", unsafe_allow_html=True)
        
        # Create tabs for different database functions
        history_tab, workload_tab = st.tabs(["📊 Simulation History", "📁 Workload Management"])
        
        # Simulation History Tab
        with history_tab:
            render_simulation_history(simulation)
            
        # Workload Management Tab
        with workload_tab:
            render_workload_management(simulation)


def render_simulation_history(simulation: SimulationEngine) -> None:
    """
    Render the simulation history UI.
    
    Args:
        simulation: The simulation engine
    """
    # Section header with action buttons
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown("### Saved Simulation Runs")
        st.markdown("View and analyze past simulation runs to compare algorithm performance.")
    
    with col2:
        # Save current simulation button
        if st.button("💾 Save Current Run", 
                    help="Save the current simulation state to the database"):
            _save_current_simulation(simulation)
    
    # Get saved simulations
    simulation_runs = get_simulation_runs(limit=20)
    
    if not simulation_runs:
        st.info("No saved simulation runs yet. Run a simulation and click 'Save Current Run' to store results.")
        return
    
    # Create a dataframe for the simulation runs
    runs_data = []
    for run in simulation_runs:
        # Format timestamp
        timestamp = datetime.fromisoformat(run['timestamp'].replace('Z', '+00:00')) if run['timestamp'] else None
        formatted_date = timestamp.strftime("%Y-%m-%d %H:%M") if timestamp else "N/A"
        
        runs_data.append({
            "ID": run['id'],
            "Algorithm": run['algorithm_name'],
            "Date": formatted_date,
            "Processes": run['processes_count'],
            "Avg. Wait Time": f"{run['avg_waiting_time']:.2f}" if run['avg_waiting_time'] is not None else "N/A",
            "Avg. Turnaround": f"{run['avg_turnaround_time']:.2f}" if run['avg_turnaround_time'] is not None else "N/A",
            "CPU Util.": f"{run['cpu_utilization']:.1f}%" if run['cpu_utilization'] is not None else "N/A"
        })
    
    df = pd.DataFrame(runs_data)
    
    # Create interactive table with action buttons
    for i, row in enumerate(df.iterrows()):
        col1, col2, col3, col4, col5, col6, col7, col8 = st.columns([0.5, 2, 1.5, 0.8, 1, 1, 1, 1])
        
        with col1:
            st.write(f"#{row[1]['ID']}")
        with col2:
            st.write(row[1]['Algorithm'])
        with col3:
            st.write(row[1]['Date'])
        with col4:
            st.write(row[1]['Processes'])
        with col5:
            st.write(row[1]['Avg. Wait Time'])
        with col6:
            st.write(row[1]['Avg. Turnaround'])
        with col7:
            st.write(row[1]['CPU Util.'])
        with col8:
            # Action buttons column
            if st.button("🔍 View", key=f"view_{row[1]['ID']}"):
                _view_simulation_details(row[1]['ID'])
            if st.button("🗑️", key=f"delete_{row[1]['ID']}",
                        help="Delete this simulation run"):
                if delete_simulation(row[1]['ID']):
                    st.success(f"Simulation #{row[1]['ID']} deleted")
                    st.rerun()
                else:
                    st.error("Failed to delete simulation")
        
        # Add a separator line
        st.markdown("---")


def _view_simulation_details(simulation_id: int) -> None:
    """
    Display detailed information about a simulation run.
    
    Args:
        simulation_id: ID of the simulation to view
    """
    details = get_simulation_details(simulation_id)
    if not details:
        st.error(f"Could not retrieve details for simulation #{simulation_id}")
        return
    
    # Create a container for the details
    with st.container():
        st.markdown(f"## Simulation Run #{simulation_id}: {details['algorithm_name']}")
        
        # Metrics in cards
        metric_cols = st.columns(5)
        metrics = [
            ("Waiting Time", details['avg_waiting_time'], "Lower is better"),
            ("Turnaround Time", details['avg_turnaround_time'], "Lower is better"),
            ("Response Time", details['avg_response_time'], "Lower is better"),
            ("Throughput", details['throughput'], "Higher is better"),
            ("CPU Utilization", details['cpu_utilization'], "Higher is better")
        ]
        
        for i, (label, value, hint) in enumerate(metrics):
            with metric_cols[i]:
                formatted_value = f"{value:.2f}" if value is not None else "N/A"
                if label == "CPU Utilization" and value is not None:
                    formatted_value = f"{value:.1f}%"
                
                st.metric(label=label, value=formatted_value, help=hint)
        
        # Process details
        st.markdown("### Process Details")
        if details['processes']:
            process_df = pd.DataFrame([p for p in details['processes']])
            st.dataframe(process_df)
        else:
            st.info("No process details available")
        
        # Execution timeline visualization
        st.markdown("### Execution Timeline")
        if 'execution_steps' in details and details['execution_steps']:
            _render_execution_timeline(details['execution_steps'], details['processes'])
        else:
            st.info("No execution timeline available")
        
        # Close button
        if st.button("Close Details"):
            st.rerun()


def _render_execution_timeline(execution_steps, processes):
    """
    Render a Gantt chart of the execution timeline.
    
    Args:
        execution_steps: List of execution step dictionaries
        processes: List of process dictionaries
    """
    # Create a process id to name mapping
    process_names = {p['process_id']: p['name'] for p in processes}
    
    # Prepare data for the chart
    chart_data = []
    current_time = 0
    
    for step in execution_steps:
        if step['process_id']:
            process_name = process_names.get(step['process_id'], step['process_id'])
            chart_data.append({
                'Process': process_name,
                'Start': step['time'],
                'End': step['time'] + step['duration'],
                'Duration': step['duration']
            })
        else:
            # Idle time
            chart_data.append({
                'Process': 'Idle',
                'Start': step['time'],
                'End': step['time'] + step['duration'],
                'Duration': step['duration']
            })
    
    if not chart_data:
        st.info("No execution data available for visualization")
        return
    
    # Create DataFrame for Altair
    chart_df = pd.DataFrame(chart_data)
    
    # Create the Gantt chart
    chart = alt.Chart(chart_df).mark_bar().encode(
        x=alt.X('Start:Q', title='Time'),
        x2='End:Q',
        y=alt.Y('Process:N', title='Process'),
        color=alt.Color('Process:N', 
                      legend=alt.Legend(title="Process")),
        tooltip=['Process', 'Start', 'End', 'Duration']
    ).properties(
        width=700,
        height=300,
        title='Execution Timeline'
    )
    
    # Display the chart
    st.altair_chart(chart, use_container_width=True)


def _save_current_simulation(simulation: SimulationEngine) -> None:
    """
    Save the current simulation state to the database.
    
    Args:
        simulation: The simulation engine
    """
    # Check if simulation has been run
    if not simulation.current_algorithm or not simulation.get_execution_history():
        st.warning("No simulation data to save. Please run a simulation first.")
        return
    
    # Get process data
    processes = []
    for process in simulation.current_algorithm.all_processes:
        if hasattr(process, 'to_dict'):
            processes.append(process.to_dict())
    
    # Get execution history and metrics
    execution_history = simulation.get_execution_history()
    metrics = simulation.get_metrics()
    
    # Get description (optional)
    description = st.text_input("Description (optional):", key="save_sim_description")
    
    # Save to database
    if st.button("Confirm Save"):
        simulation_id = save_simulation_run(
            algorithm_name=simulation.current_algorithm.name,
            processes=processes,
            execution_history=execution_history,
            metrics=metrics,
            description=description
        )
        
        if simulation_id:
            st.success(f"Simulation saved successfully with ID: {simulation_id}")
        else:
            st.error("Failed to save simulation. Check database connection.")


def render_workload_management(simulation: SimulationEngine) -> None:
    """
    Render the workload management UI.
    
    Args:
        simulation: The simulation engine
    """
    # Section header with action buttons
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown("### Saved Process Workloads")
        st.markdown("Save and load common process workload patterns for testing different algorithms.")
    
    with col2:
        # Save current workload button
        if st.button("💾 Save Current Workload", 
                    help="Save the current set of processes as a named workload"):
            _save_current_workload(simulation)
    
    # Get saved workloads
    workloads = get_saved_workloads()
    
    if not workloads:
        st.info("No saved workloads yet. Add processes and click 'Save Current Workload' to create one.")
        return
    
    # Display workloads as cards
    workload_cols = st.columns(3)
    
    for i, workload in enumerate(workloads):
        col = workload_cols[i % 3]
        with col:
            with st.container():
                st.markdown(f"""
                <div style="border:1px solid #ddd; border-radius:5px; padding:10px; margin-bottom:10px;">
                    <h4 style="margin-top:0">{workload['name']}</h4>
                    <p><small>{workload['description'] or 'No description'}</small></p>
                    <p><strong>Processes:</strong> {len(workload['processes'])}</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Action buttons
                load_col, delete_col = st.columns(2)
                with load_col:
                    if st.button("Load", key=f"load_wl_{workload['id']}"):
                        _load_workload(simulation, workload)
                with delete_col:
                    if workload.get('is_predefined', False):
                        st.write("Predefined")
                    else:
                        if st.button("Delete", key=f"del_wl_{workload['id']}"):
                            if delete_workload(workload['id']):
                                st.success(f"Workload '{workload['name']}' deleted")
                                st.rerun()
                            else:
                                st.error("Failed to delete workload")


def _save_current_workload(simulation: SimulationEngine) -> None:
    """
    Save the current set of processes as a named workload.
    
    Args:
        simulation: The simulation engine
    """
    # Check if there are processes to save
    processes = []
    if simulation.current_algorithm:
        processes = simulation.current_algorithm.all_processes
    
    if not processes:
        st.warning("No processes to save. Please add processes first.")
        return
    
    # Input form for workload details
    with st.form("save_workload_form"):
        name = st.text_input("Workload Name:", placeholder="e.g., 'Interactive System Workload'")
        description = st.text_area("Description (optional):", 
                                 placeholder="Describe the characteristics of this workload")
        
        submitted = st.form_submit_button("Save Workload")
        if submitted:
            if not name:
                st.error("Please provide a name for the workload")
                return
                
            # Convert processes to dictionaries
            process_dicts = []
            for process in processes:
                if hasattr(process, 'to_dict'):
                    process_dicts.append(process.to_dict())
            
            # Save to database
            workload_id = save_workload(
                name=name,
                processes=process_dicts,
                description=description
            )
            
            if workload_id:
                st.success(f"Workload '{name}' saved successfully")
                st.rerun()
            else:
                st.error("Failed to save workload. Check database connection.")


def _load_workload(simulation: SimulationEngine, workload: dict) -> None:
    """
    Load a saved workload into the simulation.
    
    Args:
        simulation: The simulation engine
        workload: Workload dictionary to load
    """
    # Confirm before loading
    st.write(f"Loading workload '{workload['name']}' will replace the current processes.")
    
    # Show a preview of the processes
    process_data = []
    for p in workload['processes']:
        process_data.append({
            'Name': p.get('name', 'Unnamed'),
            'Arrival': p.get('arrival_time', 0),
            'Burst': p.get('burst_time', 1),
            'Priority': p.get('priority', 0)
        })
    
    preview_df = pd.DataFrame(process_data)
    st.dataframe(preview_df)
    
    if st.button("Confirm Load"):
        # Reset simulation
        simulation.reset_simulation()
        
        # Add processes from workload
        for p in workload['processes']:
            simulation.add_process(
                name=p.get('name', 'Process'),
                arrival_time=p.get('arrival_time', 0),
                burst_time=p.get('burst_time', 1),
                priority=p.get('priority', 0)
            )
        
        st.success(f"Loaded {len(workload['processes'])} processes from workload '{workload['name']}'")
        st.rerun()