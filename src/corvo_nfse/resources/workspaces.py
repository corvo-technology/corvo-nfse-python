"""Workspaces that use your plan — create, list, iterate, get, update, usage.

These routes are about the plan of the key, so they never send ``Corvo-Workspace`` (the API answers
400 to it), whatever the client's ``workspace_id``. They need a ``full_access`` key.
"""

from __future__ import annotations

from typing import Any, AsyncIterator, Dict, Optional

from ..error import Result
from ..transport import Transport, seg
from ..types.workspace import (
    Workspace,
    WorkspaceCreateParams,
    WorkspaceUpdateParams,
    WorkspaceUsageReport,
)


class Workspaces:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def create(
        self, params: WorkspaceCreateParams, *, idempotency_key: Optional[str] = None
    ) -> Result[Workspace]:
        """Create a workspace that uses your plan. It answers the workspace, never an API key.

        Needs an active paid plan, with a test key too (``ERROR_WORKSPACE_PLAN_REQUIRED``). The
        same ``externalId`` or ``idempotency_key`` again answers the workspace already created.
        """
        return await self._t.request(
            "POST", "/workspaces", json=params, idempotency_key=idempotency_key
        )

    async def list(
        self,
        *,
        external_id: Optional[str] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        """One page of workspaces, newest first. The workspace of the plan itself is not listed."""
        return await self._t.list_page(
            "/workspaces", {"externalId": external_id, "limit": limit, "cursor": cursor}
        )

    def iterate(
        self,
        *,
        external_id: Optional[str] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
    ) -> AsyncIterator[Workspace]:
        """Yield every workspace across pages.

        Raises :class:`~corvo_nfse.CorvoApiError` on a page failure.
        """
        return self._t.iterate(
            "/workspaces", {"externalId": external_id, "limit": limit, "cursor": cursor}
        )

    async def get(self, workspace_id: str) -> Result[Workspace]:
        return await self._t.request("GET", f"/workspaces/{seg(workspace_id)}")

    async def update(self, workspace_id: str, params: WorkspaceUpdateParams) -> Result[Workspace]:
        """Change the name, ``externalId`` or monthly limit.

        A key left out of ``params`` is unchanged; ``{"monthlyLimit": None}`` removes the limit.
        """
        return await self._t.request("PATCH", f"/workspaces/{seg(workspace_id)}", json=params)

    async def usage(self) -> Result[WorkspaceUsageReport]:
        """Notes used in the billing period: the totals of the plan and one row per workspace."""
        return await self._t.request("GET", "/workspaces/usage")
