import dash
from dash import html, dcc, callback, Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px

from data_loader import load_wine_data, COLOR_MAP, NUMERIC_COLS, pretty

dash.register_page(__name__, path="/relationships", name="Feature Relationships")

df = load_wine_data()
var_options = [{"label": pretty(c), "value": c} for c in NUMERIC_COLS]

layout = html.Div([
    html.H2("Feature Relationship Analysis", className="page-title"),
    html.P("Pick any two variables to see how they relate, and compare across the full chemistry profile.",
           className="page-subtitle"),

    html.Div([
        dbc.Row([
            dbc.Col([html.Label("X Axis"),
                      dcc.Dropdown(id="rel-x", options=var_options, value="alcohol", clearable=False)], md=3),
            dbc.Col([html.Label("Y Axis"),
                      dcc.Dropdown(id="rel-y", options=var_options, value="density", clearable=False)], md=3),
            dbc.Col([html.Label("Colour By"),
                      dcc.RadioItems(id="rel-colorby",
                                     options=[{"label": " Wine Type", "value": "color"},
                                              {"label": " Quality Tier", "value": "quality_label"}],
                                     value="color", inline=True, className="mt-2")], md=3),
            dbc.Col([html.Label("Min Alcohol %"),
                      dcc.Slider(id="rel-alcohol-min", min=8, max=14, step=0.5, value=8,
                                 marks={8: "8", 11: "11", 14: "14"})], md=3),
        ]),
    ], className="control-panel"),

    html.Div(html.Div(dcc.Graph(id="rel-scatter"), className="chart-card")),

    html.Div([
        html.H5("Parallel Coordinates - Full Chemistry Profile"),
        html.P("Each line is one wine. Drag along any axis to filter, and compare high vs low quality patterns.",
               className="text-muted"),
        dcc.Graph(id="rel-parallel"),
    ], className="chart-card"),

    html.Div(id="rel-insight", className="insight-box"),
])


@callback(
    Output("rel-scatter", "figure"),
    Output("rel-insight", "children"),
    Input("rel-x", "value"),
    Input("rel-y", "value"),
    Input("rel-colorby", "value"),
    Input("rel-alcohol-min", "value"),
)
def update_scatter(x, y, colorby, alcohol_min):
    dff = df[df["alcohol"] >= alcohol_min]
    color_map = COLOR_MAP if colorby == "color" else None
    fig = px.scatter(dff, x=x, y=y, color=colorby, trendline="ols", opacity=0.4,
                      color_discrete_map=color_map,
                      labels={x: pretty(x), y: pretty(y)},
                      title=f"{pretty(x)} vs {pretty(y)}")
    fig.update_layout(height=480)

    corr = dff[[x, y]].corr().iloc[0, 1]
    strength = "strong" if abs(corr) > 0.6 else "moderate" if abs(corr) > 0.3 else "weak"
    insight = f"{pretty(x)} and {pretty(y)} show a {strength} relationship (r = {corr:.2f}) for wines with at least {alcohol_min}% alcohol."
    return fig, insight


@callback(Output("rel-parallel", "figure"), Input("rel-alcohol-min", "value"))
def update_parallel(alcohol_min):
    dff = df[df["alcohol"] >= alcohol_min]
    dims = ["alcohol", "volatile_acidity", "sulphates", "chlorides", "residual_sugar", "quality"]
    fig = px.parallel_coordinates(dff, dimensions=dims, color="quality",
                                   color_continuous_scale="RdYlGn",
                                   labels={d: pretty(d) for d in dims})
    fig.update_layout(height=450, margin=dict(t=30))
    return fig
