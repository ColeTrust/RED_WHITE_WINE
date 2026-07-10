import dash
from dash import html, dcc, callback, Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px

from data_loader import load_wine_data, COLOR_MAP, NUMERIC_COLS, pretty

dash.register_page(__name__, path="/distributions", name="Distribution Analysis")

df = load_wine_data()
var_options = [{"label": pretty(c), "value": c} for c in NUMERIC_COLS if c != "quality"]

layout = html.Div([
    html.H2("Distribution Analysis", className="page-title"),
    html.P("Explore how individual chemistry variables are spread across the catalogue.",
           className="page-subtitle"),

    html.Div([
        dbc.Row([
            dbc.Col([
                html.Label("Variable"),
                dcc.Dropdown(id="dist-variable", options=var_options, value="alcohol", clearable=False),
            ], md=4),
            dbc.Col([
                html.Label("Wine Type"),
                dcc.Checklist(
                    id="dist-colors",
                    options=[{"label": " Red", "value": "red"}, {"label": " White", "value": "white"}],
                    value=["red", "white"], inline=True, className="mt-2",
                ),
            ], md=4),
            dbc.Col([
                html.Label("Histogram Bins"),
                dcc.Slider(id="dist-bins", min=10, max=80, step=5, value=40,
                           marks={10: "10", 40: "40", 80: "80"}),
            ], md=4),
        ]),
    ], className="control-panel"),

    dcc.Tabs(id="dist-tabs", value="hist", children=[
        dcc.Tab(label="Histogram", value="hist"),
        dcc.Tab(label="Boxplot", value="box"),
        dcc.Tab(label="Violin", value="violin"),
        dcc.Tab(label="Density", value="density"),
    ]),
    html.Div(html.Div(dcc.Graph(id="dist-main-chart"), className="chart-card"), className="mt-3"),

    html.Div(id="dist-insight", className="insight-box"),
])


@callback(
    Output("dist-main-chart", "figure"),
    Output("dist-insight", "children"),
    Input("dist-variable", "value"),
    Input("dist-colors", "value"),
    Input("dist-bins", "value"),
    Input("dist-tabs", "value"),
)
def update_chart(variable, colors, bins, tab):
    colors = colors or ["red", "white"]
    dff = df[df["color"].isin(colors)]
    label = pretty(variable)

    if tab == "hist":
        fig = px.histogram(dff, x=variable, color="color", barmode="overlay", nbins=bins,
                            color_discrete_map=COLOR_MAP, opacity=0.7,
                            title=f"Distribution of {label}", labels={variable: label, "color": "Wine Type"})
        fig.update_layout(bargap=0.05)
    elif tab == "box":
        fig = px.box(dff, x="color", y=variable, color="color", color_discrete_map=COLOR_MAP,
                     title=f"{label} by Wine Type", labels={variable: label, "color": "Wine Type"})
    elif tab == "violin":
        fig = px.violin(dff, x="color", y=variable, color="color", box=True, points=False,
                         color_discrete_map=COLOR_MAP,
                         title=f"{label} Distribution Shape", labels={variable: label, "color": "Wine Type"})
    else:
        fig = px.histogram(dff, x=variable, color="color", histnorm="probability density",
                            barmode="overlay", opacity=0.55, color_discrete_map=COLOR_MAP,
                            title=f"{label} Density by Wine Type", labels={variable: label, "color": "Wine Type"})

    fig.update_layout(height=480, margin=dict(t=60))

    skew_note = dff[variable].skew()
    direction = "right (long tail of high values)" if skew_note > 0.5 else (
        "left (long tail of low values)" if skew_note < -0.5 else "fairly symmetric")
    insight = (
        f"{label} is {direction} for the selected wine type(s), with a mean of "
        f"{dff[variable].mean():.3f} and a standard deviation of {dff[variable].std():.3f}."
    )
    return fig, insight
