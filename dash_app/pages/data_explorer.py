import dash
from dash import html, dcc, dash_table, callback, Input, Output
import dash_bootstrap_components as dbc

from data_loader import load_wine_data, NUMERIC_COLS, pretty

dash.register_page(__name__, path="/data", name="Data Explorer")

df = load_wine_data()
display_cols = ["color", "quality", "quality_label"] + [c for c in NUMERIC_COLS if c != "quality"]

layout = html.Div([
    html.H2("Data Explorer", className="page-title"),
    html.P("Search, sort and filter the full cleaned dataset directly.", className="page-subtitle"),

    html.Div([
        dbc.Row([
            dbc.Col([
                html.Label("Wine Type"),
                dcc.Dropdown(id="table-color", options=[
                    {"label": "All", "value": "all"},
                    {"label": "Red", "value": "red"},
                    {"label": "White", "value": "white"},
                ], value="all", clearable=False),
            ], md=4),
            dbc.Col([
                html.Label("Quality Range"),
                dcc.RangeSlider(id="table-quality-range", min=3, max=9, step=1, value=[3, 9],
                                 marks={i: str(i) for i in range(3, 10)}),
            ], md=8),
        ]),
    ], className="control-panel"),

    html.Div(id="table-row-count", className="mb-2 text-muted"),

    dash_table.DataTable(
        id="wine-table",
        columns=[{"name": pretty(c) if c not in ("color", "quality_label") else c.replace("_", " ").title(),
                   "id": c} for c in display_cols],
        data=df[display_cols].round(3).to_dict("records"),
        page_size=15,
        sort_action="native",
        filter_action="native",
        style_table={"overflowX": "auto"},
        style_cell={"padding": "8px", "fontFamily": "Segoe UI, Arial", "fontSize": "13px"},
        style_header={"backgroundColor": "#7B2D3E", "color": "white", "fontWeight": "bold"},
        style_data_conditional=[
            {"if": {"filter_query": "{color} = red"}, "backgroundColor": "#FBEEEF"},
            {"if": {"filter_query": "{color} = white"}, "backgroundColor": "#FCFAEF"},
        ],
    ),
])


@callback(
    Output("wine-table", "data"),
    Output("table-row-count", "children"),
    Input("table-color", "value"),
    Input("table-quality-range", "value"),
)
def filter_table(color, qrange):
    dff = df[(df["quality"] >= qrange[0]) & (df["quality"] <= qrange[1])]
    if color != "all":
        dff = dff[dff["color"] == color]
    return dff[display_cols].round(3).to_dict("records"), f"Showing {len(dff):,} of {len(df):,} wines"
