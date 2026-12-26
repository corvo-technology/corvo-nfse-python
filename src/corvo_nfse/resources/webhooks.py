"""Webhooks resource — list, create, remove, test + nested deliveries."""

from __future__ import annotations

from typing import Any, AsyncIterator, Dict, Literal, Optional

from ..error import Result
from ..transport import Transport
from ..types.webhook import (
    Webhook,
    WebhookCreateParams,
    WebhookDelivery,
    WebhookDeliveryStats,
    WebhookRetried,
    WebhookTestResult,
    WebhookWithSecret,
)

DeliveryStatus = Literal["pending", "sent", "delayed", "failed", "manual_retry"]


class Deliveries:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def list(
        self,
        *,
        hours: Optional[float] = None,
        environment: Optional[Literal["test", "live"]] = None,
        invoice_id: Optional[str] = None,
        document_id: Optional[str] = None,
        event_type: Optional[str] = None,
        status: Optional[DeliveryStatus] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        return await self._t.list_page(
            "/webhooks/deliveries",
            self._query(
                hours=hours,
                environment=environment,
                invoice_id=invoice_id,
                document_id=document_id,
                event_type=event_type,
                status=status,
                limit=limit,
                cursor=cursor,
            ),
            workspace_id=workspace_id,
        )

    def iterate(
        self,
        *,
        hours: Optional[float] = None,
        environment: Optional[Literal["test", "live"]] = None,
        invoice_id: Optional[str] = None,
        document_id: Optional[str] = None,
        event_type: Optional[str] = None,
        status: Optional[DeliveryStatus] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> AsyncIterator[WebhookDelivery]:
        """Yield every delivery across pages.

        Raises :class:`~corvo_nfse.CorvoApiError` on a page failure.
        """
        return self._t.iterate(
            "/webhooks/deliveries",
            self._query(
                hours=hours,
                environment=environment,
                invoice_id=invoice_id,
                document_id=document_id,
                event_type=event_type,
                status=status,
                limit=limit,
                cursor=cursor,
            ),
            workspace_id=workspace_id,
        )

    async def stats(
        self,
        *,
        hours: Optional[float] = None,
        environment: Optional[Literal["test", "live"]] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[WebhookDeliveryStats]:
        query: Dict[str, Any] = {"hours": hours, "environment": environment}
        return await self._t.request(
            "GET", "/webhooks/deliveries/stats", query=query, workspace_id=workspace_id
        )

    async def retry(
        self, delivery_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[WebhookRetried]:
        return await self._t.request(
            "POST", f"/webhooks/deliveries/{delivery_id}/retry", workspace_id=workspace_id
        )

    @staticmethod
    def _query(
        *,
        hours: Optional[float] = None,
        environment: Optional[Literal["test", "live"]] = None,
        invoice_id: Optional[str] = None,
        document_id: Optional[str] = None,
        event_type: Optional[str] = None,
        status: Optional[DeliveryStatus] = None,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
    ) -> Dict[str, Any]:
        return {
            "hours": hours,
            "environment": environment,
            "invoice_id": invoice_id,
            "document_id": document_id,
            "event_type": event_type,
            "status": status,
            "limit": limit,
            "cursor": cursor,
        }


class Webhooks:
    def __init__(self, transport: Transport) -> None:
        self._t = transport
        self.deliveries = Deliveries(transport)

    async def list(
        self,
        *,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[Dict[str, Any]]:
        return await self._t.list_page(
            "/webhooks", {"limit": limit, "cursor": cursor}, workspace_id=workspace_id
        )

    def iterate(
        self,
        *,
        limit: Optional[int] = None,
        cursor: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> AsyncIterator[Webhook]:
        """Yield every webhook config across pages.

        Raises :class:`~corvo_nfse.CorvoApiError` on a page failure.
        """
        return self._t.iterate(
            "/webhooks", {"limit": limit, "cursor": cursor}, workspace_id=workspace_id
        )

    async def create(
        self, params: WebhookCreateParams, *, workspace_id: Optional[str] = None
    ) -> Result[WebhookWithSecret]:
        """Create a webhook. The ``secret`` is returned once, at creation."""
        return await self._t.request("POST", "/webhooks", json=params, workspace_id=workspace_id)

    async def remove(
        self, webhook_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[Dict[str, bool]]:
        """Delete a webhook. Webhooks created with a key belong to that key's environment."""
        return await self._t.request("DELETE", f"/webhooks/{webhook_id}", workspace_id=workspace_id)

    async def test(
        self, webhook_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[WebhookTestResult]:
        """Send a ``webhook.test`` event. ``sent`` is ``False`` (with ``error``) when the destination failed."""
        return await self._t.request(
            "POST", f"/webhooks/{webhook_id}/test", workspace_id=workspace_id
        )
