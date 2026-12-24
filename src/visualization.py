"""Plotly visualization helpers for CrowdRipple."""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

CROWDING_COLORS = {
    "Low": "#22c55e",
    "Moderate": "#eab308",
    "High": "#f97316",
    "Very high": "#ef4444",
    "Over capacity": "#a855f7",
}

DARK_LAYOUT = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(23,35,56,0.65)",
    font=dict(color="#f1f5f9", size=13),
    title_font=dict(color="#ffffff", size=16),
    margin=dict(l=50, r=25, t=65, b=70),
    xaxis=dict(automargin=True, gridcolor="rgba(148,163,184,0.18)"),
    yaxis=dict(automargin=True, gridcolor="rgba(148,163,184,0.18)"),
)


def plot_bus_occupancy(df: pd.DataFrame) -> go.Figure:
    """Bar chart of bus occupancy percentage per stop, colored by crowding level."""
    plot_df = df.copy()
    if "label" not in plot_df.columns:
        if "bus_id" in plot_df.columns:
            plot_df["label"] = plot_df["bus_id"].astype(str) + " @ " + plot_df["stop_id"].astype(str)
        else:
            plot_df["label"] = plot_df["stop_id"].astype(str)

    y_col = "crowding_percentage" if "crowding_percentage" in plot_df.columns else "occupancy"
    y_title = "Occupancy (%)" if y_col == "crowding_percentage" else "Passengers"

    fig = px.bar(
        plot_df,
        x="label",
        y=y_col,
        color="crowding_level" if "crowding_level" in plot_df.columns else None,
        color_discrete_map=CROWDING_COLORS,
        hover_data=[c for c in ["bus_id", "route_id", "stop_id", "occupancy", "capacity", "crowding_level"] if c in plot_df.columns],
        title="Bus Occupancy & Crowding Level",
        labels={"label": "Bus / Stop", y_col: y_title, "crowding_level": "Crowding"},
    )
    if y_col == "crowding_percentage":
        fig.add_hline(
            y=100,
            line_dash="dash",
            line_color="#ef4444",
            annotation_text="100% Capacity",
            annotation_position="top right",
            annotation_font_color="#fca5a5",
        )
    fig.update_layout(
        legend=dict(orientation="h", yanchor="top", y=-0.25, xanchor="center", x=0.5),
        **DARK_LAYOUT,
    )
    return fig


def plot_crowding_distribution(df: pd.DataFrame) -> go.Figure:
    """Bar chart showing observation counts per crowding classification."""
    counts = (
        df["crowding_level"]
        .value_counts()
        .reindex(["Low", "Moderate", "High", "Very high", "Over capacity"], fill_value=0)
        .reset_index()
    )
    counts.columns = ["crowding_level", "count"]

    fig = px.bar(
        counts,
        x="crowding_level",
        y="count",
        color="crowding_level",
        color_discrete_map=CROWDING_COLORS,
        title="Crowding Classification Breakdown",
        labels={"crowding_level": "Crowding Category", "count": "Observations"},
    )
    fig.update_layout(showlegend=False, **DARK_LAYOUT)
    return fig


def plot_crowded_stops(stops_demand_df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart ranking stops by total passenger boarding demand."""
    label_col = "stop_label" if "stop_label" in stops_demand_df.columns else "stop_id"
    fig = px.bar(
        stops_demand_df.sort_values("total_boarding", ascending=True),
        x="total_boarding",
        y=label_col,
        orientation="h",
        color="total_boarding",
        color_continuous_scale="YlOrRd",
        title="Crowded Stops (Total Boarding Demand)",
        labels={"total_boarding": "Boarding", label_col: ""},
    )
    fig.update_layout(
        coloraxis_colorbar=dict(title="Boarding"),
        **DARK_LAYOUT,
    )
    return fig


def plot_scheduled_vs_actual(events_df: pd.DataFrame) -> go.Figure:
    """Chart comparing scheduled vs actual arrival delay (minutes) per bus & stop."""
    plot_df = events_df.copy()
    plot_df["label"] = plot_df["bus_id"].astype(str) + " @ " + plot_df["stop_id"].astype(str)

    fig = px.bar(
        plot_df,
        x="label",
        y="arrival_delay_min",
        color="bus_id" if "bus_id" in plot_df.columns else None,
        hover_data=[c for c in ["route_id", "stop_id", "scheduled_arrival", "actual_arrival", "arrival_delay_min"] if c in plot_df.columns],
        title="Scheduled vs. Actual Arrival Delay (min)",
        labels={"label": "Bus / Stop", "arrival_delay_min": "Delay (min)", "bus_id": "Bus"},
    )
    fig.add_hline(y=0, line_color="#94a3b8", line_width=1)
    fig.update_layout(
        legend=dict(orientation="h", yanchor="top", y=-0.25, xanchor="center", x=0.5),
        **DARK_LAYOUT,
    )
    return fig


def plot_delay_by_stop(df: pd.DataFrame, value_col: str = "additional_delay", title: str = "Delay by Stop (min)") -> go.Figure:
    """Bar chart of average or stop-level delay by stop."""
    grouped = df.groupby("stop_id", as_index=False)[value_col].mean()
    fig = px.bar(
        grouped,
        x="stop_id",
        y=value_col,
        color=value_col,
        color_continuous_scale="OrRd",
        title=title,
        labels={"stop_id": "Stop ID", value_col: "Delay (min)"},
    )
    fig.update_layout(
        coloraxis_colorbar=dict(title="Min"),
        **DARK_LAYOUT,
    )
    return fig


def plot_delay_propagation(df: pd.DataFrame) -> go.Figure:
    """Line chart showing delay propagation across stops."""
    fig = go.Figure()
    x_vals = df["stop_label"] if "stop_label" in df.columns else df["stop_id"]

    if "propagated_delay" in df.columns:
        fig.add_trace(go.Scatter(
            x=x_vals,
            y=df["propagated_delay"],
            mode="lines+markers",
            name="Propagated Delay",
            line=dict(color="#f97316", width=3),
            marker=dict(size=9),
        ))
    if "additional_delay" in df.columns:
        fig.add_trace(go.Scatter(
            x=x_vals,
            y=df["additional_delay"],
            mode="lines+markers",
            name="Additional Service Delay",
            line=dict(color="#38bdf8", width=2, dash="dot"),
            marker=dict(size=7),
        ))

    fig.update_layout(
        title="Delay Propagation Across Stops",
        xaxis_title="Stop Sequence",
        yaxis_title="Delay (minutes)",
        legend=dict(orientation="h", yanchor="top", y=-0.28, xanchor="center", x=0.5),
        **DARK_LAYOUT,
    )
    return fig


def plot_intervention_comparison(df: pd.DataFrame) -> go.Figure:
    """Grouped bar chart comparing Normal, Additional Bus, and Dispatch Adjustment."""
    x_vals = df["stop_label"] if "stop_label" in df.columns else df["stop_id"]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=x_vals,
        y=df["normal_delay"],
        name="Normal Operation",
        marker_color="#ef4444",
    ))
    fig.add_trace(go.Bar(
        x=x_vals,
        y=df["additional_bus_delay"],
        name="Additional Bus",
        marker_color="#38bdf8",
    ))
    fig.add_trace(go.Bar(
        x=x_vals,
        y=df["dispatch_adjustment_delay"],
        name="Dispatch Adjustment",
        marker_color="#22c55e",
    ))

    fig.update_layout(
        barmode="group",
        title="Intervention Scenario Comparison by Stop",
        xaxis_title="Stop Sequence",
        yaxis_title="Estimated Delay (minutes)",
        legend=dict(orientation="h", yanchor="top", y=-0.28, xanchor="center", x=0.5),
        **DARK_LAYOUT,
    )
    return fig
