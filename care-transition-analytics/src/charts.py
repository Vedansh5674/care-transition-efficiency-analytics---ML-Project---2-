"""Reusable Plotly charts used by the Streamlit dashboard."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def indicator_trend(frame: pd.DataFrame, column: str) -> go.Figure:
    fig = px.line(frame.sort_values("Date"), x="Date", y=column, markers=True)
    fig.update_layout(title=column, xaxis_title="Observed reporting date", yaxis_title="Reported count", hovermode="x unified")
    return fig


def summary_trend(frame: pd.DataFrame, period_column: str, measure: str) -> go.Figure:
    fig = px.line(frame, x=period_column, y=measure, markers=True)
    fig.update_layout(title=measure.replace("_", " "), xaxis_title=period_column, yaxis_title="Average reported count")
    return fig


def correlation_heatmap(frame: pd.DataFrame, title: str) -> go.Figure:
    fig = px.imshow(frame, text_auto=".2f", zmin=-1, zmax=1, color_continuous_scale="RdBu_r", aspect="auto")
    fig.update_layout(title=title, coloraxis_colorbar_title="Correlation")
    return fig
