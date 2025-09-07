"""
Chart components for data visualization
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from typing import Optional, Dict, Any, List

def create_line_chart(data: pd.DataFrame, x: str, y: str, title: str, 
                     color: Optional[str] = None, **kwargs) -> go.Figure:
    """Create a line chart"""
    fig = px.line(
        data, 
        x=x, 
        y=y, 
        title=title,
        color=color,
        **kwargs
    )
    fig.update_layout(
        height=400,
        showlegend=True,
        xaxis_title=x.replace('_', ' ').title(),
        yaxis_title=y.replace('_', ' ').title()
    )
    return fig

def create_bar_chart(data: pd.DataFrame, x: str, y: str, title: str,
                    orientation: str = 'v', color_scale: str = 'Viridis',
                    **kwargs) -> go.Figure:
    """Create a bar chart"""
    if orientation == 'h':
        fig = px.bar(
            data,
            x=x,
            y=y,
            title=title,
            orientation='h',
            color=x if color_scale else None,
            color_continuous_scale=color_scale,
            **kwargs
        )
    else:
        fig = px.bar(
            data,
            x=x,
            y=y,
            title=title,
            color=x if color_scale else None,
            color_continuous_scale=color_scale,
            **kwargs
        )
    
    fig.update_layout(
        height=400,
        showlegend=False,
        xaxis_title=x.replace('_', ' ').title(),
        yaxis_title=y.replace('_', ' ').title()
    )
    return fig

def create_pie_chart(data: pd.DataFrame, values: str, names: str, title: str,
                    **kwargs) -> go.Figure:
    """Create a pie chart"""
    fig = px.pie(
        data,
        values=values,
        names=names,
        title=title,
        **kwargs
    )
    fig.update_layout(
        height=400,
        showlegend=True
    )
    return fig

def create_scatter_plot(data: pd.DataFrame, x: str, y: str, title: str,
                       color: Optional[str] = None, size: Optional[str] = None,
                       **kwargs) -> go.Figure:
    """Create a scatter plot"""
    fig = px.scatter(
        data,
        x=x,
        y=y,
        title=title,
        color=color,
        size=size,
        **kwargs
    )
    fig.update_layout(
        height=400,
        showlegend=True,
        xaxis_title=x.replace('_', ' ').title(),
        yaxis_title=y.replace('_', ' ').title()
    )
    return fig

def render_chart_with_insights(data: pd.DataFrame, chart_type: str, 
                              x: str, y: str, title: str, 
                              insights: Optional[List[str]] = None,
                              **kwargs) -> go.Figure:
    """Render a chart with insights annotations"""
    # Create the base chart
    if chart_type == 'bar':
        fig = create_bar_chart(data, x, y, title, **kwargs)
    elif chart_type == 'line':
        fig = create_line_chart(data, x, y, title, **kwargs)
    elif chart_type == 'pie':
        fig = create_pie_chart(data, x, y, title, **kwargs)
    elif chart_type == 'scatter':
        fig = create_scatter_plot(data, x, y, title, **kwargs)
    else:
        # Default to bar chart
        fig = create_bar_chart(data, x, y, title, **kwargs)
    
    # Add insights as annotations if provided
    if insights:
        # Add text annotations for insights
        for i, insight in enumerate(insights):
            fig.add_annotation(
                x=0.5,
                y=1.1 - (i * 0.1),
                xref="paper",
                yref="paper",
                text=f"💡 {insight}",
                showarrow=False,
                font=dict(size=12, color="blue"),
                bgcolor="rgba(255,255,255,0.8)",
                bordercolor="blue",
                borderwidth=1
            )
    
    return fig