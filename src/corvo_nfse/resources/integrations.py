"""Payment-platform integrations: providers, connections and their operations.

A connection and its operations belong to the key's environment (``test`` or ``live``).
"""

from __future__ import annotations

from typing import List, Literal, Optional

from ..error import Result
from ..transport import Transport, seg
from ..types.customer import (
    IntegrationCompleteCustomerParams,
    IntegrationConnection,
    IntegrationConnectionCreated,
    IntegrationConnectionCreateParams,
    IntegrationCredentialsUpdateParams,
    IntegrationEvent,
    IntegrationOperation,
    IntegrationOperationDetail,
    IntegrationOperationIgnoreParams,
    IntegrationOperationResolved,
    IntegrationOperationResolveParams,
    IntegrationOperationRetry,
    IntegrationProvider,
    IntegrationRule,
    IntegrationRulesParams,
)


class Integrations:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def list_providers(
        self, *, workspace_id: Optional[str] = None
    ) -> Result[List[IntegrationProvider]]:
        """The payment platforms Corvo can connect to."""
        return await self._t.request("GET", "/integrations/providers", workspace_id=workspace_id)


class IntegrationConnections:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def create(
        self, params: IntegrationConnectionCreateParams, *, workspace_id: Optional[str] = None
    ) -> Result[IntegrationConnectionCreated]:
        """Create a connection. ``secrets`` is shown only in this response."""
        return await self._t.request(
            "POST", "/integrations/connections", json=params, workspace_id=workspace_id
        )

    async def list(
        self, *, workspace_id: Optional[str] = None
    ) -> Result[List[IntegrationConnection]]:
        return await self._t.request("GET", "/integrations/connections", workspace_id=workspace_id)

    async def get(
        self, connection_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[IntegrationConnection]:
        return await self._t.request(
            "GET", f"/integrations/connections/{seg(connection_id)}", workspace_id=workspace_id
        )

    async def validate(
        self, connection_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[IntegrationConnection]:
        """Check the credentials and identify the external account."""
        return await self._t.request(
            "POST",
            f"/integrations/connections/{seg(connection_id)}/validate",
            workspace_id=workspace_id,
        )

    async def update_credentials(
        self,
        connection_id: str,
        params: IntegrationCredentialsUpdateParams,
        *,
        workspace_id: Optional[str] = None,
    ) -> Result[IntegrationConnection]:
        """Replace credentials (for example a rotated API key)."""
        return await self._t.request(
            "PUT",
            f"/integrations/connections/{seg(connection_id)}/credentials",
            json=params,
            workspace_id=workspace_id,
        )

    async def activate(
        self, connection_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[IntegrationConnection]:
        """Start issuing invoices automatically."""
        return await self._t.request(
            "POST",
            f"/integrations/connections/{seg(connection_id)}/activate",
            workspace_id=workspace_id,
        )

    async def pause(
        self, connection_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[IntegrationConnection]:
        """Stop issuing; events are still recorded."""
        return await self._t.request(
            "POST",
            f"/integrations/connections/{seg(connection_id)}/pause",
            workspace_id=workspace_id,
        )

    async def disconnect(
        self, connection_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[IntegrationConnection]:
        """Disconnect for good."""
        return await self._t.request(
            "POST",
            f"/integrations/connections/{seg(connection_id)}/disconnect",
            workspace_id=workspace_id,
        )

    async def list_rules(
        self, connection_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[List[IntegrationRule]]:
        return await self._t.request(
            "GET",
            f"/integrations/connections/{seg(connection_id)}/rules",
            workspace_id=workspace_id,
        )

    async def replace_rules(
        self,
        connection_id: str,
        params: IntegrationRulesParams,
        *,
        workspace_id: Optional[str] = None,
    ) -> Result[List[IntegrationRule]]:
        return await self._t.request(
            "PUT",
            f"/integrations/connections/{seg(connection_id)}/rules",
            json=params,
            workspace_id=workspace_id,
        )

    async def list_events(
        self, connection_id: str, *, limit: Optional[int] = None, workspace_id: Optional[str] = None
    ) -> Result[List[IntegrationEvent]]:
        """Recent events received for a connection."""
        return await self._t.request(
            "GET",
            f"/integrations/connections/{seg(connection_id)}/events",
            query={"limit": limit},
            workspace_id=workspace_id,
        )

    async def list_operations(
        self, connection_id: str, *, limit: Optional[int] = None, workspace_id: Optional[str] = None
    ) -> Result[List[IntegrationOperation]]:
        """Recent operations (sales) and their invoice status."""
        return await self._t.request(
            "GET",
            f"/integrations/connections/{seg(connection_id)}/operations",
            query={"limit": limit},
            workspace_id=workspace_id,
        )


class IntegrationOperations:
    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def list_pending(
        self,
        *,
        environment: Optional[Literal["test", "live"]] = None,
        limit: Optional[int] = None,
        workspace_id: Optional[str] = None,
    ) -> Result[List[IntegrationOperation]]:
        """Sales of every connection that wait for you (no invoice yet), newest first."""
        return await self._t.request(
            "GET",
            "/integrations/operations",
            query={"environment": environment, "limit": limit},
            workspace_id=workspace_id,
        )

    async def get(
        self, operation_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[IntegrationOperationDetail]:
        """One sale with what is needed to complete it."""
        return await self._t.request(
            "GET", f"/integrations/operations/{seg(operation_id)}", workspace_id=workspace_id
        )

    async def resolve(
        self,
        operation_id: str,
        params: IntegrationOperationResolveParams,
        *,
        workspace_id: Optional[str] = None,
    ) -> Result[IntegrationOperationResolved]:
        """Complete the data of a sale that waits for you and issue its invoice. Safe to repeat."""
        return await self._t.request(
            "POST",
            f"/integrations/operations/{seg(operation_id)}/resolve",
            json=params,
            workspace_id=workspace_id,
        )

    async def ignore(
        self,
        operation_id: str,
        params: IntegrationOperationIgnoreParams,
        *,
        workspace_id: Optional[str] = None,
    ) -> Result[IntegrationOperation]:
        """Mark a sale as one that needs no invoice; ``reason`` is kept in the audit trail."""
        return await self._t.request(
            "POST",
            f"/integrations/operations/{seg(operation_id)}/ignore",
            json=params,
            workspace_id=workspace_id,
        )

    async def complete_customer(
        self,
        operation_id: str,
        params: IntegrationCompleteCustomerParams,
        *,
        workspace_id: Optional[str] = None,
    ) -> Result[IntegrationOperation]:
        """Fill in the customer of an operation that was waiting for it."""
        return await self._t.request(
            "PATCH",
            f"/integrations/operations/{seg(operation_id)}/customer",
            json=params,
            workspace_id=workspace_id,
        )

    async def retry(
        self, operation_id: str, *, workspace_id: Optional[str] = None
    ) -> Result[IntegrationOperationRetry]:
        """Try to issue the invoice of an operation again."""
        return await self._t.request(
            "POST", f"/integrations/operations/{seg(operation_id)}/retry", workspace_id=workspace_id
        )
