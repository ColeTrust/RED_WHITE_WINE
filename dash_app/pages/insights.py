import dash
from dash import html, dcc, callback, Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px
import pandas as pd

from data_loader import load_wine_data, COLOR_MAP, NUMERIC_COLS, pretty

dash.register_page(__name__, path="/insights", name="Business Insights")

df = load_wine_data()
driver_cols = [c for c in NUMERIC_COLS if c != "quality"]
corr_with_quality = df[driver_cols + ["quality"]].corr()["quality"].drop("quality").sort_values()

layout = html.Div([
    html.H2("Business Insights", className="page-title"),
    html.P("Click any bar below to see how that variable relates to quality on the right.",
           className="page-subtitle"),

    dbc.Row([
        dbc.Col(html.Div([
            html.H5("Correlation of Each Variable with Quality"),
            dcc.Graph(id="ins-corr-bar"),
        ], className="chart-card"), md=6),
        dbc.Col(html.Div([
            html.H5(id="ins-scatter-title"),
            dcc.Graph(id="ins-cross-scatter"),
        ], className="chart-card"), md=6),
    ]),

    html.Div([
        html.H5("Combined Effect: Alcohol and Volatile Acidity Together"),
        dcc.Graph(id="ins-heatmap"),
    ], className="chart-card"),

    html.Div([
        html.H5("Recommendations for VineVista Management"),
        html.Ul([
            html.Li("Alcohol content is the strongest single positive quality driver - "
                    "current fermentation practice that pushes alcohol slightly higher, "
                    "within style constraints, is worth protecting."),
            html.Li("Volatile acidity and chlorides are the strongest negative drivers - "
                    "tightening QC thresholds on these two during production is likely to "
                    "have the biggest impact per unit of effort."),
            html.Li("Sulphate dosing shows diminishing returns past the middle of the "
                    "observed range - there is no evidence more is better once a moderate "
                    "level is reached."),
            html.Li("Wines that combine above-average alcohol with low volatile acidity "
                    "score noticeably higher than either trait alone - this pairing is a "
                    "good joint target for premium-tier batches."),
            html.Li("Wine colour by itself is a weak quality signal - white edges out red "
                    "on average, but the within-group spread is much larger than the "
                    "between-group gap, so blanket colour-based decisions aren't well "
                    "supported by this data."),
        ]),
    ], className="insight-box"),
])


@callback(Output("ins-corr-bar", "figure"), Input("ins-corr-bar", "id"))
def corr_bar(_):
    fig = px.bar(corr_with_quality, orientation="h",
                 labels={"value": "Correlation with Quality", "index": ""},
                 color=corr_with_quality.values, color_continuous_scale="RdBu_r")
    fig.update_yaxes(ticktext=[pretty(c) for c in corr_with_quality.index],
                      tickvals=corr_with_quality.index)
    fig.update_layout(height=420, coloraxis_showscale=False, margin=dict(t=20))
    return fig


@callback(
    Output("ins-cross-scatter", "figure"),
    Output("ins-scatter-title", "children"),
    Input("ins-corr-bar", "clickData"),
)
def cross_filtered_scatter(click_data):
    variable = click_data["points"][0]["y"] if click_data else "alcohol"
    fig = px.scatter(df, x=variable, y="quality", color="color", trendline="ols",
                      opacity=0.35, color_discrete_map=COLOR_MAP,
                      labels={variable: pretty(variable), "quality": "Quality Score"})
    fig.update_layout(height=420, margin=dict(t=20))
    return fig, f"{pretty(variable)} vs Quality"


@callback(Output("ins-heatmap", "figure"), Input("ins-heatmap", "id"))
def combined_heatmap(_):
    dff = df.copy()
    dff["alcohol_band"] = pd.qcut(dff["alcohol"], 5, duplicates="drop")
    dff["va_band"] = pd.qcut(dff["volatile_acidity"], 5, duplicates="drop")
    pivot = dff.pivot_table(index="va_band", columns="alcohol_band", values="quality",
                             aggfunc="mean", observed=True)
    pivot.index = [f"{iv.left:.2f}-{iv.right:.2f}" for iv in pivot.index]
    pivot.columns = [f"{iv.left:.1f}-{iv.right:.1f}" for iv in pivot.columns]
    fig = px.imshow(pivot, text_auto=".2f", color_continuous_scale="RdYlGn", aspect="auto",
                     labels=dict(x="Alcohol Band (%)", y="Volatile Acidity Band", color="Avg Quality"))
    fig.update_layout(height=420, margin=dict(t=20))
    return fig
