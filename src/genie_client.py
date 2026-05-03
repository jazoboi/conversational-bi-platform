"""
Databricks Genie Space API client.

Handles authentication, query submission, and result polling
against the Genie conversational analytics endpoint.
"""
from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Any

import httpx
import pandas as pd

logger = logging.getLogger(__name__)


@dataclass
class GenieResponse:
    """Structured response from a Genie query."""
    query_id: str
    sql: str
    columns: list[str]
    data: pd.DataFrame
    description: str
    status: str


class GenieClient:
    """Client for the Databricks Genie Space REST API.

    Provides methods to submit natural language queries to a Genie Space,
    poll for completion, and return structured DataFrames.

    Parameters
    ----------
    host : str
        Databricks workspace URL (e.g., https://adb-xxx.azuredatabricks.net).
    token : str
        Personal access token or service principal token.
    space_id : str
        Genie Space identifier.
    """

    BASE_PATH = "/api/2.0/genie/spaces"

    def __init__(self, host: str, token: str, space_id: str) -> None:
        self.host = host.rstrip("/")
        self.space_id = space_id
        self._client = httpx.Client(
            base_url=self.host,
            headers={"Authorization": f"Bearer {token}"},
            timeout=60.0,
        )

    # ── Public API ───────────────────────────────────────────

    def ask(self, question: str, *, timeout: int = 120) -> GenieResponse:
        """Submit a natural language question and wait for a response.

        Parameters
        ----------
        question : str
            Plain-English analytics question.
        timeout : int
            Maximum seconds to wait for Genie to respond.

        Returns
        -------
        GenieResponse
            Parsed result including generated SQL and DataFrame.
        """
        conversation = self._start_conversation(question)
        conversation_id = conversation["conversation_id"]
        message_id = conversation["message_id"]

        result = self._poll_until_complete(
            conversation_id, message_id, timeout=timeout
        )

        return self._parse_response(result)

    def list_spaces(self) -> list[dict[str, Any]]:
        """List all accessible Genie Spaces in the workspace."""
        response = self._client.get(self.BASE_PATH)
        response.raise_for_status()
        return response.json().get("spaces", [])

    # ── Private helpers ──────────────────────────────────────

    def _start_conversation(self, question: str) -> dict:
        """Create a new conversation with an initial question."""
        url = f"{self.BASE_PATH}/{self.space_id}/conversations"
        payload = {"content": question}
        resp = self._client.post(url, json=payload)
        resp.raise_for_status()
        return resp.json()

    def _poll_until_complete(
        self, conversation_id: str, message_id: str, *, timeout: int
    ) -> dict:
        """Poll the message endpoint until the query completes."""
        url = (
            f"{self.BASE_PATH}/{self.space_id}"
            f"/conversations/{conversation_id}"
            f"/messages/{message_id}"
        )
        deadline = time.monotonic() + timeout

        while time.monotonic() < deadline:
            resp = self._client.get(url)
            resp.raise_for_status()
            data = resp.json()

            status = data.get("status", "")
            if status in ("COMPLETED", "FAILED"):
                return data

            logger.debug("Polling Genie (status=%s)...", status)
            time.sleep(2)

        raise TimeoutError(f"Genie query did not complete within {timeout}s")

    def _parse_response(self, raw: dict) -> GenieResponse:
        """Convert raw API JSON into a GenieResponse."""
        attachments = raw.get("attachments", [{}])
        query_info = attachments[0].get("query", {})

        columns = [c["name"] for c in query_info.get("columns", [])]
        rows = query_info.get("data", [])
        df = pd.DataFrame(rows, columns=columns) if rows else pd.DataFrame()

        return GenieResponse(
            query_id=query_info.get("query_id", ""),
            sql=query_info.get("sql", ""),
            columns=columns,
            data=df,
            description=raw.get("content", ""),
            status=raw.get("status", "UNKNOWN"),
        )
