import pandas as pd
import altair as alt
import streamlit as st
import numpy as np
import random
from typing import List, Dict, Any, Optional

from algorithms.base import SchedulingAlgorithm


def create_gantt_chart(algorithm: SchedulingAlgorithm, width: int = 700, height: int = 300) -> alt.Chart:
    """
    Create an enhanced Gantt chart visualization of the algorithm's execution history.
    
    Args:
        algorithm: The scheduling algorithm with execution history
        width: Chart width in pixels
        height: Chart height in pixels
        
    Returns:
        Altair chart object
    """
    if not algorithm.execution_history:
        # Return empty chart with message if no execution history
        empty_df = pd.DataFrame([{'message': 'No execution history yet. Start the simulation.'}])
        return alt.Chart(empty_df).mark_text(
            fontSize=16,
            color='#666666',
            align='center'
        ).encode(
            text='message:N'
        ).properties(width=width, height=height)
    
    # Convert execution history to DataFrame with enhanced data
    data = []
    
    # Process colors - extract them from the actual processes when available
    process_colors = {}
    for process in algorithm.all_processes:
        process_colors[process.name] = getattr(process, 'color', None)
    
    # Default vibrant colors if not specified
    default_colors = [
        "#4285F4", "#EA4335", "#FBBC05", "#34A853",  # Google colors
        "#00B0FF", "#FF6D00", "#AA00FF", "#00C853",  # Material vibrant
        "#1E88E5", "#D81B60", "#8E24AA", "#3949AB",  # Material muted
        "#00ACC1", "#43A047", "#7CB342", "#C0CA33",  # More greens/blues
        "#FFB300", "#F4511E", "#6D4C41", "#757575"   # Oranges/browns/grays
    ]
    
    # Build data for visualization
    for i, entry in enumerate(algorithm.execution_history):
        process_name = entry['process_name']
        process_id = entry['process_id']
        
        # Skip idle periods for cleaner visualization or include them with distinct styling
        if process_name == 'Idle':
            # Optionally include idle times with special styling
            start_time = entry['time']
            end_time = start_time + entry['duration']
            
            data.append({
                'Process': 'Idle',
                'ProcessID': None,
                'Start': start_time,
                'End': end_time,
                'Duration': entry['duration'],
                'State': 'Idle',
                'Color': '#EEEEEE',  # Light gray for idle
                'Index': i,
                'IsIdle': True
            })
            continue
            
        start_time = entry['time']
        end_time = start_time + entry['duration']
        
        # Get process color
        color = process_colors.get(process_name)
        if not color:
            # Assign a consistent color based on process name
            seed = sum(ord(c) for c in process_name)
            random.seed(seed)
            color = default_colors[seed % len(default_colors)]
            process_colors[process_name] = color
        
        data.append({
            'Process': process_name,
            'ProcessID': process_id,
            'Start': start_time,
            'End': end_time,
            'Duration': entry['duration'],
            'State': entry['state'],
            'Color': color,
            'Index': i,
            'IsIdle': False
        })
    
    if not data:
        # Return empty chart if no data (should not happen with idle included)
        empty_df = pd.DataFrame([{'message': 'No processes have been executed yet.'}])
        return alt.Chart(empty_df).mark_text(
            fontSize=16,
            color='#666666',
            align='center'
        ).encode(
            text='message:N'
        ).properties(width=width, height=height)
    
    df = pd.DataFrame(data)
    
    # Create a more visually appealing Gantt chart
    
    # 1. Background grid for better readability
    grid = alt.Chart(pd.DataFrame({'y': df['Process'].unique()})).mark_rule(
        color='#EEEEEE',
        strokeWidth=1
    ).encode(
        y='y:N'
    )
    
    # 2. Main Gantt chart with process-specific colors and rounded bars
    chart = alt.Chart(df).mark_bar(
        cornerRadiusTopLeft=4,
        cornerRadiusTopRight=4,
        cornerRadiusBottomLeft=4,
        cornerRadiusBottomRight=4,
        stroke='white',
        strokeWidth=1,
        tooltip=True
    ).encode(
        x=alt.X('Start:Q', title='Time', scale=alt.Scale(nice=False)),
        x2=alt.X2('End:Q'),
        y=alt.Y('Process:N', title='Process', sort=None),
        color=alt.Color(
            'Process:N',
            scale=alt.Scale(
                domain=list(process_colors.keys()),
                range=list(process_colors.values())
            ),
            legend=alt.Legend(orient='top', title='Process')
        ),
        opacity=alt.condition(
            alt.datum.IsIdle,
            alt.value(0.3),  # Lower opacity for idle periods
            alt.value(0.9)   # Higher opacity for active processes
        ),
        tooltip=[
            alt.Tooltip('Process:N', title='Process'),
            alt.Tooltip('Start:Q', title='Start Time'),
            alt.Tooltip('End:Q', title='End Time'),
            alt.Tooltip('Duration:Q', title='Duration'),
            alt.Tooltip('State:N', title='Process State')
        ]
    ).properties(
        width=width,
        height=height,
        title={
            "text": "CPU Scheduling Gantt Chart",
            "fontSize": 18,
            "font": "Arial",
            "color": "#333333",
            "anchor": "start"
        }
    )
    
    # 3. Add text labels inside bars for duration (only on wider blocks)
    text = alt.Chart(df).mark_text(
        align='center',
        baseline='middle',
        fontSize=10,
        fontWeight='bold'
    ).encode(
        x=alt.X('Start:Q'),
        x2=alt.X2('End:Q'),
        y=alt.Y('Process:N'),
        text=alt.Text('Duration:Q'),
        color=alt.condition(
            alt.datum.Duration >= 2,  # Only show text on wider blocks
            alt.value('white'),
            alt.value('transparent')
        )
    )
    
    # 4. Add timeline markers with cleaner spacing
    max_time = max(df['End']) if len(df) > 0 else 10
    tick_interval = max(1, (max_time // 20))  # Adjust tick intervals for better readability
    timeline_df = pd.DataFrame({'time': range(0, int(max_time) + 1, tick_interval)})
    
    # Major timeline ticks
    timeline = alt.Chart(timeline_df).mark_rule(
        strokeDash=[2, 2],
        opacity=0.6,
        color='#999999'
    ).encode(
        x='time:Q'
    )
    
    # Timeline labels
    timeline_text = alt.Chart(timeline_df).mark_text(
        baseline='top',
        fontSize=10,
        color='#666666',
        dy=10
    ).encode(
        x='time:Q',
        y=alt.value(height + 5),
        text='time:Q'
    )
    
    # 5. Add current time indicator if simulation is running
    current_time_df = pd.DataFrame([{'time': algorithm.current_time}])
    current_time_marker = alt.Chart(current_time_df).mark_rule(
        strokeWidth=2,
        color='red',
        strokeDash=[1, 0]
    ).encode(
        x='time:Q'
    )
    
    current_time_label = alt.Chart(current_time_df).mark_text(
        baseline='bottom',
        fontSize=10,
        fontWeight='bold',
        color='red',
        dy=-5
    ).encode(
        x='time:Q',
        text=alt.Text('time:Q', format='.0f'),
        y=alt.value(0)
    )
    
    # Combine all elements
    result = (grid + chart + text + timeline + timeline_text + 
              current_time_marker + current_time_label).configure_view(
        strokeWidth=0
    ).configure_axis(
        labelFontSize=12,
        titleFontSize=14,
        titleFontWeight='normal',
        labelColor='#666666',
        titleColor='#333333'
    )
    
    return result


def create_live_gantt_chart(algorithm: SchedulingAlgorithm, width: int = 700, height: int = 300) -> alt.Chart:
    """
    Create an enhanced Gantt chart specifically for live updating during simulation.
    This version highlights the current process and shows more detail about the current state.
    
    Args:
        algorithm: The scheduling algorithm with execution history
        width: Chart width in pixels
        height: Chart height in pixels
        
    Returns:
        Altair chart object
    """
    # Get the basic Gantt chart
    chart = create_gantt_chart(algorithm, width, height)
    
    # If there's a current process, add visual enhancement to highlight it
    current_process = algorithm.current_process
    if current_process and algorithm.execution_history:
        # Create a pulsing highlight for the current process
        highlight_df = pd.DataFrame([{
            'Process': current_process.name,
            'time': algorithm.current_time,
            'label': f'Current Position (Time: {algorithm.current_time})'
        }])
        
        # Current process indicator (animated in the frontend via CSS)
        highlight = alt.Chart(highlight_df).mark_circle(
            color='#FF4444',
            size=120,
            opacity=0.8,
            strokeWidth=2,
            stroke='white'
        ).encode(
            x='time:Q',
            y='Process:N',
            tooltip=['label']
        )
        
        # Add an animated pointer to make it more noticeable
        pointer = alt.Chart(highlight_df).mark_text(
            fontSize=20,
            color='#FF4444',
            baseline='middle',
            align='center',
            text='⏰'  # Clock emoji as the pointer
        ).encode(
            x='time:Q',
            y=alt.Y('Process:N', title='Process'),
            tooltip=['label']
        )
        
        # Add these highlights to the chart
        chart = alt.layer(chart, highlight, pointer)
    
    return chart

