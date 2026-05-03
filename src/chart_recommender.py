"""
Intelligent chart type recommender.

Analyzes DataFrame shape, column types, and cardinality to select
the most appropriate Plotly visualization.
"""
from __future__ import annotations

import logging
from enum import Enum

import pandas as pd

logger = logging.getLogger(__name__)


class ChartType(str, Enum):
    BAR = "bar"
    LINE = "line"
    PIE = "pie"
    SCATTER = "scatter"
    HEATMAP = "heatmap"
    TABLE = "table"
    AREA = "area"
    HISTOGRAM = "histogram"


class ChartRecommender:
    """Recommends the best chart type for a given DataFrame.

    Uses heuristics based on column count, data types, cardinality,
    and row count to determine the optimal visualization.
    """

    # Cardinality thresholds
    LOW_CARDINALITY = 8
    MEDIUM_CARDINALITY = 25

    def recommend(self, df: pd.DataFrame) -> ChartType:
        """Analyze a DataFrame and return the best chart type.

        Parameters
        ----------
        df : pd.DataFrame
            Query result data.

        Returns
        -------
        ChartType
            Recommended visualization type.
        """
        if df.empty or len(df.columns) < 2:
            return ChartType.TABLE

        numeric_cols = df.select_dtypes(include="number").columns.tolist()
        categorical_cols = df.select_dtypes(include="object").columns.tolist()
        datetime_cols = df.select_dtypes(include="datetime").columns.tolist()

        # Time series → line chart
        if datetime_cols and numeric_cols:
            return ChartType.LINE

        # Two numeric columns → scatter
        if len(numeric_cols) >= 2 and not categorical_cols:
            return ChartType.SCATTER

        # Low-cardinality categorical + numeric → bar or pie
        if categorical_cols and numeric_cols:
            cardinality = df[categorical_cols[0]].nunique()
            if cardinality <= self.LOW_CARDINALITY and len(numeric_cols) == 1:
                return ChartType.PIE
            if cardinality <= self.MEDIUM_CARDINALITY:
                return ChartType.BAR

        # Two categorical dimensions + numeric → heatmap
        if len(categorical_cols) >= 2 and numeric_cols:
            return ChartType.HEATMAP

        # Single numeric → histogram
        if len(numeric_cols) == 1 and not categorical_cols:
            return ChartType.HISTOGRAM

        return ChartType.BAR

    def build_chart_config(
        self, df: pd.DataFrame, chart_type: ChartType
    ) -> dict:
        """Generate Plotly figure configuration for the recommended chart.

        Returns a dict compatible with plotly.graph_objects or plotly.express.
        """
        numeric_cols = df.select_dtypes(include="number").columns.tolist()
        categorical_cols = df.select_dtypes(include="object").columns.tolist()
        datetime_cols = df.select_dtypes(include="datetime").columns.tolist()

        config = {"type": chart_type.value, "data": {}}

        if chart_type == ChartType.LINE:
            config["data"]["x"] = datetime_cols[0] if datetime_cols else categorical_cols[0]
            config["data"]["y"] = numeric_cols[0]
        elif chart_type in (ChartType.BAR, ChartType.PIE):
            config["data"]["x"] = categorical_cols[0] if categorical_cols else numeric_cols[0]
            config["data"]["y"] = numeric_cols[0] if numeric_cols else None
        elif chart_type == ChartType.SCATTER:
            config["data"]["x"] = numeric_cols[0]
            config["data"]["y"] = numeric_cols[1]

        return config
