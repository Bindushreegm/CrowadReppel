"""Plotly visualization helpers for CrowdRipple."""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

CROWDING_COLORS = {
    "Low": "#22c55e",
    "Moderate": "#facc15",
    "High": "#fb923c",
    "Very high": "#f87171",
    "Over capacity": "#c084fc",
}


def _base_layout(title: str, height: int = 380, show_legend: bool = True) -> dict:
    """Consistent dark-mode Plotly layout with zero title/legend/axis overlap."""
    layout = dict(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(15,23,42,0.0)",
        plot_bgcolor="rgba(23,35,56,0.55)",
        font=dict(color="#e2e8f0", size=12, family="Inter, sans-serif"),
        title=dict(
            text=title,
            font=dict(color="#f8fafc", size=15),
            x=0.01,
            xanchor="left",
            y=0.97,
            yanchor="top",
        ),
        margin=dict(l=48, r=20, t=88 if show_legend else 58, b=56),
        xaxis=dict(
            automargin=True,
            gridcolor="rgba(148,163,184,0.12)",
            zerolinecolor="rgba(148,163,184,0.2)",
            tickangle=-20,
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(148,163,184,0.12)",
            zerolinecolor="rgba(148,163,184,0.2)",
        ),
        hoverlabel=dict(
            bgcolor="#0f172a",
            bordercolor="#38bdf8",
            font_color="#f8fafc",
        ),
    )
    if show_legend:
        layout["legend"] = dict(
            title_text="",
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11, color="#cbd5e1"),
        )
    else:
        layout["showlegend"] = False
    return layout


def plot_bus_occupancy(df: pd.DataFrame) -> go.Figure:
    """Bar chart of bus occupancy percentage per stop, colored by crowding level."""
    plot_df = df.copy()
    if "label" not in plot_df.columns:
        if "bus_id" in plot_df.columns:
            plot_df["label"] = plot_df["bus_id"].astype(str) + " · " + plot_df["stop_id"].astype(str)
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
        labels={"label": "Bus · Stop", y_col: y_title, "crowding_level": ""},
    )
    fig.update_traces(marker_line_width=0, opacity=0.92)
    if y_col == "crowding_percentage":
        fig.add_hline(
            y=100,
            line_dash="dot",
            line_color="#f87171",
            annotation_text="100% Capacity",
            annotation_position="top right",
            annotation_font_color="#fca5a5",
            annotation_font_size=11,
        )
    fig.update_layout(**_base_layout("Bus Occupancy & Crowding (%)", height=390, show_legend=True))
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
        text="count",
        labels={"crowding_level": "Crowding Level", "count": "Observations"},
    )
    fig.update_traces(textposition="outside", textfont_color="#e2e8f0", marker_line_width=0)
    layout = _base_layout("Crowding Classification Breakdown", height=370, show_legend=False)
    layout["xaxis"]["tickangle"] = 0
    fig.update_layout(**layout)
    return fig


def plot_crowded_stops(stops_demand_df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart ranking stops by total passenger boarding demand."""
    label_col = "stop_label" if "stop_label" in stops_demand_df.columns else "stop_id"
    sorted_df = stops_demand_df.sort_values("total_boarding", ascending=True)
    fig = px.bar(
        sorted_df,
        x="total_boarding",
        y=label_col,
        orientation="h",
        color="total_boarding",
        color_continuous_scale="YlOrRd",
        text="total_boarding",
        labels={"total_boarding": "Total Boarding", label_col: ""},
    )
    fig.update_traces(textposition="outside", textfont_color="#e2e8f0", marker_line_width=0)
    layout = _base_layout("Top Crowded Stops (Boarding Demand)", height=370, show_legend=False)
    layout["xaxis"]["tickangle"] = 0
    layout["coloraxis_showscale"] = False
    fig.update_layout(**layout)
    return fig


def plot_scheduled_vs_actual(events_df: pd.DataFrame) -> go.Figure:
    """Chart comparing scheduled vs actual arrival delay (minutes) per bus & stop."""
    plot_df = events_df.copy()
    plot_df["label"] = plot_df["bus_id"].astype(str) + " · " + plot_df["stop_id"].astype(str)

    fig = px.bar(
        plot_df,
        x="label",
        y="arrival_delay_min",
        color="bus_id" if "bus_id" in plot_df.columns else None,
        color_discrete_sequence=["#38bdf8", "#818cf8", "#34d399", "#fbbf24"],
        hover_data=[c for c in ["route_id", "stop_id", "scheduled_arrival", "actual_arrival", "arrival_delay_min"] if c in plot_df.columns],
        labels={"label": "Bus · Stop", "arrival_delay_min": "Delay (min)", "bus_id": ""},
    )
    fig.update_traces(marker_line_width=0, opacity=0.92)
    fig.add_hline(y=0, line_color="#64748b", line_width=1)
    fig.update_layout(**_base_layout("Scheduled vs. Actual Arrival Delay", height=390, show_legend=True))
    return fig


def plot_delay_by_stop(df: pd.DataFrame, value_col: str = "additional_delay", title: str = "Service Delay by Stop") -> go.Figure:
    """Bar chart of average or stop-level delay by stop."""
    grouped = df.groupby("stop_id", as_index=False)[value_col].mean()
    fig = px.bar(
        grouped,
        x="stop_id",
        y=value_col,
        color=value_col,
        color_continuous_scale="OrRd",
        text=grouped[value_col].round(2),
        labels={"stop_id": "Stop ID", value_col: "Delay (min)"},
    )
    fig.update_traces(textposition="outside", textfont_color="#e2e8f0", marker_line_width=0)
    layout = _base_layout(title, height=370, show_legend=False)
    layout["xaxis"]["tickangle"] = 0
    layout["coloraxis_showscale"] = False
    fig.update_layout(**layout)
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
            line=dict(color="#fb923c", width=3),
            marker=dict(size=9, line=dict(width=1.5, color="#0b1220")),
            fill="tozeroy",
            fillcolor="rgba(251,146,60,0.12)",
        ))
    if "additional_delay" in df.columns:
        fig.add_trace(go.Scatter(
            x=x_vals,
            y=df["additional_delay"],
            mode="lines+markers",
            name="Service Delay",
            line=dict(color="#38bdf8", width=2.5, dash="dot"),
            marker=dict(size=7),
        ))

    layout = _base_layout("Delay Propagation Across Stops", height=370, show_legend=True)
    layout["xaxis_title"] = "Stop Sequence"
    layout["yaxis_title"] = "Delay (min)"
    fig.update_layout(**layout)
    return fig


def plot_intervention_comparison(df: pd.DataFrame) -> go.Figure:
    """Grouped bar chart comparing Normal, Additional Bus, and Dispatch Adjustment."""
    x_vals = df["stop_label"] if "stop_label" in df.columns else df["stop_id"]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=x_vals,
        y=df["normal_delay"],
        name="Normal Operation",
        marker_color="#f87171",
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
        marker_color="#34d399",
    ))

    layout = _base_layout("Estimated Delay by Stop: Scenario Comparison", height=400, show_legend=True)
    layout["barmode"] = "group"
    layout["xaxis_title"] = "Stop Sequence"
    layout["yaxis_title"] = "Estimated Delay (min)"
    fig.update_layout(**layout)
    return fig


def plot_scenario_averages(summary_df: pd.DataFrame) -> go.Figure:
    """Horizontal summary bar chart comparing average delay across the 3 scenarios."""
    colors = ["#f87171", "#38bdf8", "#34d399"]
    fig = go.Figure(
        go.Bar(
            x=summary_df["Avg Delay (min)"],
            y=summary_df["Short Name"],
            orientation="h",
            marker_color=colors[: len(summary_df)],
            text=[f"{v:.2f} min" for v in summary_df["Avg Delay (min)"]],
            textposition="outside",
            textfont=dict(color="#f8fafc", size=12),
        )
    )
    layout = _base_layout("Average Delay by Scenario", height=260, show_legend=False)
    layout["xaxis"]["tickangle"] = 0
    layout["xaxis_title"] = "Avg Delay (min)"
    layout["yaxis"]["autorange"] = "reversed"
    fig.update_layout(**layout)
    return fig


def plot_ballari_map(
    stops_df: pd.DataFrame,
    crowded_stops_df: pd.DataFrame | None = None,
    crowded_buses_df: pd.DataFrame | None = None,
    route_stops_df: pd.DataFrame | None = None,
    map_style: str = "open-street-map",
) -> go.Figure:
    """Interactive Ballari City map with route corridors, crowding-colored markers, and data labels."""
    map_df = stops_df.copy()
    if map_df.empty or not {"latitude", "longitude"}.issubset(map_df.columns):
        fig = go.Figure()
        fig.update_layout(**_base_layout("Ballari City Stops Map (No coordinates loaded)", height=420, show_legend=False))
        return fig

    map_df["latitude"] = pd.to_numeric(map_df["latitude"], errors="coerce")
    map_df["longitude"] = pd.to_numeric(map_df["longitude"], errors="coerce")
    map_df = map_df.dropna(subset=["latitude", "longitude"]).copy()
    map_df["stop_id"] = map_df["stop_id"].astype(str)

    # Merge total boarding demand per stop (Member 2)
    if crowded_stops_df is not None and not crowded_stops_df.empty and "stop_id" in crowded_stops_df.columns:
        cs = crowded_stops_df[["stop_id", "total_boarding"]].copy()
        cs["stop_id"] = cs["stop_id"].astype(str)
        map_df = map_df.merge(cs, on="stop_id", how="left")
    if "total_boarding" not in map_df.columns:
        map_df["total_boarding"] = 0
    map_df["total_boarding"] = map_df["total_boarding"].fillna(0).astype(int)

    # Merge peak occupancy % and crowding level per stop (Member 2)
    if crowded_buses_df is not None and not crowded_buses_df.empty and "stop_id" in crowded_buses_df.columns:
        cb = crowded_buses_df.copy()
        cb["stop_id"] = cb["stop_id"].astype(str)
        peak_by_stop = (
            cb.sort_values("crowding_percentage", ascending=False)
            .groupby("stop_id", as_index=False)
            .first()[["stop_id", "crowding_percentage", "crowding_level", "occupancy", "capacity"]]
        )
        map_df = map_df.merge(peak_by_stop, on="stop_id", how="left")

    if "crowding_level" not in map_df.columns:
        map_df["crowding_level"] = "No data"
    map_df["crowding_level"] = map_df["crowding_level"].fillna("No data")
    if "crowding_percentage" not in map_df.columns:
        map_df["crowding_percentage"] = 0.0
    map_df["crowding_percentage"] = map_df["crowding_percentage"].fillna(0.0)

    # Build concise data-driven label for each Ballari stop
    def _make_label(row) -> str:
        short_name = str(row.get("name", row["stop_id"]))
        if len(short_name) > 22:
            short_name = short_name[:20] + "…"
        lvl = row["crowding_level"]
        pct = row["crowding_percentage"]
        brd = row["total_boarding"]
        if lvl != "No data":
            return f"{short_name} ({pct:.0f}% · {lvl} · {brd} brd)"
        return f"{short_name} ({brd} brd)"

    map_df["map_label"] = map_df.apply(_make_label, axis=1)
    map_df["marker_color"] = map_df["crowding_level"].map(
        lambda l: CROWDING_COLORS.get(l, "#38bdf8")
    )
    map_df["marker_size"] = map_df["total_boarding"].apply(lambda b: max(13, min(28, 12 + int(b) * 0.35)))

    fig = go.Figure()

    # 1. Draw Ballari route corridor lines if route_stops is provided
    if (
        route_stops_df is not None
        and not route_stops_df.empty
        and {"route_id", "stop_id", "stop_sequence"}.issubset(route_stops_df.columns)
    ):
        stop_coords = map_df.set_index("stop_id")[["latitude", "longitude"]].to_dict("index")
        route_palette = ["#2563eb", "#059669", "#d97706", "#7c3aed", "#db2777"]
        for idx, (rid, grp) in enumerate(route_stops_df.groupby("route_id", sort=True)):
            ordered = grp.sort_values("stop_sequence")
            lats, lons = [], []
            for sid in ordered["stop_id"].astype(str):
                if sid in stop_coords:
                    lats.append(stop_coords[sid]["latitude"])
                    lons.append(stop_coords[sid]["longitude"])
            if len(lats) >= 2:
                fig.add_trace(go.Scattermap(
                    lat=lats,
                    lon=lons,
                    mode="lines",
                    line=dict(width=4, color=route_palette[idx % len(route_palette)]),
                    name=f"Route {rid}",
                    hoverinfo="name",
                ))

    # 2. Plot stops grouped by crowding level so legend matches actual data categories
    level_order = ["Over capacity", "Very high", "High", "Moderate", "Low", "No data"]
    for lvl in level_order:
        sub = map_df[map_df["crowding_level"] == lvl]
        if sub.empty:
            continue
        color = CROWDING_COLORS.get(lvl, "#38bdf8")
        hover_texts = [
            (
                f"<b>{r.get('name', r['stop_id'])}</b> ({r['stop_id']})<br>"
                f"Crowding: <b>{r['crowding_level']}</b> ({r['crowding_percentage']:.1f}%)<br>"
                f"Total Boarding: <b>{r['total_boarding']}</b><br>"
                f"Status: {r.get('verification_status', 'unknown')}<br>"
                f"Coords: {r['latitude']:.4f}, {r['longitude']:.4f}"
            )
            for _, r in sub.iterrows()
        ]
        fig.add_trace(go.Scattermap(
            lat=sub["latitude"],
            lon=sub["longitude"],
            mode="markers+text",
            name=f"Crowding: {lvl}",
            marker=dict(size=sub["marker_size"], color=color, opacity=0.95),
            text=sub["map_label"],
            textposition="top right",
            textfont=dict(size=11, color="#0f172a" if map_style == "open-street-map" else "#f8fafc"),
            hovertext=hover_texts,
            hoverinfo="text",
        ))

    center_lat = float(map_df["latitude"].mean()) if not map_df.empty else 15.1455
    center_lon = float(map_df["longitude"].mean()) if not map_df.empty else 76.9245

    fig.update_layout(
        title=dict(
            text="Ballari City Bus Map — Stops & Corridors Labeled by Crowding & Demand",
            font=dict(color="#f8fafc", size=15),
            x=0.01,
            y=0.98,
        ),
        map=dict(
            style=map_style,
            center=dict(lat=center_lat, lon=center_lon),
            zoom=13.0,
        ),
        height=480,
        margin=dict(l=0, r=0, t=72, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e2e8f0"),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.01,
            xanchor="left",
            x=0.0,
            bgcolor="rgba(15,23,42,0.75)",
            font=dict(size=11, color="#f8fafc"),
        ),
    )
    return fig

