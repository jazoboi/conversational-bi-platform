"""
Dash application entry point.

Combines the NL query engine, Genie client, and chart recommender
into an interactive web application.
"""
import logging

import dash
from dash import dcc, html, Input, Output, State
import plotly.express as px

from config.settings import AppConfig
from src.genie_client import GenieClient
from src.nl_query_engine import NLQueryEngine, SchemaContext
from src.chart_recommender import ChartRecommender, ChartType

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ── Initialize services ──────────────────────────────────────

config = AppConfig()
genie = GenieClient(
    host=config.databricks.host,
    token=config.databricks.token,
    space_id=config.databricks.genie_space_id,
)
recommender = ChartRecommender()

# ── Dash layout ──────────────────────────────────────────────

app = dash.Dash(__name__, title="Conversational BI")

app.layout = html.Div([
    html.H1("Conversational BI Platform", className="header"),
    html.Div([
        dcc.Input(
            id="query-input",
            type="text",
            placeholder="Ask a question about your data...",
            className="query-input",
        ),
        html.Button("Ask", id="submit-btn", n_clicks=0),
    ], className="query-bar"),
    html.Div(id="sql-display", className="sql-block"),
    dcc.Loading(dcc.Graph(id="result-chart")),
    html.Div(id="result-table"),
], className="app-container")


# ── Callbacks ────────────────────────────────────────────────

@app.callback(
    [Output("result-chart", "figure"), Output("sql-display", "children")],
    Input("submit-btn", "n_clicks"),
    State("query-input", "value"),
    prevent_initial_call=True,
)
def handle_query(n_clicks: int, question: str):
    """Process a natural language query and render the result."""
    if not question:
        return dash.no_update, ""

    result = genie.ask(question)
    chart_type = recommender.recommend(result.data)
    fig = _render_chart(result.data, chart_type)

    return fig, f"Generated SQL: {result.sql}"


def _render_chart(df, chart_type: ChartType):
    """Create a Plotly figure from DataFrame + chart type."""
    chart_map = {
        ChartType.BAR: px.bar,
        ChartType.LINE: px.line,
        ChartType.PIE: px.pie,
        ChartType.SCATTER: px.scatter,
        ChartType.HISTOGRAM: px.histogram,
    }

    plot_fn = chart_map.get(chart_type, px.bar)
    cols = df.columns.tolist()

    if chart_type == ChartType.PIE:
        return plot_fn(df, names=cols[0], values=cols[1])
    return plot_fn(df, x=cols[0], y=cols[1] if len(cols) > 1 else cols[0])


if __name__ == "__main__":
    app.run(debug=config.debug, port=config.port)
