import streamlit as st
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
import random
import time

from models.process import Process, ProcessState
from simulation.engine import SimulationEngine


def render_process_manager(simulation: SimulationEngine) -> None:
    """
    Render the process management UI component with enhanced UI and functionality.
    
    Args:
        simulation: The simulation engine
    """
    st.markdown("<div class='algorithm-card'>", unsafe_allow_html=True)
    st.subheader("💼 Process Management")
    
    # Get current processes
    current_state = simulation.get_current_state()
    all_processes = current_state['all_processes']
    
    # Main tabs for process management
    process_tabs = st.tabs(["🔍 View Processes", "➕ Add Process", "✏️ Edit & Delete"])
    
    with process_tabs[0]:  # View Processes
        if all_processes:
            # Create a dataframe with process data
            df = pd.DataFrame(all_processes)
            
            # Select and rename columns for display
            display_columns = {
                'pid': 'ID', 
                'name': 'Process', 
                'arrival_time': 'Arrival Time', 
                'burst_time': 'Burst Time', 
                'priority': 'Priority', 
                'remaining_time': 'Remaining', 
                'state': 'State'
            }
            
            # Create view dataframe
            view_df = df[list(display_columns.keys())].copy()
            view_df = view_df.rename(columns=display_columns)
            
            # Apply styling
            def highlight_state(val):
                color_map = {
                    'New': 'background-color: #17a2b8; color: white;',
                    'Ready': 'background-color: #ffc107; color: black;',
                    'Running': 'background-color: #28a745; color: white;',
                    'Waiting': 'background-color: #ff9800; color: white;',
                    'Terminated': 'background-color: #6c757d; color: white;'
                }
                return color_map.get(val, '')
            
            # Apply styling for the State column
            styled_df = view_df.style.applymap(highlight_state, subset=['State'])
            
            # Add progress bar for remaining time
            if 'Burst Time' in view_df.columns and 'Remaining' in view_df.columns:
                # Calculate completion percentage for each process
                view_df['Completion'] = 1 - (view_df['Remaining'] / view_df['Burst Time'])
                
                # Display the dataframe with custom formatting
                st.dataframe(
                    styled_df,
                    height=min(400, 60 + 35 * len(view_df)),
                    use_container_width=True
                )
                
                # Process metrics summary
                st.markdown("#### Process Metrics")
                metrics_cols = st.columns(3)
                
                with metrics_cols[0]:
                    completed = sum(1 for p in all_processes if p.get('state') == 'Terminated')
                    st.markdown(f"<div class='metric-card'><b>Completed:</b> {completed}/{len(all_processes)}</div>", unsafe_allow_html=True)
                
                with metrics_cols[1]:
                    avg_burst = np.mean([p.get('burst_time', 0) for p in all_processes])
                    st.markdown(f"<div class='metric-card'><b>Avg Burst Time:</b> {avg_burst:.2f}</div>", unsafe_allow_html=True)
                
                with metrics_cols[2]:
                    avg_priority = np.mean([p.get('priority', 0) for p in all_processes])
                    st.markdown(f"<div class='metric-card'><b>Avg Priority:</b> {avg_priority:.2f}</div>", unsafe_allow_html=True)
        else:
            st.info("📋 No processes have been created yet. Add processes using the 'Add Process' tab.")
            
            # Add sample process button
            if st.button("🔍 Add Sample Processes for Demo", type="primary"):
                # Add a few sample processes with different characteristics
                simulation.add_process("System", 0, 3, 9)
                simulation.add_process("Browser", 1, 8, 5)
                simulation.add_process("Editor", 2, 4, 7)
                simulation.add_process("Game", 5, 12, 3)
                simulation.add_process("Background", 3, 7, 1)
                st.success("✅ Sample processes added!")
                time.sleep(0.5)
                st.rerun()
    
    with process_tabs[1]:  # Add Process
        st.markdown("#### Add a New Process")
        
        # Create a more visually appealing form with color
        with st.form(key="add_process_form", clear_on_submit=True):
            # Form fields
            process_name = st.text_input("Process Name", value=f"P{len(all_processes) + 1}")
            
            col1, col2 = st.columns(2)
            with col1:
                arrival_time = st.number_input("Arrival Time", min_value=0, value=0, step=1,
                                              help="Time when the process enters the system")
                priority = st.number_input("Priority", min_value=0, value=random.randint(1, 10), step=1,
                                          help="Higher value means higher priority")
                
            with col2:
                burst_time = st.number_input("Burst Time", min_value=1, value=random.randint(3, 10), step=1,
                                            help="Total CPU time needed by the process")
                # Add a color picker for visual distinction
                color = st.color_picker("Process Color", value="#" + ''.join([random.choice('0123456789ABCDEF') for _ in range(6)]))
            
            # Submit button
            submitted = st.form_submit_button("Add Process", use_container_width=True)
            if submitted:
                # Create the process
                process = simulation.add_process(process_name, arrival_time, burst_time, priority)
                
                # Update color if a custom one was picked
                if color:
                    simulation.update_process(process.pid, color=color)
                
                st.success(f"✅ Process {process_name} added successfully!")
                time.sleep(0.5)
                st.rerun()
        
        # Quick process addition
        st.markdown("#### Quick Add")
        quick_col1, quick_col2 = st.columns(2)
        
        with quick_col1:
            if st.button("🎲 Add Random Process", use_container_width=True):
                process = _add_random_process(simulation)
                st.success(f"✅ Random process {process.name} added!")
                time.sleep(0.5)
                st.rerun()
        
        with quick_col2:
            num_random = st.number_input("Number of Processes", min_value=1, max_value=10, value=5, step=1)
            if st.button(f"🎮 Add {num_random} Random Processes", use_container_width=True):
                for i in range(num_random):
                    _add_random_process(simulation)
                st.success(f"✅ {num_random} random processes added!")
                time.sleep(0.5)
                st.rerun()
    
    with process_tabs[2]:  # Edit & Delete
        if all_processes:
            st.markdown("#### Modify or Remove Processes")
            
            # Process selector with improved UI
            process_options = {p['pid']: f"{p['name']} (Burst: {p['burst_time']}, Priority: {p['priority']})" for p in all_processes}
            selected_pid = st.selectbox(
                "Select a Process to Edit/Delete",
                options=list(process_options.keys()),
                format_func=lambda pid: process_options[pid]
            )
            
            # Find the selected process
            selected_process = next((p for p in all_processes if p['pid'] == selected_pid), None)
            
            if selected_process:
                st.markdown(f"##### Editing Process: {selected_process['name']}")
                
                edit_col1, edit_col2 = st.columns(2)
                
                with edit_col1:
                    # Use the actual values from the process as defaults
                    new_name = st.text_input("Process Name", value=selected_process['name'])
                    new_arrival = st.number_input("Arrival Time", 
                                                 min_value=0, 
                                                 value=selected_process['arrival_time'],
                                                 step=1)
                
                with edit_col2:
                    new_burst = st.number_input("Burst Time", 
                                               min_value=1, 
                                               value=selected_process['burst_time'],
                                               step=1)
                    new_priority = st.number_input("Priority", 
                                                  min_value=0, 
                                                  value=selected_process['priority'],
                                                  step=1)
                
                # Calculate what will change
                changes = {}
                if new_name != selected_process['name']:
                    changes['name'] = new_name
                if new_arrival != selected_process['arrival_time']:
                    changes['arrival_time'] = new_arrival
                if new_burst != selected_process['burst_time']:
                    changes['burst_time'] = new_burst
                    changes['remaining_time'] = new_burst
                if new_priority != selected_process['priority']:
                    changes['priority'] = new_priority
                
                # Action buttons
                action_col1, action_col2 = st.columns(2)
                
                with action_col1:
                    update_button = st.button("💾 Update Process", 
                                             use_container_width=True,
                                             type="primary" if changes else "secondary",
                                             disabled=not changes)
                    
                    if update_button and changes:
                        simulation.update_process(selected_pid, **changes)
                        st.success(f"✅ Process {selected_process['name']} updated!")
                        time.sleep(0.5)
                        st.rerun()
                
                with action_col2:
                    # Make the delete button more cautious
                    delete_confirm = st.checkbox("Confirm deletion")
                    delete_button = st.button("🗑️ Delete Process", 
                                             use_container_width=True,
                                             type="primary" if delete_confirm else "secondary",
                                             disabled=not delete_confirm)
                    
                    if delete_button and delete_confirm:
                        simulation.remove_process(selected_pid)
                        st.success(f"🗑️ Process {selected_process['name']} removed!")
                        time.sleep(0.5)
                        st.rerun()
                
                # Show current process state
                st.markdown("##### Current Process State")
                st.json(selected_process)
            
            # Bulk operations
            st.markdown("#### Bulk Operations")
            bulk_col1, bulk_col2 = st.columns(2)
            
            with bulk_col1:
                if st.button("🔄 Reset All Processes", use_container_width=True):
                    for process in all_processes:
                        pid = process['pid']
                        process_obj = next((p for p in simulation.current_algorithm.all_processes if p.pid == pid), None)
                        if process_obj:
                            process_obj.reset()
                    st.success("✅ All processes reset to initial state!")
                    time.sleep(0.5)
                    st.rerun()
            
            with bulk_col2:
                # More cautious UI for destructive operations
                clear_confirm = st.checkbox("I understand this will delete ALL processes")
                if st.button("🗑️ Clear All Processes", 
                            use_container_width=True,
                            type="primary" if clear_confirm else "secondary",
                            disabled=not clear_confirm):
                    pids = [p['pid'] for p in all_processes]
                    for pid in pids:
                        simulation.remove_process(pid)
                    st.success("🧹 All processes have been removed!")
                    time.sleep(0.5)
                    st.rerun()
        else:
            st.info("No processes available to edit. Add some processes first.")
    
    st.markdown("</div>", unsafe_allow_html=True)


def _add_random_process(simulation: SimulationEngine) -> Process:
    """
    Add a random process to the simulation with more varied parameters.
    
    Args:
        simulation: The simulation engine
        
    Returns:
        The created Process object
    """
    current_state = simulation.get_current_state()
    all_processes = current_state['all_processes']
    
    # Process name - either P1, P2, etc. or random process types
    process_types = ["App", "Task", "Job", "System", "User", "Browser", "Game", "Editor", "Background"]
    if random.random() < 0.7:  # 70% chance to use generic name
        name = f"P{len(all_processes) + 1}"
    else:
        name = random.choice(process_types) + str(random.randint(1, 99))
    
    # More varied arrival times - create some bursts and some spread out arrivals
    if random.random() < 0.3:  # 30% chance of arriving at same time as others
        arrival_time = 0
    elif random.random() < 0.7:  # 40% chance of arriving close to current time
        arrival_time = max(0, simulation.current_algorithm.current_time - 2 + random.randint(0, 4))
    else:  # 30% chance of arriving in the future
        arrival_time = simulation.current_algorithm.current_time + random.randint(1, 15)
    
    # Burst time with more realistic distribution
    # Short-running, medium, or long-running process
    burst_type = random.random()
    if burst_type < 0.5:  # Short process (50% chance)
        burst_time = random.randint(1, 5)
    elif burst_type < 0.8:  # Medium process (30% chance)
        burst_time = random.randint(6, 12)
    else:  # Long process (20% chance)
        burst_time = random.randint(13, 20)
    
    # Priority - some processes have high priority, most are medium, some are low
    priority_type = random.random()
    if priority_type < 0.2:  # High priority (20% chance)
        priority = random.randint(8, 10)
    elif priority_type < 0.8:  # Medium priority (60% chance)
        priority = random.randint(4, 7)
    else:  # Low priority (20% chance)
        priority = random.randint(1, 3)
    
    # Generate a nice color for the process
    colors = ["#3498db", "#e74c3c", "#2ecc71", "#f39c12", "#9b59b6", "#1abc9c", "#d35400", "#c0392b", "#16a085"]
    color = random.choice(colors)
    
    # Create the process
    process = simulation.add_process(name, arrival_time, burst_time, priority)
    
    # Update the color
    simulation.update_process(process.pid, color=color)
    
    return process
