import streamlit as st
from typing import Dict, List, Any, Optional
import time

from simulation.engine import SimulationEngine


def render_algorithm_selector(simulation: SimulationEngine) -> None:
    """
    Render the enhanced algorithm selection UI component.
    
    Args:
        simulation: The simulation engine
    """
    st.markdown("<div class='algorithm-card'>", unsafe_allow_html=True)
    st.subheader("⚙️ Scheduling Algorithm Selection")
    
    # Algorithm descriptions and icons for better visual representation
    algorithm_details = {
        'fcfs': {
            "name": "First-Come First-Served (FCFS)",
            "icon": "🔢",
            "color": "#4e73df",
            "short_desc": "Processes run in the order they arrive"
        },
        'sjf': {
            "name": "Shortest Job First (SJF)",
            "icon": "⏱️",
            "color": "#1cc88a",
            "short_desc": "Processes with shortest burst time run first"
        },
        'srtf': {
            "name": "Shortest Remaining Time First (SRTF)",
            "icon": "⌛",
            "color": "#36b9cc",
            "short_desc": "Preemptive SJF - processes with shortest remaining time run next"
        },
        'priority': {
            "name": "Priority Scheduling (Non-preemptive)",
            "icon": "🔝",
            "color": "#e74a3b",
            "short_desc": "Processes with highest priority value run first"
        },
        'priority_preemptive': {
            "name": "Priority Scheduling (Preemptive)",
            "icon": "⚡",
            "color": "#e74a3b",
            "short_desc": "High priority processes can preempt lower priority ones"
        },
        'round_robin': {
            "name": "Round Robin (RR)",
            "icon": "🔄",
            "color": "#f6c23e",
            "short_desc": "Each process gets a time slice before switching"
        },
        'mlfq': {
            "name": "Multi-Level Feedback Queue (MLFQ)",
            "icon": "📊",
            "color": "#6f42c1",
            "short_desc": "Multiple priority queues with time slices"
        }
    }
    
    # Get current algorithm
    current_algo_name = simulation.current_algorithm.name
    
    # Find the key of the current algorithm
    current_key = next((k for k, v in algorithm_details.items() 
                       if v["name"].split(' - ')[0] == current_algo_name.split(' - ')[0]), 'fcfs')
    
    # Compact dropdown for algorithm selection
    st.markdown("#### Choose a CPU Scheduling Algorithm")
    
    # Getting the display name for the currently selected algorithm
    current_algo_display = algorithm_details[current_key]["name"]
    
    # Create a compact dropdown with colorful options
    algo_options = [
        f"{algorithm_details['fcfs']['icon']} {algorithm_details['fcfs']['name']}",
        f"{algorithm_details['sjf']['icon']} {algorithm_details['sjf']['name']}",
        f"{algorithm_details['srtf']['icon']} {algorithm_details['srtf']['name']}",
        f"{algorithm_details['round_robin']['icon']} {algorithm_details['round_robin']['name']}",
        f"{algorithm_details['priority']['icon']} {algorithm_details['priority']['name']}",
        f"{algorithm_details['priority_preemptive']['icon']} {algorithm_details['priority_preemptive']['name']}",
        f"{algorithm_details['mlfq']['icon']} {algorithm_details['mlfq']['name']}"
    ]
    
    # Find index of current algorithm in options
    current_index = next((i for i, opt in enumerate(algo_options) if algorithm_details[current_key]["name"] in opt), 0)
    
    # Create columns for a more compact layout
    col1, col2 = st.columns([3, 1])
    
    with col1:
        selected_algo = st.selectbox(
            "Select Algorithm",
            options=algo_options,
            index=current_index,
            label_visibility="collapsed"
        )
    
    # Map the selected display name back to the algorithm key
    selected_key = None
    for key, details in algorithm_details.items():
        if details["name"] in selected_algo:
            selected_key = key
            break
    
    # Show Apply button only if a different algorithm is selected
    if selected_key and selected_key != current_key:
        with col2:
            if st.button("Apply", use_container_width=True):
                if selected_key == 'round_robin':
                    simulation.set_algorithm('round_robin', time_quantum=2)
                elif selected_key == 'mlfq':
                    simulation.set_algorithm('mlfq', num_queues=3, base_quantum=1, quantum_multiplier=2)
                else:
                    simulation.set_algorithm(selected_key)
                st.success(f"✅ Algorithm switched to {algorithm_details[selected_key]['name']}")
                time.sleep(0.5)
                st.rerun()
    
    # Display a compact information card about the currently selected algorithm
    st.markdown(f"""
    <div style="padding:10px; border-radius:8px; margin-bottom:10px; 
                background: linear-gradient(to right, rgba({int(algorithm_details[current_key]['color'][1:3], 16)}, 
                {int(algorithm_details[current_key]['color'][3:5], 16)}, 
                {int(algorithm_details[current_key]['color'][5:7], 16)}, 0.1), transparent 70%); 
                border-left:3px solid {algorithm_details[current_key]['color']};">
        <div style="color:{algorithm_details[current_key]['color']}; margin:0; font-weight:500;">
            {algorithm_details[current_key]['icon']} {algorithm_details[current_key]['name']}
        </div>
        <div style="margin-top:5px; font-size:0.9em;">{algorithm_details[current_key]['short_desc']}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Create tabs for parameter configuration
    algo_tabs = st.tabs(["⚙️ Configure Parameters", "📊 Algorithm Comparison"])
    
    # ===== PARAMETERS TAB =====
    with algo_tabs[0]:
        st.markdown("#### Algorithm Parameters")
        st.markdown(f"Configure the parameters for the current algorithm: **{algorithm_details[current_key]['icon']} {algorithm_details[current_key]['name']}**")
        
        # Parameters specific to each algorithm
        algo_params = {}
        param_changed = False
        
        if current_key == 'round_robin':
            # Get current time quantum
            current_quantum = 2
            if 'Time Quantum' in current_algo_name:
                try:
                    current_quantum = int(current_algo_name.split('Time Quantum: ')[1])
                except:
                    pass
            
            # Time quantum slider with immediate visual feedback
            st.markdown("##### Time Quantum Settings")
            st.markdown("The time quantum determines how long each process can run before being preempted.")
            
            time_quantum = st.slider(
                "Time Quantum Value",
                min_value=1,
                max_value=10,
                value=current_quantum,
                step=1,
                help="Each process gets this amount of CPU time before switching"
            )
            
            # Visual representation of time quantum
            st.progress(time_quantum / 10)
            st.markdown(f"""
            <div style="margin-bottom:15px;">
                <span style="color:{algorithm_details['round_robin']['color']}; font-weight:bold;">
                    Current Time Quantum: {time_quantum}
                </span>
                <ul style="margin-top:5px;">
                    <li>Small values (1-3): Good for interactive systems, higher context switching overhead</li>
                    <li>Medium values (4-6): Balanced performance for mixed workloads</li>
                    <li>Large values (7+): Less context switching, but may reduce responsiveness</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            
            algo_params['time_quantum'] = time_quantum
            param_changed = (time_quantum != current_quantum)
        
        elif current_key == 'mlfq':
            # MLFQ parameters
            st.markdown("##### Multi-Level Feedback Queue Settings")
            
            # Get current MLFQ settings
            current_queues = 3
            if "(" in current_algo_name and "levels" in current_algo_name:
                try:
                    current_queues = int(current_algo_name.split('(')[1].split(' ')[0])
                except:
                    pass
            
            col1, col2 = st.columns(2)
            
            with col1:
                num_queues = st.slider(
                    "Number of Queue Levels",
                    min_value=2,
                    max_value=5,
                    value=current_queues,
                    step=1,
                    help="Number of priority queues in the MLFQ"
                )
                
                # Visual representation of queues
                st.markdown("##### Queue Structure:")
                for i in range(num_queues):
                    quantum = 2 ** i
                    priority = num_queues - i
                    st.markdown(f"""
                    <div style="margin:3px; padding:5px; background-color:rgba(111, 66, 193, {0.9 - i*0.15}); 
                               border-radius:5px; color:white;">
                        Queue {i+1}: Priority {priority}, Quantum {quantum}
                    </div>
                    """, unsafe_allow_html=True)
            
            with col2:
                base_quantum = st.number_input(
                    "Base Time Quantum",
                    min_value=1,
                    max_value=5,
                    value=1,
                    step=1,
                    help="Time quantum for the highest priority queue"
                )
                
                quantum_multiplier = st.number_input(
                    "Quantum Multiplier",
                    min_value=1,
                    max_value=4,
                    value=2,
                    step=1,
                    help="Each lower queue's quantum is multiplied by this factor"
                )
                
                # Aging settings
                aging_interval = st.slider(
                    "Aging Interval",
                    min_value=10,
                    max_value=100,
                    value=50,
                    step=10,
                    help="Time interval after which all processes move to the top queue to prevent starvation"
                )
                
                algo_params.update({
                    'num_queues': num_queues,
                    'base_quantum': base_quantum,
                    'quantum_multiplier': quantum_multiplier,
                    'aging_interval': aging_interval
                })
                
                param_changed = (num_queues != current_queues)
        
        # Apply parameter changes button
        if param_changed:
            if st.button("Apply Parameter Changes", type="primary", use_container_width=True):
                simulation.set_algorithm(current_key, **algo_params)
                st.success(f"✅ Parameters updated for {algorithm_details[current_key]['name']}")
                time.sleep(0.5)
                st.rerun()
    
    # ===== ALGORITHM COMPARISON TAB =====
    with algo_tabs[1]:
        st.markdown("#### Algorithm Comparison & Recommendations")
        
        # Algorithm suggestion based on workload
        suggested_algo = simulation.suggest_algorithm()
        
        if suggested_algo:
            # Only show suggestion if it's different from current
            if suggested_algo != current_key:
                suggestion_color = algorithm_details[suggested_algo]['color']
                st.markdown(f"""
                <div style="padding:15px; border-radius:10px; margin:15px 0; 
                            background-color:#f8f9fa; border-left:5px solid {suggestion_color};">
                    <h4 style="margin-top:0; color:{suggestion_color};">
                        🔍 Recommended Algorithm: {algorithm_details[suggested_algo]['icon']} {algorithm_details[suggested_algo]['name']}
                    </h4>
                    <p>Based on your current workload characteristics, {algorithm_details[suggested_algo]['name']} 
                       might be more efficient for your processes.</p>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button(f"Switch to Recommended Algorithm", type="primary", use_container_width=True):
                    simulation.set_algorithm(suggested_algo)
                    st.success(f"✅ Algorithm switched to {algorithm_details[suggested_algo]['name']}")
                    time.sleep(0.5)
                    st.rerun()
            else:
                st.success(f"✅ You're already using the recommended algorithm for your workload!")
        
        # Workload characteristics
        if len(simulation.current_algorithm.all_processes) > 0:
            st.markdown("#### Current Workload Characteristics")
            
            characteristics = simulation.workload_characteristics
            
            # Create a more visual representation of workload characteristics
            char_cols = st.columns(2)
            
            with char_cols[0]:
                st.markdown("##### Process Timing")
                st.markdown(f"""
                <div class="metric-card" style="padding:10px;">
                    <p><b>Average Burst Time:</b> {characteristics['avg_burst_time']:.2f}</p>
                    <p><b>Burst Time Variance:</b> {characteristics['burst_time_variance']:.2f}</p>
                    <p><b>Arrival Pattern:</b> {characteristics['process_arrival_pattern'].capitalize()}</p>
                </div>
                """, unsafe_allow_html=True)
            
            with char_cols[1]:
                st.markdown("##### Process Priority")
                st.markdown(f"""
                <div class="metric-card" style="padding:10px;">
                    <p><b>Average Priority:</b> {characteristics['avg_priority']:.2f}</p>
                    <p><b>Priority Variance:</b> {characteristics['priority_variance']:.2f}</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Algorithm recommendation logic explanation
            st.markdown("##### Why this recommendation?")
            
            if suggested_algo == 'srtf':
                st.markdown("**SRTF is recommended due to:**\n"
                           "- High variance in burst times\n"
                           "- Many short processes that need quick response")
            elif suggested_algo == 'priority_preemptive':
                st.markdown("**Preemptive Priority is recommended due to:**\n"
                           "- Significant variance in process priorities\n"
                           "- Important tasks that should get immediate attention")
            elif suggested_algo == 'round_robin':
                st.markdown("**Round Robin is recommended due to:**\n"
                           "- Processes arriving in bursts\n"
                           "- Need for fair CPU time allocation")
            elif suggested_algo == 'mlfq':
                st.markdown("**MLFQ is recommended due to:**\n"
                           "- Mix of long and short processes\n"
                           "- Need to balance responsiveness and throughput")
            elif suggested_algo == 'fcfs':
                st.markdown("**FCFS is recommended due to:**\n"
                           "- Simplicity of workload\n"
                           "- Processes with similar burst times")
            elif suggested_algo == 'sjf':
                st.markdown("**SJF is recommended due to:**\n"
                           "- Need to minimize average waiting time\n"
                           "- Predictable burst times")
    
    st.markdown("</div>", unsafe_allow_html=True)
