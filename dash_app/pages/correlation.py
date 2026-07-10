import dash
from dash import html, dcc, callback, Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px

from data_loader import load_wine_data, COLOR_MAP, NUMERIC_COLS, pretty

dash.register_page(__name__, path="/correlation", name="Correlation Analysis")

df = load_wine_data()
default_vars = ["fixed_acidity", "volatile_acidity", "citric_acid", "residual_sugar",
                 "chlorides", "density", "ph", "sulphates", "alcohol", "quality"]

layout = html.Div([
    html.H2("Correlation Analysis", className="page-title"),
    html.P("See which chemistry variables move together, and which ones actually relate to quality.",
           className="page-subtitle"),

    html.Div([
        html.Label("Variables to include"),
        dcc.Checklist(
            id="corr-vars",
            options=[{"label": " " + pretty(c), "value": c} for c in NUMERIC_COLS],
            value=default_vars, inline=True, className="mt-2",
        ),
    ], className="control-panel"),

    html.Div([
        html.H5("Correlation Heatmap"),
        dcc.Graph(id="corr-heatmap"),
    ], className="chart-card"),

    dbc.Row([
        dbc.Col([
            html.Label("Pairwise Comparison Variables"),
            dcc.Dropdown(
                id="corr-scatter-vars",
                options=[{"label": pretty(c), "value": c} for c in NUMERIC_COLS],
                value=["alcohol", "volatile_acidity", "sulphates", "quality"],
                multi=True,
            ),
        ], md=8),
    ], className="mb-2"),

    html.Div(html.Div(dcc.Graph(id="corr-scatter-matrix"), className="chart-card")),

    html.Div(id="corr-insight", className="insight-box"),
])


@callback(
    Output("corr-heatmap", "figure"),
    Output("corr-insight", "children"),
    Input("corr-vars", "value"),
)
def update_heatmap(cols):
    cols = cols or NUMERIC_COLS
    corr = df[cols].corr()
    fig = px.imshow(corr, text_auto=".2f", aspect="auto", color_continuous_scale="RdBu_r",
                     zmin=-1, zmax=1, labels=dict(color="Correlation"))
    fig.update_xaxes(tickvals=list(range(len(cols))), ticktext=[pretty(c) for c in cols])
    fig.update_yaxes(tickvals=list(range(len(cols))), ticktext=[pretty(c) for c in cols])
    fig.update_layout(height=550, margin=dict(t=30))

    if "quality" in cols and len(cols) > 1:
        qcorr = corr["quality"].drop("quality").sort_values()
        top_pos = qcorr.idxmax()
        top_neg = qcorr.idxmin()
        insight = (
            f"Of the selected variables, {pretty(top_pos)} has the strongest positive "
            f"relationship with quality (r = {qcorr[top_pos]:.2f}), while {pretty(top_neg)} "
            f"has the strongest negative one (r = {qcorr[top_neg]:.2f})."
        )
    else:
        insight = "Include quality in the variable list to see which factors relate to it most."
    return fig, insight


@callback(
    Output("corr-scatter-matrix", "figure"),
    Input("corr-scatter-vars", "value"),
)
def update_scatter_matrix(cols):
    cols = cols or ["alcohol", "quality"]
    fig = px.scatter_matrix(df, dimensions=cols, color="color", opacity=0.3,
                             color_discrete_map=COLOR_MAP,
                             labels={c: pretty(c) for c in cols})
    fig.update_layout(height=650, margin=dict(t=30))
    fig.update_traces(diagonal_visible=False)
    return fig
