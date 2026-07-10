import dash
from dash import html, dcc, callback, Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px

from data_loader import load_wine_data, COLOR_MAP, QUALITY_ORDER, NUMERIC_COLS, pretty

dash.register_page(__name__, path="/quality", name="Quality Analysis")

df = load_wine_data()
driver_options = [{"label": pretty(c), "value": c} for c in NUMERIC_COLS
                   if c not in ("quality",)]

layout = html.Div([
    html.H2("Quality Analysis", className="page-title"),
    html.P("Drill into what separates high-quality wines from average ones.",
           className="page-subtitle"),

    html.Div([
        dbc.Row([
            dbc.Col([
                html.Label("Wine Type"),
                dcc.RadioItems(
                    id="qual-color",
                    options=[{"label": " All", "value": "all"}, {"label": " Red", "value": "red"},
                             {"label": " White", "value": "white"}],
                    value="all", inline=True, className="mt-2",
                ),
            ], md=4),
            dbc.Col([
                html.Label("Quality Score Range"),
                dcc.RangeSlider(id="qual-range", min=3, max=9, step=1, value=[3, 9],
                                 marks={i: str(i) for i in range(3, 10)}),
            ], md=4),
            dbc.Col([
                html.Label("Driver Variable"),
                dcc.Dropdown(id="qual-driver", options=driver_options, value="alcohol", clearable=False),
            ], md=4),
        ]),
    ], className="control-panel"),

    dbc.Row([
        dbc.Col(html.Div([
            html.H5("Alcohol vs Quality"),
            dcc.Graph(id="qual-scatter"),
        ], className="chart-card"), md=6),
        dbc.Col(html.Div([
            html.H5("Driver Variable Across Quality Tiers"),
            dcc.Graph(id="qual-driver-box"),
        ], className="chart-card"), md=6),
    ]),

    html.Div([
        html.H5("Average Quality by Wine Type and Tier"),
        dcc.Graph(id="qual-tier-bar"),
    ], className="chart-card"),

    html.Div(id="qual-insight", className="insight-box"),
])


@callback(
    Output("qual-scatter", "figure"),
    Output("qual-driver-box", "figure"),
    Output("qual-tier-bar", "figure"),
    Output("qual-insight", "children"),
    Input("qual-color", "value"),
    Input("qual-range", "value"),
    Input("qual-driver", "value"),
)
def update_quality_page(color, qrange, driver):
    dff = df[(df["quality"] >= qrange[0]) & (df["quality"] <= qrange[1])]
    if color != "all":
        dff = dff[dff["color"] == color]

    scatter = px.scatter(dff, x="alcohol", y="quality", color="color", trendline="ols",
                          opacity=0.4, color_discrete_map=COLOR_MAP,
                          labels={"alcohol": "Alcohol (%)", "quality": "Quality Score"},
                          title="Alcohol vs Quality")
    scatter.update_layout(height=420)

    driver_box = px.box(dff, x="quality_label", y=driver, color="color",
                         category_orders={"quality_label": QUALITY_ORDER},
                         color_discrete_map=COLOR_MAP,
                         labels={"quality_label": "Quality Tier", driver: pretty(driver)},
                         title=f"{pretty(driver)} by Quality Tier")
    driver_box.update_layout(height=420)

    tier = dff.groupby(["quality_label", "color"], as_index=False, observed=True)["quality"].mean()
    tier_bar = px.bar(tier, x="quality_label", y="quality", color="color", barmode="group",
                       category_orders={"quality_label": QUALITY_ORDER},
                       color_discrete_map=COLOR_MAP,
                       labels={"quality_label": "Quality Tier", "quality": "Average Quality"})
    tier_bar.update_layout(height=360)

    corr = dff[[driver, "quality"]].corr().iloc[0, 1]
    direction = "positively" if corr > 0 else "negatively"
    insight = (
        f"For the current filter, {pretty(driver)} correlates {direction} with quality "
        f"(r = {corr:.2f}). {len(dff):,} wines match the current selection."
    )
    return scatter, driver_box, tier_bar, insight
