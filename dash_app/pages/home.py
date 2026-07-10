import dash
from dash import html, dcc, callback, Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go

from data_loader import load_wine_data, COLOR_MAP, QUALITY_ORDER

dash.register_page(__name__, path="/", name="Executive Summary")

df = load_wine_data()

n_total = len(df)
n_red = (df.color == "red").sum()
n_white = (df.color == "white").sum()
avg_quality = df["quality"].mean()
avg_alcohol = df["alcohol"].mean()


def kpi_card(value, label):
    return dbc.Col(html.Div([html.Div(value, className="kpi-value"),
                              html.Div(label, className="kpi-label")], className="kpi-card"), md=3)


layout = html.Div([
    html.H2("Executive Summary", className="page-title"),
    html.P(
        "A unified view of VineVista's combined red and white wine catalogue, "
        "built from the company's lab measurement records after cleaning and "
        "de-duplication.",
        className="page-subtitle",
    ),

    dbc.Row([
        kpi_card(f"{n_total:,}", "Total Wines Analysed"),
        kpi_card(f"{n_red:,} / {n_white:,}", "Red / White Wines"),
        kpi_card(f"{avg_quality:.2f}", "Average Quality Score"),
        kpi_card(f"{avg_alcohol:.1f}%", "Average Alcohol"),
    ], className="mb-4 g-3"),

    dbc.Row([
        dbc.Col(html.Div([
            html.H5("Catalogue Composition"),
            dcc.Graph(id="home-composition"),
        ], className="chart-card"), md=6),
        dbc.Col(html.Div([
            html.H5("Quality Score Distribution"),
            dcc.Graph(id="home-quality-dist"),
        ], className="chart-card"), md=6),
    ]),

    dbc.Row([
        dbc.Col(html.Div([
            html.H5("Average Quality by Wine Type"),
            dcc.Graph(id="home-avg-quality"),
        ], className="chart-card"), md=12),
    ]),

    html.Div([
        html.H5("Headline Takeaway"),
        html.P(
            "The catalogue is dominated by white wine (roughly three-quarters of "
            "all bottles) and quality scores cluster tightly around the 5-6 range "
            "for both wine types. White wines edge out red on average quality, but "
            "the gap is small relative to the spread within each group - color "
            "alone doesn't explain quality. See the Quality Analysis and "
            "Correlation pages for the variables that actually move the needle."
        ),
    ], className="insight-box"),
])


@callback(Output("home-composition", "figure"), Input("home-composition", "id"))
def composition_chart(_):
    counts = df["color"].value_counts()
    fig = go.Figure(go.Pie(labels=counts.index, values=counts.values, hole=0.45,
                            marker_colors=[COLOR_MAP[c] for c in counts.index]))
    fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=340)
    return fig


@callback(Output("home-quality-dist", "figure"), Input("home-quality-dist", "id"))
def quality_dist_chart(_):
    fig = px.histogram(df, x="quality", color="color", barmode="overlay", nbins=7,
                        color_discrete_map=COLOR_MAP,
                        labels={"quality": "Quality Score", "color": "Wine Type"})
    fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=340, bargap=0.1)
    return fig


@callback(Output("home-avg-quality", "figure"), Input("home-avg-quality", "id"))
def avg_quality_chart(_):
    grp = df.groupby("color", as_index=False)["quality"].mean()
    fig = px.bar(grp, x="color", y="quality", color="color", text_auto=".2f",
                 color_discrete_map=COLOR_MAP,
                 labels={"quality": "Average Quality", "color": "Wine Type"})
    fig.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=320, showlegend=False)
    return fig
