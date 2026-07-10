import dash
from dash import Dash, html, dcc
import dash_bootstrap_components as dbc

app = Dash(
    __name__,
    use_pages=True,
    external_stylesheets=[dbc.themes.FLATLY],
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}],
    title="VineVista Wine Analytics",
)
server = app.server

navbar = dbc.Navbar(
    dbc.Container(
        [
            dbc.NavbarBrand("🍷 VineVista Wine Analytics", href="/"),
            dbc.Nav(
                [
                    dbc.NavLink(page["name"], href=page["path"], active="exact")
                    for page in dash.page_registry.values()
                ],
                pills=True,
            ),
        ],
        fluid=True,
    ),
    color="dark",
    dark=True,
    className="mb-3",
)

app.layout = html.Div(
    [
        navbar,
        dbc.Container(dash.page_container, fluid=True, style={"paddingBottom": "40px"}),
    ]
)

if __name__ == "__main__":
    app.run(debug=True)
