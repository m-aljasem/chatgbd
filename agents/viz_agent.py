"""
Visualization Agent for generating interactive charts and plots.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import seaborn as sns
import matplotlib.pyplot as plt
import logging

logger = logging.getLogger(__name__)


class VisualizationAgent:
    """
    Agent for generating publication-quality visualizations.
    """
    
    def __init__(self, style: str = 'plotly', color_scheme: str = 'viridis'):
        """
        Initialize the Visualization Agent.
        
        Args:
            style: Visualization library to use ('plotly', 'seaborn', 'matplotlib')
            color_scheme: Color scheme for charts
        """
        self.style = style
        self.color_scheme = color_scheme
        sns.set_style("whitegrid")
    
    def plot_trends(self, df: pd.DataFrame, group_by: Optional[str] = None,
                   title: str = "Trend Over Time", 
                   x_col: str = 'year', y_col: str = 'value') -> go.Figure:
        """
        Create a trend line plot.
        
        Args:
            df: DataFrame with data
            group_by: Column to group by (e.g., 'location', 'cause')
            title: Plot title
            x_col: Column for x-axis
            y_col: Column for y-axis
            
        Returns:
            Plotly Figure object
        """
        if group_by and group_by in df.columns:
            fig = px.line(
                df, 
                x=x_col, 
                y=y_col, 
                color=group_by,
                title=title,
                labels={x_col: x_col.title(), y_col: y_col.title()}
            )
        else:
            # Aggregate if needed
            agg_df = df.groupby(x_col)[y_col].sum().reset_index()
            fig = px.line(
                agg_df,
                x=x_col,
                y=y_col,
                title=title
            )
        
        fig.update_layout(
            template='plotly_white',
            hovermode='x unified',
            font=dict(family="Arial", size=12)
        )
        return fig
    
    def plot_top_causes(self, df: pd.DataFrame, n: int = 10,
                       year: Optional[int] = None,
                       location: Optional[str] = None) -> go.Figure:
        """
        Create a horizontal bar chart of top N causes.
        
        Args:
            df: DataFrame with data
            n: Number of top causes to show
            year: Filter by specific year (optional)
            location: Filter by specific location (optional)
            
        Returns:
            Plotly Figure object
        """
        plot_df = df.copy()
        
        # Apply filters
        if year:
            plot_df = plot_df[plot_df['year'] == year]
        if location:
            if 'location' in plot_df.columns:
                plot_df = plot_df[plot_df['location'].str.lower() == location.lower()]
            elif 'location_name' in plot_df.columns:
                plot_df = plot_df[plot_df['location_name'].str.lower() == location.lower()]
        
        # Group by cause and sum values
        if 'cause' in plot_df.columns:
            cause_col = 'cause'
        elif 'cause_name' in plot_df.columns:
            cause_col = 'cause_name'
        else:
            raise ValueError("No 'cause' or 'cause_name' column found")
        
        top_causes = plot_df.groupby(cause_col)['value'].sum().nlargest(n).reset_index()
        top_causes = top_causes.sort_values('value', ascending=True)
        
        fig = go.Figure(data=[
            go.Bar(
                y=top_causes[cause_col],
                x=top_causes['value'],
                orientation='h',
                marker=dict(color=top_causes['value'], colorscale='Viridis')
            )
        ])
        
        title = f"Top {n} Causes"
        if year:
            title += f" in {year}"
        if location:
            title += f" - {location}"
        
        fig.update_layout(
            title=title,
            xaxis_title="Total Value",
            yaxis_title="Cause",
            template='plotly_white',
            height=400 + (n * 20)
        )
        
        return fig
    
    def plot_regional_comparison(self, df: pd.DataFrame, 
                                metric: str = 'value',
                                year: Optional[int] = None) -> go.Figure:
        """
        Create a comparison chart across regions.
        
        Args:
            df: DataFrame with data
            metric: Metric column to compare
            year: Filter by specific year (optional)
            
        Returns:
            Plotly Figure object
        """
        plot_df = df.copy()
        
        if year:
            plot_df = plot_df[plot_df['year'] == year]
        
        # Determine region column
        region_col = None
        for col in ['region', 'super_region', 'location']:
            if col in plot_df.columns:
                region_col = col
                break
        
        if not region_col:
            raise ValueError("No region/location column found for comparison")
        
        # Aggregate by region
        region_data = plot_df.groupby(region_col)[metric].sum().reset_index()
        region_data = region_data.sort_values(metric, ascending=False)
        
        fig = go.Figure(data=[
            go.Bar(
                x=region_data[region_col],
                y=region_data[metric],
                marker=dict(color=region_data[metric], colorscale='Blues')
            )
        ])
        
        title = f"Regional Comparison"
        if year:
            title += f" in {year}"
        
        fig.update_layout(
            title=title,
            xaxis_title="Region",
            yaxis_title=metric.title(),
            template='plotly_white',
            xaxis={'tickangle': -45}
        )
        
        return fig
    
    def plot_choropleth(self, df: pd.DataFrame, year: int,
                       location_col: str = 'location',
                       value_col: str = 'value') -> go.Figure:
        """
        Create a choropleth map (requires location codes).
        
        Args:
            df: DataFrame with data
            year: Year to visualize
            location_col: Column with location identifiers
            value_col: Column with values to map
            
        Returns:
            Plotly Figure object
        """
        plot_df = df[df['year'] == year].copy()
        
        # Aggregate by location
        location_data = plot_df.groupby(location_col)[value_col].sum().reset_index()
        
        fig = px.choropleth(
            location_data,
            locations=location_col,
            color=value_col,
            hover_name=location_col,
            color_continuous_scale="Viridis",
            title=f"Geographic Distribution in {year}"
        )
        
        fig.update_layout(
            template='plotly_white',
            geo=dict(showframe=False, showcoastlines=True)
        )
        
        return fig
    
    def plot_treemap(self, df: pd.DataFrame, 
                    hierarchy: List[str] = ['location', 'cause'],
                    value_col: str = 'value',
                    year: Optional[int] = None) -> go.Figure:
        """
        Create a treemap visualization.
        
        Args:
            df: DataFrame with data
            hierarchy: List of columns for hierarchical grouping
            value_col: Column with values
            year: Filter by specific year (optional)
            
        Returns:
            Plotly Figure object
        """
        plot_df = df.copy()
        
        if year:
            plot_df = plot_df[plot_df['year'] == year]
        
        # Validate hierarchy columns
        valid_hierarchy = [col for col in hierarchy if col in plot_df.columns]
        if not valid_hierarchy:
            raise ValueError(f"None of the hierarchy columns found: {hierarchy}")
        
        # Aggregate
        agg_df = plot_df.groupby(valid_hierarchy)[value_col].sum().reset_index()
        
        # Create path for treemap
        agg_df['path'] = agg_df[valid_hierarchy].agg(' / '.join, axis=1)
        
        fig = px.treemap(
            agg_df,
            path=['path'],
            values=value_col,
            title=f"Hierarchical Breakdown"
        )
        
        fig.update_layout(template='plotly_white')
        return fig
    
    def export_figure(self, fig: go.Figure, filename: str, 
                     format: str = 'png', width: int = 1200, height: int = 800):
        """
        Export figure to file.
        
        Args:
            fig: Plotly Figure object
            filename: Output filename
            format: Export format ('png', 'pdf', 'svg', 'html')
            width: Image width in pixels
            height: Image height in pixels
        """
        if format == 'html':
            fig.write_html(filename)
        elif format == 'png':
            fig.write_image(filename, width=width, height=height)
        elif format == 'pdf':
            fig.write_image(filename, format='pdf', width=width, height=height)
        elif format == 'svg':
            fig.write_image(filename, format='svg', width=width, height=height)
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        logger.info(f"Exported figure to {filename}")

