"""
Natural Language → SQL translation engine.

Uses GPT-4o to parse user intent, map to available tables/columns,
and generate optimized Spark SQL.
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field

from openai import AzureOpenAI

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a SQL generation assistant for Databricks.
Given a natural language question and a schema context, generate a single
Spark SQL query. Follow these rules:
1. Use only tables and columns from the provided schema.
2. Always qualify column names with table aliases.
3. Apply sensible defaults (e.g., last 30 days) when time range is ambiguous.
4. Return ONLY the SQL — no explanation, no markdown fences.
"""


@dataclass
class SchemaContext:
    """Metadata about available tables and columns."""
    tables: dict[str, list[str]] = field(default_factory=dict)

    def to_prompt(self) -> str:
        lines = []
        for table, cols in self.tables.items():
            lines.append(f"  {table}: {', '.join(cols)}")
        return "Available tables:\n" + "\n".join(lines)


class NLQueryEngine:
    """Translates natural language questions into Spark SQL.

    Parameters
    ----------
    client : AzureOpenAI
        Configured Azure OpenAI client instance.
    schema : SchemaContext
        Available tables and columns for query generation.
    model : str
        Deployment name (default: gpt-4o).
    """

    def __init__(
        self,
        client: AzureOpenAI,
        schema: SchemaContext,
        model: str = "gpt-4o",
    ) -> None:
        self._client = client
        self._schema = schema
        self._model = model
        self._history: list[dict] = []

    def generate_sql(self, question: str) -> str:
        """Generate SQL from a natural language question.

        Maintains conversation history for follow-up context.
        """
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "system", "content": self._schema.to_prompt()},
            *self._history,
            {"role": "user", "content": question},
        ]

        response = self._client.chat.completions.create(
            model=self._model,
            messages=messages,
            temperature=0.1,
            max_tokens=1024,
        )

        sql = response.choices[0].message.content.strip()
        sql = sql.removeprefix("```sql").removesuffix("```").strip()

        # Update history for follow-ups
        self._history.append({"role": "user", "content": question})
        self._history.append({"role": "assistant", "content": sql})

        logger.info("Generated SQL for: %s", question[:80])
        return sql

    def reset_context(self) -> None:
        """Clear conversation history."""
        self._history.clear()
