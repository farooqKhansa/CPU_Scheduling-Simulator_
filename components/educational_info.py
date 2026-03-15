import streamlit as st
import pandas as pd
import numpy as np
import time
import random
from typing import Dict, List, Any

from algorithms.base import SchedulingAlgorithm
from simulation.engine import SimulationEngine


def render_educational_info(simulation: SimulationEngine) -> None:
    """
    Render enhanced educational information about the current algorithm.
    
    Args:
        simulation: The simulation engine
    """
    with st.expander("🎓 Algorithm Information & Learning Resources", expanded=False):
        # Get algorithm-specific characteristics
        algo_info = get_algorithm_details(simulation.current_algorithm.name)
        
        # Algorithm header with visual enhancement - use a default color if the key is missing
        color = algo_info.get('color', '#3366cc')
        icon = algo_info.get('icon', '🖥️')
        
        st.markdown(f"""
        <div style="background-color:{color}15; padding:15px; border-radius:10px; 
                   border-left:5px solid {color};">
            <h2 style="color:{color}; margin-top:0;">
                {icon} {simulation.current_algorithm.name}
            </h2>
        </div>
        """, unsafe_allow_html=True)
        
        # Algorithm description
        st.markdown(f"### Algorithm Overview")
        st.markdown(simulation.current_algorithm.description)
        
        # Animated algorithm visualization
        st.markdown("### Visual Explanation")
        
        # Create column layout for visualization and explanation
        vis_col1, vis_col2 = st.columns([2, 3])
        
        with vis_col1:
            # Animation placeholder - depends on algorithm type
            if "FCFS" in simulation.current_algorithm.name:
                st.markdown(f"""
                <div style="text-align:center; padding:10px; background-color:#f8f9fa; 
                           border-radius:8px; height:200px; position:relative;">
                    <div style="font-weight:bold; margin-bottom:10px;">First-Come First-Served</div>
                    <div style="display:flex; justify-content:center; margin-bottom:20px;">
                        <div style="border:2px solid #4e73df; padding:5px 10px; margin:0 5px; border-radius:4px;">P1</div>
                        <div style="border:2px solid #ea4335; padding:5px 10px; margin:0 5px; border-radius:4px;">P2</div>
                        <div style="border:2px solid #34a853; padding:5px 10px; margin:0 5px; border-radius:4px;">P3</div>
                        <div style="border:2px solid #fbbc05; padding:5px 10px; margin:0 5px; border-radius:4px;">P4</div>
                    </div>
                    <div style="display:flex; height:50px; margin-top:20px;">
                        <div style="background-color:#4e73df; flex:2; display:flex; align-items:center; 
                                    justify-content:center; color:white;">P1</div>
                        <div style="background-color:#ea4335; flex:3; display:flex; align-items:center; 
                                    justify-content:center; color:white;">P2</div>
                        <div style="background-color:#34a853; flex:1; display:flex; align-items:center; 
                                    justify-content:center; color:white;">P3</div>
                        <div style="background-color:#fbbc05; flex:2; display:flex; align-items:center; 
                                    justify-content:center; color:white;">P4</div>
                    </div>
                    <div style="display:flex; justify-content:space-between; margin-top:5px;">
                        <span>0</span>
                        <span>Time</span>
                        <span>8</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            elif "SJF" in simulation.current_algorithm.name:
                st.markdown(f"""
                <div style="text-align:center; padding:10px; background-color:#f8f9fa; 
                           border-radius:8px; height:200px; position:relative;">
                    <div style="font-weight:bold; margin-bottom:10px;">Shortest Job First</div>
                    <div style="display:flex; justify-content:center; margin-bottom:20px;">
                        <div style="border:2px solid #4e73df; padding:5px 10px; margin:0 5px; border-radius:4px;">
                            <div>P1</div>
                            <div style="font-size:10px;">BT: 4</div>
                        </div>
                        <div style="border:2px solid #ea4335; padding:5px 10px; margin:0 5px; border-radius:4px;">
                            <div>P2</div>
                            <div style="font-size:10px;">BT: 1</div>
                        </div>
                        <div style="border:2px solid #34a853; padding:5px 10px; margin:0 5px; border-radius:4px;">
                            <div>P3</div>
                            <div style="font-size:10px;">BT: 3</div>
                        </div>
                        <div style="border:2px solid #fbbc05; padding:5px 10px; margin:0 5px; border-radius:4px;">
                            <div>P4</div>
                            <div style="font-size:10px;">BT: 2</div>
                        </div>
                    </div>
                    <div style="display:flex; height:50px; margin-top:20px;">
                        <div style="background-color:#ea4335; flex:1; display:flex; align-items:center; 
                                    justify-content:center; color:white;">P2</div>
                        <div style="background-color:#fbbc05; flex:2; display:flex; align-items:center; 
                                    justify-content:center; color:white;">P4</div>
                        <div style="background-color:#34a853; flex:3; display:flex; align-items:center; 
                                    justify-content:center; color:white;">P3</div>
                        <div style="background-color:#4e73df; flex:4; display:flex; align-items:center; 
                                    justify-content:center; color:white;">P1</div>
                    </div>
                    <div style="display:flex; justify-content:space-between; margin-top:5px;">
                        <span>0</span>
                        <span>Time</span>
                        <span>10</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            elif "Round Robin" in simulation.current_algorithm.name:
                # Get time quantum for RR visualization
                time_quantum = 2
                if "Time Quantum" in simulation.current_algorithm.name:
                    try:
                        time_quantum = int(simulation.current_algorithm.name.split("Time Quantum: ")[1])
                    except:
                        pass
                
                st.markdown(f"""
                <div style="text-align:center; padding:10px; background-color:#f8f9fa; 
                           border-radius:8px; height:200px; position:relative;">
                    <div style="font-weight:bold; margin-bottom:10px;">Round Robin (TQ={time_quantum})</div>
                    <div style="display:flex; justify-content:center; margin-bottom:20px;">
                        <div style="border:2px solid #4e73df; padding:5px 10px; margin:0 5px; border-radius:4px;">
                            <div>P1</div>
                            <div style="font-size:10px;">BT: 5</div>
                        </div>
                        <div style="border:2px solid #ea4335; padding:5px 10px; margin:0 5px; border-radius:4px;">
                            <div>P2</div>
                            <div style="font-size:10px;">BT: 4</div>
                        </div>
                        <div style="border:2px solid #34a853; padding:5px 10px; margin:0 5px; border-radius:4px;">
                            <div>P3</div>
                            <div style="font-size:10px;">BT: 3</div>
                        </div>
                    </div>
                    <div style="display:flex; height:50px; margin-top:20px;">
                        <div style="background-color:#4e73df; flex:{time_quantum}; display:flex; align-items:center; 
                                    justify-content:center; color:white;">P1</div>
                        <div style="background-color:#ea4335; flex:{time_quantum}; display:flex; align-items:center; 
                                    justify-content:center; color:white;">P2</div>
                        <div style="background-color:#34a853; flex:{time_quantum}; display:flex; align-items:center; 
                                    justify-content:center; color:white;">P3</div>
                        <div style="background-color:#4e73df; flex:{time_quantum}; display:flex; align-items:center; 
                                    justify-content:center; color:white;">P1</div>
                        <div style="background-color:#ea4335; flex:{time_quantum}; display:flex; align-items:center; 
                                    justify-content:center; color:white;">P2</div>
                        <div style="background-color:#34a853; flex:1; display:flex; align-items:center; 
                                    justify-content:center; color:white;">P3</div>
                        <div style="background-color:#4e73df; flex:1; display:flex; align-items:center; 
                                    justify-content:center; color:white;">P1</div>
                    </div>
                    <div style="display:flex; justify-content:space-between; margin-top:5px;">
                        <span>0</span>
                        <span>Time</span>
                        <span>12</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            elif "Priority" in simulation.current_algorithm.name:
                st.markdown(f"""
                <div style="text-align:center; padding:10px; background-color:#f8f9fa; 
                           border-radius:8px; height:200px; position:relative;">
                    <div style="font-weight:bold; margin-bottom:10px;">Priority Scheduling</div>
                    <div style="display:flex; justify-content:center; margin-bottom:20px;">
                        <div style="border:2px solid #4e73df; padding:5px 10px; margin:0 5px; border-radius:4px;">
                            <div>P1</div>
                            <div style="font-size:10px;">Priority: 2</div>
                        </div>
                        <div style="border:2px solid #ea4335; padding:5px 10px; margin:0 5px; border-radius:4px;">
                            <div>P2</div>
                            <div style="font-size:10px;">Priority: 4</div>
                        </div>
                        <div style="border:2px solid #34a853; padding:5px 10px; margin:0 5px; border-radius:4px;">
                            <div>P3</div>
                            <div style="font-size:10px;">Priority: 1</div>
                        </div>
                        <div style="border:2px solid #fbbc05; padding:5px 10px; margin:0 5px; border-radius:4px;">
                            <div>P4</div>
                            <div style="font-size:10px;">Priority: 3</div>
                        </div>
                    </div>
                    <div style="display:flex; height:50px; margin-top:20px;">
                        <div style="background-color:#ea4335; flex:3; display:flex; align-items:center; 
                                    justify-content:center; color:white;">P2 (4)</div>
                        <div style="background-color:#fbbc05; flex:2; display:flex; align-items:center; 
                                    justify-content:center; color:white;">P4 (3)</div>
                        <div style="background-color:#4e73df; flex:2; display:flex; align-items:center; 
                                    justify-content:center; color:white;">P1 (2)</div>
                        <div style="background-color:#34a853; flex:3; display:flex; align-items:center; 
                                    justify-content:center; color:white;">P3 (1)</div>
                    </div>
                    <div style="display:flex; justify-content:space-between; margin-top:5px;">
                        <span>0</span>
                        <span>Time</span>
                        <span>10</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            elif "MLFQ" in simulation.current_algorithm.name:
                st.markdown(f"""
                <div style="text-align:center; padding:10px; background-color:#f8f9fa; 
                           border-radius:8px; height:250px; position:relative;">
                    <div style="font-weight:bold; margin-bottom:10px;">Multi-Level Feedback Queue</div>
                    <div style="text-align:left; margin-bottom:10px; font-size:12px;">
                        <div style="background-color:rgba(111, 66, 193, 0.9); padding:3px 5px; color:white; margin-bottom:3px;">
                            Queue 1: Highest priority (TQ=1)
                        </div>
                        <div style="background-color:rgba(111, 66, 193, 0.7); padding:3px 5px; color:white; margin-bottom:3px;">
                            Queue 2: Medium priority (TQ=2)
                        </div>
                        <div style="background-color:rgba(111, 66, 193, 0.5); padding:3px 5px; color:white; margin-bottom:3px;">
                            Queue 3: Lowest priority (TQ=4)
                        </div>
                    </div>
                    <div style="display:flex; height:30px; margin-top:5px;">
                        <div style="background-color:#4e73df; flex:1; display:flex; align-items:center; 
                                    justify-content:center; color:white; font-size:11px;">P1-Q1</div>
                        <div style="background-color:#ea4335; flex:1; display:flex; align-items:center; 
                                    justify-content:center; color:white; font-size:11px;">P2-Q1</div>
                        <div style="background-color:#4e73df; flex:2; display:flex; align-items:center; 
                                    justify-content:center; color:white; font-size:11px;">P1-Q2</div>
                        <div style="background-color:#ea4335; flex:2; display:flex; align-items:center; 
                                    justify-content:center; color:white; font-size:11px;">P2-Q2</div>
                        <div style="background-color:#34a853; flex:1; display:flex; align-items:center; 
                                    justify-content:center; color:white; font-size:11px;">P3-Q1</div>
                        <div style="background-color:#4e73df; flex:4; display:flex; align-items:center; 
                                    justify-content:center; color:white; font-size:11px;">P1-Q3</div>
                    </div>
                    <div style="display:flex; justify-content:space-between; margin-top:5px; font-size:11px;">
                        <span>0</span>
                        <span>Time</span>
                        <span>11</span>
                    </div>
                    <div style="margin-top:10px; font-style:italic; font-size:11px; text-align:left;">
                        Note: Processes move to lower queues after using their time quantum, 
                        and get boosted to the top queue periodically.
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        with vis_col2:
            # Key concepts explanation
            st.markdown("#### How It Works")
            st.markdown(algo_info.get('how_it_works', 'This algorithm schedules processes based on specific criteria.'))
            
            # Distinguishing features
            st.markdown("#### Key Characteristics")
            st.markdown(algo_info.get('key_features', 'Basic scheduling features.'))
        
        # Advantages and disadvantages
        st.markdown("### Pros and Cons")
        
        # Create two columns for advantages and disadvantages with colors
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"""
            <div style="background-color:#e6fff2; padding:10px; border-radius:10px; border-left:5px solid #28a745;">
                <h4 style="color:#28a745; margin-top:0;">Advantages</h4>
                <ul style="margin-bottom:0;">
            """, unsafe_allow_html=True)
            
            for adv in algo_info.get('advantages', []):
                st.markdown(f"<li>{adv}</li>", unsafe_allow_html=True)
                
            st.markdown("</ul></div>", unsafe_allow_html=True)
                
        with col2:
            st.markdown(f"""
            <div style="background-color:#fff6e6; padding:10px; border-radius:10px; border-left:5px solid #fd7e14;">
                <h4 style="color:#fd7e14; margin-top:0;">Disadvantages</h4>
                <ul style="margin-bottom:0;">
            """, unsafe_allow_html=True)
            
            for dis in algo_info.get('disadvantages', []):
                st.markdown(f"<li>{dis}</li>", unsafe_allow_html=True)
                
            st.markdown("</ul></div>", unsafe_allow_html=True)
        
        # Use cases
        st.markdown("### Real-World Applications")
        
        # Create a card for use cases
        st.markdown(f"""
        <div style="background-color:#f8f9fa; padding:15px; border-radius:10px; margin-top:10px;">
            <h4 style="color:#495057; margin-top:0;">Use Cases</h4>
            <ul>
        """, unsafe_allow_html=True)
        
        for case in algo_info.get('use_cases', []):
            st.markdown(f"<li>{case}</li>", unsafe_allow_html=True)
            
        st.markdown("</ul></div>", unsafe_allow_html=True)
        
        # Decision logic
        st.markdown("### Decision Logic Pseudocode")
        st.code(algo_info.get('decision_logic', '# No decision logic available'), language='python')
        
        # Further learning
        st.markdown("### Further Learning Resources")
        
        # Link to resources
        st.markdown(f"""
        <div style="background-color:#e6f2ff; padding:15px; border-radius:10px; margin-top:10px;">
            <h4 style="color:#0066cc; margin-top:0;">Educational Resources</h4>
            <ul>
                <li><a href="https://www.geeksforgeeks.org/cpu-scheduling-in-operating-systems/" target="_blank">GeeksforGeeks: CPU Scheduling in Operating Systems</a></li>
                <li><a href="https://en.wikipedia.org/wiki/Scheduling_(computing)" target="_blank">Wikipedia: Scheduling (Computing)</a></li>
                <li><a href="https://www.javatpoint.com/os-scheduling-algorithms" target="_blank">JavaTPoint: OS Scheduling Algorithms</a></li>
                <li><a href="https://www.youtube.com/watch?v=EWkQl0n0w5M" target="_blank">YouTube: Operating System #3 CPU Scheduling Algorithms</a></li>
            </ul>
        </div>
        """, unsafe_allow_html=True)


def render_algorithm_comparison(simulation: SimulationEngine) -> None:
    """
    Render an enhanced comparison of different scheduling algorithms.
    
    Args:
        simulation: The simulation engine
    """
    with st.expander("📊 Algorithm Comparison & Performance Metrics", expanded=False):
        st.markdown("<h3 style='color:#3366cc;'>Algorithm Performance Comparison</h3>", unsafe_allow_html=True)
        
        # Get current algorithm metrics 
        current_metrics = simulation.get_metrics()
        
        # Get historical algorithm metrics
        all_metrics = simulation.compare_algorithms()
        
        # If we have metrics to compare
        if all_metrics:
            # Extract metric names and algorithm names
            metric_names = list(current_metrics.keys())
            algo_names = list(all_metrics.keys())
            
            # Create comparison table
            comparison_data = []
            for algo_name in algo_names:
                row = {'Algorithm': algo_name}
                for metric in metric_names:
                    value = all_metrics[algo_name]['metrics'].get(metric, 0)
                    # Format the value for better readability
                    if metric == 'cpu_utilization':
                        row[metric] = f"{value:.2f}%"
                    else:
                        row[metric] = f"{value:.2f}"
                comparison_data.append(row)
            
            # Convert to DataFrame and display
            df = pd.DataFrame(comparison_data)
            
            # Rename columns for better display
            column_mapping = {
                'avg_waiting_time': 'Avg. Waiting Time',
                'avg_turnaround_time': 'Avg. Turnaround Time',
                'avg_response_time': 'Avg. Response Time',
                'throughput': 'Throughput',
                'cpu_utilization': 'CPU Utilization'
            }
            df = df.rename(columns=column_mapping)
            
            # Enhanced table display
            st.markdown("""
            <style>
            table.comparison-table {
                width: 100%;
                border-collapse: collapse;
                margin: 15px 0;
                font-size: 14px;
                border-radius: 8px;
                overflow: hidden;
                box-shadow: 0 2px 5px rgba(0,0,0,0.1);
            }
            
            .comparison-table th {
                background-color: #3366cc;
                color: white;
                text-align: left;
                padding: 12px 15px;
                font-weight: bold;
            }
            
            .comparison-table tr:nth-child(even) {
                background-color: #f2f7ff;
            }
            
            .comparison-table tr:hover {
                background-color: #e6f0ff;
            }
            
            .comparison-table td {
                padding: 10px 15px;
                border-bottom: 1px solid #ddd;
            }
            
            .comparison-table tr:last-child td {
                border-bottom: none;
            }
            
            .best-value {
                font-weight: bold;
                color: #28a745;
            }
            
            .worst-value {
                color: #dc3545;
            }
            </style>
            """, unsafe_allow_html=True)
            
            # Highlight best and worst values
            styled_df = df.copy()
            
            # Create HTML table with highlights
            html_table = '<table class="comparison-table"><thead><tr>'
            html_table += f'<th>Algorithm</th>'
            
            for col in styled_df.columns:
                if col != 'Algorithm':
                    html_table += f'<th>{col}</th>'
            
            html_table += '</tr></thead><tbody>'
            
            # Calculate best and worst values for each metric
            numeric_df = df.copy()
            for col in numeric_df.columns:
                if col != 'Algorithm':
                    # Convert to numeric, excluding % sign
                    numeric_df[col] = numeric_df[col].str.rstrip('%').astype(float)
            
            best_values = {}
            worst_values = {}
            
            for col in numeric_df.columns:
                if col != 'Algorithm':
                    if col == 'CPU Utilization':
                        best_values[col] = numeric_df[col].max()
                        worst_values[col] = numeric_df[col].min()
                    else:
                        # For waiting time, turnaround time, lower is better
                        best_values[col] = numeric_df[col].min()
                        worst_values[col] = numeric_df[col].max()
            
            # Generate rows with highlighted values
            for i, row in styled_df.iterrows():
                html_table += '<tr>'
                html_table += f'<td>{row["Algorithm"]}</td>'
                
                for col in styled_df.columns:
                    if col != 'Algorithm':
                        val = row[col]
                        numeric_val = numeric_df.iloc[i][col]
                        
                        cell_class = ''
                        if numeric_val == best_values.get(col):
                            cell_class = 'best-value'
                        elif numeric_val == worst_values.get(col):
                            cell_class = 'worst-value'
                        
                        html_table += f'<td class="{cell_class}">{val}</td>'
                
                html_table += '</tr>'
            
            html_table += '</tbody></table>'
            
            st.markdown(html_table, unsafe_allow_html=True)
            
            # Visual comparison of key metrics
            st.markdown("### Visual Comparison")
            
            # Create bar charts for key metrics
            chart_metrics = {
                'Avg. Waiting Time': 'Average time processes spend waiting',
                'Avg. Turnaround Time': 'Average time from arrival to completion',
                'CPU Utilization': 'Percentage of CPU busy time'
            }
            
            chart_cols = st.columns(len(chart_metrics))
            
            for i, (metric, desc) in enumerate(chart_metrics.items()):
                with chart_cols[i]:
                    # Extract data for this metric
                    chart_data = pd.DataFrame({
                        'Algorithm': styled_df['Algorithm'],
                        metric: numeric_df[metric]
                    })
                    
                    # Determine color based on metric
                    if metric == 'CPU Utilization':
                        bar_color = '#28a745'  # Green for CPU utilization (higher is better)
                    else:
                        bar_color = '#3366cc'  # Blue for waiting/turnaround time (lower is better)
                    
                    st.markdown(f"<p style='text-align:center;'><b>{metric}</b><br><small>{desc}</small></p>", 
                              unsafe_allow_html=True)
                    
                    # Create and display the chart
                    st.bar_chart(chart_data.set_index('Algorithm')[metric], color=bar_color)
            
            # Add metrics explanation
            st.markdown("""
            <div style="background-color:#f8f9fa; padding:15px; border-radius:10px; margin-top:20px;">
                <h4 style="margin-top:0;">Metrics Explanation</h4>
                <ul>
                    <li><b>Avg. Waiting Time</b>: Average time processes spend waiting in the ready queue. <i>Lower is better.</i></li>
                    <li><b>Avg. Turnaround Time</b>: Average time from process arrival to completion. <i>Lower is better.</i></li>
                    <li><b>Avg. Response Time</b>: Average time from process arrival to first execution. <i>Lower is better.</i></li>
                    <li><b>Throughput</b>: Number of processes completed per unit time. <i>Higher is better.</i></li>
                    <li><b>CPU Utilization</b>: Percentage of time the CPU is actively executing processes. <i>Higher is better.</i></li>
                </ul>
                <p style="font-style:italic; margin-bottom:0;">Different algorithms optimize for different metrics, so the "best" algorithm depends on your specific requirements.</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Algorithm selection recommendation
            st.markdown("### Which Algorithm Should You Choose?")
            
            st.markdown("""
            <div style="display:grid; grid-template-columns: repeat(3, 1fr); gap:10px; margin-top:15px;">
                <div style="background-color:#e6f0ff; padding:10px; border-radius:8px; height:100%;">
                    <h5 style="color:#3366cc; margin-top:0;">For Interactive Systems</h5>
                    <p><b>Recommended:</b> Round Robin or MLFQ</p>
                    <p>These algorithms ensure good response time and fairness, making them ideal for interactive computing where users expect quick responses.</p>
                </div>
                
                <div style="background-color:#e6fff2; padding:10px; border-radius:8px; height:100%;">
                    <h5 style="color:#28a745; margin-top:0;">For Batch Processing</h5>
                    <p><b>Recommended:</b> SJF or SRTF</p>
                    <p>These algorithms minimize average waiting time, making them efficient for batch processing where overall throughput matters more than individual response times.</p>
                </div>
                
                <div style="background-color:#fff6e6; padding:10px; border-radius:8px; height:100%;">
                    <h5 style="color:#fd7e14; margin-top:0;">For Mixed Workloads</h5>
                    <p><b>Recommended:</b> MLFQ</p>
                    <p>MLFQ provides a good balance between responsiveness for short jobs and fairness for long jobs, making it suitable for systems with varied workloads.</p>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        else:
            # No comparison data yet
            st.info("Run simulations with different algorithms to generate comparison data.")
            
            # Show algorithm selection guide
            st.markdown("""
            <div style="background-color:#e6f0ff; padding:15px; border-radius:10px; margin-top:15px;">
                <h4 style="color:#3366cc; margin-top:0;">Getting Started with Algorithm Comparison</h4>
                <ol>
                    <li>Add processes using the Process Management panel</li>
                    <li>Run a simulation with the current algorithm</li>
                    <li>Switch to a different algorithm and run the simulation again</li>
                    <li>Return to this panel to see performance comparisons</li>
                </ol>
                <p>This will help you understand the strengths and weaknesses of each scheduling approach with your specific workload.</p>
            </div>
            """, unsafe_allow_html=True)


def get_algorithm_details(algorithm_name: str) -> Dict[str, Any]:
    """
    Get detailed information about a specific scheduling algorithm.
    
    Args:
        algorithm_name: Name of the algorithm
        
    Returns:
        Dictionary with algorithm details
    """
    # Default info structure with required fields
    info = {
        'advantages': [],
        'disadvantages': [],
        'use_cases': [],
        'decision_logic': "",
        'icon': "🖥️",
        'color': "#3366cc",
        'how_it_works': "This algorithm schedules processes based on specific criteria.",
        'key_features': "Basic scheduling features."
    }
    
    # FCFS
    if "First-Come First-Served" in algorithm_name:
        info['icon'] = "🔢"
        info['color'] = "#4e73df"
        info['advantages'] = [
            "Simple and easy to implement",
            "No starvation - every process gets a chance to execute",
            "Fair in the sense that processes are executed in arrival order",
            "Low overhead - no sorting or complex decision making"
        ]
        info['disadvantages'] = [
            "Poor average waiting time",
            "Convoy effect - short processes can get stuck behind long ones",
            "No prioritization of important tasks",
            "Not suitable for interactive systems or time-sharing"
        ]
        info['use_cases'] = [
            "Batch processing systems where run time is not important",
            "Simple embedded systems with limited computing resources",
            "When process execution times are similar",
            "Background processing where fairness is more important than efficiency"
        ]
        info['decision_logic'] = """
# FCFS Decision Logic
def select_next_process(ready_queue):
    # Simply take the first process that arrived
    if ready_queue:
        return ready_queue[0]  # First process in queue
    return None
        """
        info['how_it_works'] = """
FCFS is the simplest scheduling algorithm. It works like a regular queue (first-in, first-out):

1. Processes join the ready queue as they arrive
2. The CPU takes the first process from the queue
3. The process runs until completion (no interruption)
4. The CPU then takes the next process from the queue

This is a non-preemptive algorithm, meaning once a process starts executing, it continues until it finishes, regardless of how long it takes or what other processes are waiting.
        """
        info['key_features'] = """
* **Non-preemptive**: Once a process starts, it runs to completion
* **FIFO Queue**: Processes are executed strictly in order of arrival
* **Simplicity**: Easiest scheduling algorithm to implement
* **Predictable**: Process execution order is determined solely by arrival time
* **No Starvation**: Every process eventually gets CPU time
        """
    
    # SJF
    elif "Shortest Job First" in algorithm_name and "Remaining Time" not in algorithm_name:
        info['icon'] = "⏱️"
        info['color'] = "#1cc88a"
        info['advantages'] = [
            "Optimal average waiting time for a given set of processes",
            "Favors short processes, which improves system responsiveness",
            "Reduces the average turnaround time",
            "Efficient when process burst times are known in advance"
        ]
        info['disadvantages'] = [
            "Requires advance knowledge of CPU burst time (often not available)",
            "Long processes may starve if short processes keep arriving",
            "Cannot be implemented practically without estimation techniques",
            "Difficult to predict burst times accurately in real systems"
        ]
        info['use_cases'] = [
            "Batch systems where execution times are known in advance",
            "Systems where shortest jobs should be prioritized",
            "Background processing with known workloads",
            "Systems where minimizing average wait time is critical"
        ]
        info['decision_logic'] = """
# SJF Decision Logic
def select_next_process(ready_queue):
    # Select the process with the smallest burst time
    if ready_queue:
        return min(ready_queue, key=lambda p: p.burst_time)
    return None
        """
        info['how_it_works'] = """
SJF selects processes based on their total execution time (burst time):

1. When the CPU is free, it examines all processes in the ready queue
2. It selects the process with the shortest burst time
3. That process runs to completion without interruption
4. The CPU then selects the next shortest job from the queue

This algorithm achieves optimal average waiting time, but requires knowing or estimating the burst time of each process in advance.
        """
        info['key_features'] = """
* **Non-preemptive**: Once a process starts, it runs to completion
* **Shortest Job Selection**: Selects the process with the minimum burst time
* **Optimal Waiting Time**: Provides the minimum average waiting time
* **Starvation Possible**: Long processes may never get CPU time if short processes keep arriving
* **Requires Prediction**: Needs to know or estimate the burst time of each process
        """
    
    # SRTF
    elif "Shortest Remaining Time First" in algorithm_name:
        info['icon'] = "⌛"
        info['color'] = "#36b9cc"
        info['advantages'] = [
            "Preemptive version of SJF - even more optimal for average waiting time",
            "Responsive to short processes that arrive after longer ones have started",
            "Minimizes average waiting time when arrival times vary",
            "Adapts well to dynamic workloads"
        ]
        info['disadvantages'] = [
            "Requires continuous monitoring of remaining burst time",
            "Higher overhead due to frequent context switches",
            "Long processes may starve if short processes keep arriving",
            "Difficult to implement in practice without estimation techniques"
        ]
        info['use_cases'] = [
            "Interactive systems where response time is critical",
            "Systems with a mix of short and long processes",
            "Real-time systems where minimizing wait time is important",
            "Dynamic environments where new processes arrive frequently"
        ]
        info['decision_logic'] = """
# SRTF Decision Logic
def select_next_process(ready_queue, current_process):
    if not ready_queue:
        return current_process
        
    # Find process with shortest remaining time
    shortest = min(ready_queue, key=lambda p: p.remaining_time)
    
    # If current process exists, compare with the shortest
    if current_process and current_process.remaining_time <= shortest.remaining_time:
        return current_process
    else:
        return shortest
        """
        info['how_it_works'] = """
SRTF is the preemptive version of SJF, focusing on remaining time rather than total burst time:

1. When a new process arrives, the scheduler compares its burst time with the remaining time of the currently running process
2. If the new process has a shorter burst time, the current process is preempted (interrupted)
3. The new process is given the CPU
4. This evaluation happens whenever a new process arrives or the current process completes

This approach prioritizes shorter processes even more aggressively than SJF, further reducing average waiting time.
        """
        info['key_features'] = """
* **Preemptive**: Current process can be interrupted when a process with shorter remaining time arrives
* **Dynamic Priority**: Processes with least remaining time get highest priority
* **Maximum Responsiveness**: Short processes get CPU time quickly
* **Frequent Context Switching**: May switch processes often as remaining times change
* **High Overhead**: Requires tracking remaining execution time for all processes
        """
    
    # Priority
    elif "Priority Scheduling" in algorithm_name:
        info['icon'] = "🔝" if "Non-preemptive" in algorithm_name else "⚡"
        info['color'] = "#e74a3b"
        info['advantages'] = [
            "Allows important processes to execute first",
            "Can reflect business or system priorities in scheduling",
            "Adaptable to different priority schemes (external vs. internal)",
            "Good for systems with clear priority hierarchies"
        ]
        info['disadvantages'] = [
            "Can lead to starvation of low-priority processes",
            "Requires priority assignment mechanism",
            "Priority inversion can occur without additional mechanisms",
            "May need aging to prevent indefinite blocking of low-priority tasks"
        ]
        info['use_cases'] = [
            "Systems where certain tasks are more important than others",
            "Real-time systems with critical and non-critical tasks",
            "Multi-user systems where users have different privilege levels",
            "Operating systems that need to prioritize system processes over user processes"
        ]
        
        if "Non-preemptive" in algorithm_name:
            info['decision_logic'] = """
# Non-preemptive Priority Scheduling Logic
def select_next_process(ready_queue):
    # Select the process with highest priority
    if ready_queue:
        return max(ready_queue, key=lambda p: p.priority)
    return None
            """
            info['how_it_works'] = """
Non-preemptive Priority Scheduling selects processes based on their assigned priority values:

1. Each process is assigned a priority value (usually higher value = higher priority)
2. When the CPU is free, it selects the process with the highest priority from the ready queue
3. Once selected, the process runs to completion without interruption
4. Then the next highest priority process is selected

This algorithm ensures that high-priority tasks get executed first, but once a process starts running, it will not be interrupted even if a higher priority process arrives.
            """
            info['key_features'] = """
* **Non-preemptive**: Once a process starts, it runs to completion regardless of priority
* **Priority-Based Selection**: Processes with higher priority values execute first
* **Needs Priority Assignment**: Requires a mechanism to assign priorities to processes
* **Starvation Possible**: Low priority processes may wait indefinitely
* **Aging Mechanism**: Often implemented to gradually increase priority of waiting processes
            """
        else:
            info['decision_logic'] = """
# Preemptive Priority Scheduling Logic
def select_next_process(ready_queue, current_process):
    if not ready_queue:
        return current_process
        
    # Find highest priority process
    highest_priority = max(ready_queue, key=lambda p: p.priority)
    
    # Preempt if new process has higher priority
    if current_process and current_process.priority >= highest_priority.priority:
        return current_process
    else:
        return highest_priority
            """
            info['how_it_works'] = """
Preemptive Priority Scheduling is more responsive to priority changes:

1. Each process has an assigned priority value
2. The CPU always executes the highest priority process in the ready queue
3. If a new process arrives with higher priority than the currently running process, the current process is immediately preempted
4. The higher priority process gets the CPU
5. The preempted process returns to the ready queue

This approach ensures that high-priority processes get immediate attention, even if it means interrupting a currently running process.
            """
            info['key_features'] = """
* **Preemptive**: Current process is interrupted when a higher priority process arrives
* **Immediate Response**: High priority processes get CPU time immediately
* **Dynamic Scheduling**: Continuously reevaluates priority at every process arrival
* **Higher Context Switching**: More overhead due to frequent process switching
* **Priority Inversion**: Can occur when high priority process waits for low priority process
            """
    
    # Round Robin
    elif "Round Robin" in algorithm_name:
        info['icon'] = "🔄"
        info['color'] = "#f6c23e"
        info['advantages'] = [
            "Fair allocation of CPU time to each process",
            "Good for interactive systems - no process waits too long",
            "No starvation - every process gets a time slice",
            "Good response time for short processes"
        ]
        info['disadvantages'] = [
            "Higher average waiting time compared to SJF",
            "Performance heavily depends on time quantum selection",
            "Too small quantum increases context switching overhead",
            "Too large quantum degrades to FCFS"
        ]
        info['use_cases'] = [
            "Interactive systems where fair response time is important",
            "Time-sharing systems with multiple users",
            "General-purpose operating systems",
            "Systems where fairness is more important than efficiency"
        ]
        info['decision_logic'] = """
# Round Robin Decision Logic
def select_next_process(ready_queue, current_process, time_quantum, time_used):
    if not ready_queue:
        return None
        
    # If current process has used its quantum, move to next
    if current_process and time_used >= time_quantum:
        # Move current process to end of queue
        ready_queue.remove(current_process)
        ready_queue.append(current_process)
        return ready_queue[0]
    # Otherwise continue with current process
    elif current_process and current_process in ready_queue:
        return current_process
    else:
        return ready_queue[0]
        """
        info['how_it_works'] = """
Round Robin is designed for time-sharing systems and gives each process a fair share of CPU time:

1. Each process gets a small unit of CPU time called a time quantum (typically 1-100 milliseconds)
2. After the time quantum expires, the process is preempted and added to the end of the ready queue
3. The CPU then selects the next process from the ready queue
4. This continues in a circular fashion, giving every process a turn

The time quantum size is critical - too small causes excessive context switching, too large makes it behave like FCFS.
        """
        info['key_features'] = """
* **Preemptive**: Processes are interrupted after using their time quantum
* **Time Slicing**: Each process gets a fixed time slice of CPU time
* **Fair Distribution**: CPU time is evenly distributed among all processes
* **Circular Queue**: Processes are executed in a circular order
* **Time Quantum Selection**: Performance depends heavily on choosing the right quantum size
        """
    
    # MLFQ
    elif "Multi-Level Feedback Queue" in algorithm_name:
        info['icon'] = "📊"
        info['color'] = "#6f42c1"
        info['advantages'] = [
            "Combines benefits of multiple scheduling approaches",
            "Adaptively handles different process types (I/O-bound vs CPU-bound)",
            "Prevents starvation through priority boosting",
            "Good for systems with varied workloads"
        ]
        info['disadvantages'] = [
            "Complex to implement and tune properly",
            "Performance depends on proper queue configuration",
            "Higher overhead due to queue management",
            "Difficult to predict behavior for specific workloads"
        ]
        info['use_cases'] = [
            "General-purpose operating systems",
            "Systems with mixed workloads (interactive and batch)",
            "Environments where process behavior varies over time",
            "Modern desktop operating systems (Windows, macOS, Linux)"
        ]
        info['decision_logic'] = """
# MLFQ Decision Logic
def select_next_process(queues, aging_interval, current_time, last_boost_time):
    # Check if we need to boost priorities (prevent starvation)
    if current_time - last_boost_time >= aging_interval:
        boost_all_processes(queues)
    
    # Check each queue from highest to lowest priority
    for queue in queues:
        if queue.processes:
            # Select first process in the highest non-empty queue
            process = queue.processes[0]
            
            # If process uses full quantum, demote it to lower queue
            # If process blocks for I/O, keep it in same queue
            # These rules are handled after execution
            
            return process
    
    return None
        """
        info['how_it_works'] = """
MLFQ uses multiple queues with different priorities and time quanta to balance responsiveness and throughput:

1. New processes enter the system at the highest priority queue
2. Each queue has a different time quantum (higher priority queues have shorter quanta)
3. If a process uses its entire time quantum, it is moved to a lower priority queue
4. If a process gives up the CPU before using its quantum (e.g., for I/O), it stays at the same priority level
5. Periodically, all processes are moved back to the top queue to prevent starvation (called priority boosting)

This approach gives preference to short, interactive processes while still allowing longer processes to make progress.
        """
        info['key_features'] = """
* **Multiple Priority Queues**: Uses several queues with different priorities
* **Dynamic Priority Adjustment**: Processes move between queues based on their behavior
* **Adaptive Time Slices**: Different time quanta for different priority levels
* **Priority Boosting**: Periodically elevates all processes to prevent starvation
* **Learning from Behavior**: Adapts to process characteristics over time
        """
    
    return info


def get_algorithm_details(algorithm_name: str) -> Dict[str, Any]:
    """
    Get detailed information about a specific scheduling algorithm.
    
    Args:
        algorithm_name: Name of the algorithm
        
    Returns:
        Dictionary with algorithm details
    """
    # Default info structure
    info = {
        'advantages': [],
        'disadvantages': [],
        'use_cases': [],
        'decision_logic': ""
    }
    
    # FCFS
    if "First-Come First-Served" in algorithm_name:
        info['advantages'] = [
            "Simple and easy to implement",
            "No starvation - every process gets a chance to execute",
            "Low overhead - no sorting or complex decision making"
        ]
        info['disadvantages'] = [
            "Poor average waiting time",
            "Convoy effect - short processes can get stuck behind long ones",
            "No prioritization of important tasks",
            "Not suitable for interactive systems"
        ]
        info['use_cases'] = [
            "Batch processing systems where run time is not important",
            "Simple embedded systems with limited computing resources",
            "When process execution times are similar"
        ]
        info['decision_logic'] = """
# FCFS Decision Logic
def select_next_process(ready_queue):
    # Simply take the first process that arrived
    if ready_queue:
        return ready_queue[0]  # First process in queue
    return None
        """
    
    # SJF
    elif "Shortest Job First" in algorithm_name:
        info['advantages'] = [
            "Optimal average waiting time for a given set of processes",
            "Favors short processes, which improves system responsiveness",
            "Reduces the average turnaround time"
        ]
        info['disadvantages'] = [
            "Requires advance knowledge of CPU burst time (often not available)",
            "Long processes may starve if short processes keep arriving",
            "Cannot be implemented practically without estimation techniques"
        ]
        info['use_cases'] = [
            "Batch systems where execution times are known in advance",
            "Systems where shortest jobs should be prioritized",
            "Background processing with known workloads"
        ]
        info['decision_logic'] = """
# SJF Decision Logic
def select_next_process(ready_queue):
    # Select the process with the smallest burst time
    if ready_queue:
        return min(ready_queue, key=lambda p: p.burst_time)
    return None
        """
    
    # SRTF
    elif "Shortest Remaining Time First" in algorithm_name:
        info['advantages'] = [
            "Preemptive version of SJF - even more optimal for average waiting time",
            "Responsive to short processes that arrive after longer ones have started",
            "Minimizes average waiting time when arrival times vary"
        ]
        info['disadvantages'] = [
            "Requires continuous monitoring of remaining burst time",
            "Higher overhead due to frequent context switches",
            "Long processes may starve if short processes keep arriving",
            "Difficult to implement in practice without estimation techniques"
        ]
        info['use_cases'] = [
            "Interactive systems where response time is critical",
            "Systems with a mix of short and long processes",
            "Real-time systems where minimizing wait time is important"
        ]
        info['decision_logic'] = """
# SRTF Decision Logic
def select_next_process(ready_queue, current_process):
    if not ready_queue:
        return current_process
        
    # Find process with shortest remaining time
    shortest = min(ready_queue, key=lambda p: p.remaining_time)
    
    # If current process exists, compare with the shortest
    if current_process and current_process.remaining_time <= shortest.remaining_time:
        return current_process
    else:
        return shortest
        """
    
    # Priority
    elif "Priority Scheduling" in algorithm_name:
        info['advantages'] = [
            "Allows important processes to execute first",
            "Can reflect business or system priorities in scheduling",
            "Adaptable to different priority schemes (external vs. internal)"
        ]
        info['disadvantages'] = [
            "Can lead to starvation of low-priority processes",
            "Requires priority assignment mechanism",
            "Priority inversion can occur without additional mechanisms"
        ]
        info['use_cases'] = [
            "Systems where certain tasks are more important than others",
            "Real-time systems with critical and non-critical tasks",
            "Multi-user systems where users have different privilege levels"
        ]
        
        if "Non-preemptive" in algorithm_name:
            info['decision_logic'] = """
# Non-preemptive Priority Scheduling Logic
def select_next_process(ready_queue):
    # Select the process with highest priority
    if ready_queue:
        return max(ready_queue, key=lambda p: p.priority)
    return None
            """
        else:
            info['decision_logic'] = """
# Preemptive Priority Scheduling Logic
def select_next_process(ready_queue, current_process):
    if not ready_queue:
        return current_process
        
    # Find highest priority process
    highest_priority = max(ready_queue, key=lambda p: p.priority)
    
    # Preempt if new process has higher priority
    if current_process and current_process.priority >= highest_priority.priority:
        return current_process
    else:
        return highest_priority
            """
    
    # Round Robin
    elif "Round Robin" in algorithm_name:
        info['advantages'] = [
            "Fair allocation of CPU time to each process",
            "Good for interactive systems - no process waits too long",
            "No starvation - every process gets a time slice",
            "Good response time for short processes"
        ]
        info['disadvantages'] = [
            "Higher average waiting time compared to SJF",
            "Performance heavily depends on time quantum selection",
            "Too small quantum increases context switching overhead",
            "Too large quantum degrades to FCFS"
        ]
        info['use_cases'] = [
            "Interactive systems where fair response time is important",
            "Time-sharing systems with multiple users",
            "General-purpose operating systems"
        ]
        info['decision_logic'] = """
# Round Robin Decision Logic
def select_next_process(ready_queue, current_process, time_quantum, time_used):
    if not ready_queue:
        return None
        
    # If current process has used its quantum, move to next
    if current_process and time_used >= time_quantum:
        # Move current process to end of queue
        ready_queue.remove(current_process)
        ready_queue.append(current_process)
        return ready_queue[0]
    # Otherwise continue with current process
    elif current_process and current_process in ready_queue:
        return current_process
    else:
        return ready_queue[0]
        """
    
    # MLFQ
    elif "Multi-Level Feedback Queue" in algorithm_name:
        info['advantages'] = [
            "Combines benefits of multiple scheduling approaches",
            "Adaptively handles different process types (I/O-bound vs CPU-bound)",
            "Prevents starvation through priority boosting",
            "Good for systems with varied workloads"
        ]
        info['disadvantages'] = [
            "Complex to implement and tune properly",
            "Performance depends on proper queue configuration",
            "Higher overhead due to queue management",
            "Difficult to predict behavior for specific workloads"
        ]
        info['use_cases'] = [
            "General-purpose operating systems",
            "Systems with mixed workloads (interactive and batch)",
            "Environments where process behavior varies over time"
        ]
        info['decision_logic'] = """
# MLFQ Decision Logic
def select_next_process(queues, aging_interval, current_time, last_boost_time):
    # Check if we need to boost priorities (prevent starvation)
    if current_time - last_boost_time >= aging_interval:
        boost_all_processes(queues)
    
    # Check each queue from highest to lowest priority
    for queue in queues:
        if queue.processes:
            # Select first process in the highest non-empty queue
            process = queue.processes[0]
            
            # If process uses full quantum, demote it to lower queue
            # If process blocks for I/O, keep it in same queue
            # These rules are handled after execution
            
            return process
    
    return None
        """
    
    return info
