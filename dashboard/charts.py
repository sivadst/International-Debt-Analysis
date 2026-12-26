"""Chart conventions shared by all seven views."""

import json

import altair as alt
import pandas as pd
import plotly.express as px
import streamlit as st

from src.data_cleaning import DATA

NAVY, TEAL = "#264563", "#397A77"
PALETTE = [NAVY, TEAL, "#A66B22", "#815583", "#B54747", "#64748B"]


def money(value):
    if pd.isna(value):
        return "Unavailable"
    for scale, suffix in [(1e12, "tn"), (1e9, "bn"), (1e6, "m"), (1, "")]:
        if abs(value) >= scale:
            return f"\u0024{float(value) / scale:,.2f}{suffix}"
    return f"\u0024{value:,.2f}"


def plot(fig, description, height=300):
    fig.update_layout(
        height=height,
        margin=dict(l=4, r=22, t=12, b=4),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial, sans-serif", size=13, color=NAVY),
        legend=dict(orientation="h", y=-0.2, title_text=""),
        hoverlabel=dict(bgcolor="white"),
    )
    fig.update_xaxes(automargin=True, gridcolor="#E2E8F0", zeroline=False)
    fig.update_yaxes(automargin=True, gridcolor="#E2E8F0", zeroline=False)
    st.plotly_chart(fig, theme=None, config={"displayModeBar": False}, alt=description)


def bars(data, label, metric="value", unit="Current USD", height=310):
    if data.empty:
        st.info("No reported values for these filters.")
        return
    series = data.sort_values(metric).copy()
    series[metric] = series[metric].astype(float)
    series["label"] = series[label].map(
        lambda x: x if len(str(x)) < 24 else str(x)[:21] + "…"
    )
    if series.label.duplicated().any():
        series["label"] = series[label]
    fig = px.bar(
        series,
        y="label",
        x=metric,
        orientation="h",
        hover_name=label,
        color_discrete_sequence=[TEAL],
        custom_data=[label],
        labels={"label": "", "value": unit, metric: unit},
    )
    fig.update_traces(
        width=0.62,
        hovertemplate="%{customdata[0]}<br>%{x:,.4~f} " + unit + "<extra></extra>",
    )
    fig.update_yaxes(showgrid=False)
    plot(
        fig,
        f"{series.iloc[-1][label]} has the highest displayed value at {series.iloc[-1][metric]:,.3f} {unit}.",
        height,
    )


def trend(data, group=None, unit="Current USD", metric="value", height=310):
    if data.empty or data[metric].isna().all():
        st.info("No observations in the selected interval.")
        return
    frame = data.copy()
    frame[metric] = frame[metric].astype(float)
    # Insert gaps between non-consecutive observations so lines never bridge missing years.
    if not group:
        group = "series"
        frame[group] = unit
    x = range(frame.year.min(), frame.year.max() + 1)
    panel = frame.pivot(index="year", columns=group, values=metric).reindex(x)
    tidy = panel.reset_index().melt(id_vars="year", var_name=group, value_name="amount")
    fig = px.line(
        tidy,
        x="year",
        y="amount",
        color=group,
        markers=True,
        color_discrete_sequence=PALETTE,
        labels={"year": "", "amount": unit},
    )
    fig.update_traces(
        line_width=2.5,
        marker_size=5,
        connectgaps=False,
        hovertemplate="%{x} · %{y:,.4~f} " + unit + "<extra>%{fullData.name}</extra>",
    )
    fig.update_layout(showlegend=group != "series")
    fig.update_xaxes(
        showgrid=False,
        tickformat="d",
        tickvals=sorted({round(min(x) + i * (max(x) - min(x)) / 4) for i in range(5)}),
    )
    plot(
        fig,
        f"{unit} from {min(x)} to {max(x)} for {len(panel.columns)} series. Gaps mean no observation.",
        height,
    )


def world(data):
    world = json.loads((DATA / "boundaries.geojson").read_text())
    lookup = data.set_index("country_code")
    for feature in world["features"]:
        props = feature["properties"]
        key = props["code"]
        if key in lookup.index:
            props.update(
                name=lookup.at[key, "country_name"], usd=float(lookup.at[key, "value"])
            )
    chart = (
        alt.Chart(alt.Data(values=world["features"]))
        .mark_geoshape(stroke="white", strokeWidth=0.45)
        .encode(
            color=alt.condition(
                "isValid(datum.properties.usd)",
                alt.Color(
                    "properties.usd:Q",
                    title="USD",
                    scale=alt.Scale(type="sqrt", range=["#AED5CE", TEAL, NAVY]),
                    legend=alt.Legend(format="~s", orient="bottom"),
                ),
                alt.value("#E2E8F0"),
            ),
            tooltip=[
                alt.Tooltip("properties.name:N", title="Economy"),
                alt.Tooltip("properties.usd:Q", title="Current USD", format=",.1f"),
            ],
        )
        .project("equalEarth")
        .properties(height=360)
        .configure_view(stroke=None)
    )
    st.altair_chart(
        chart,
        width="stretch",
        alt="Reported external stock by economy. Gray areas have no selected observation.",
    )


def table(frame, name):
    if frame.empty:
        st.info("No records for this selection.")
        return
    shown = frame.copy()
    for col in shown.select_dtypes(include="object"):
        if col in (
            "value",
            "usd",
            "mean_usd",
            "range_usd",
            "running_usd",
            "share_pct",
            "minimum_usd",
            "maximum_usd",
        ):
            shown[col] = shown[col].astype(float)
    labels = {
        key: key.replace("_", " ")
        .capitalize()
        .replace("usd", "USD")
        .replace("pct", "%")
        for key in shown
    }
    labels.update(
        value="Value", usd="USD", change_pct="Annual change (%)", country_name="Economy"
    )
    for col in (
        "usd",
        "minimum_usd",
        "maximum_usd",
        "mean_usd",
        "range_usd",
        "running_usd",
        "share_pct",
        "change_pct",
    ):
        if col in shown:
            shown[col] = pd.to_numeric(shown[col]).map(
                lambda x: f"{x:,.2f}" if pd.notna(x) else "—"
            )
    st.dataframe(
        shown.rename(columns=labels),
        hide_index=True,
        height=min(390, 40 + len(frame) * 36),
        alt=f"{name.replace('_', ' ')} with {len(frame)} rows. Download for full precision.",
    )
    st.download_button(
        "Download CSV",
        frame.to_csv(index=False).encode("utf-8-sig"),
        name + ".csv",
        "text/csv",
        icon=":material/download:",
        on_click="ignore",
        key="download_" + name,
    )
