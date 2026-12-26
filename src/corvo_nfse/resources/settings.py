"""Workspace settings of the office mode."""

from __future__ import annotations

from typing import Optional

from ..error import Result
from ..transport import Transport
from ..types.company import Settings as WorkspaceSettings
from ..types.company import SettingsUpdateParams


class Settings:
    """``settings_get``, ``settings_update``."""

    def __init__(self, transport: Transport) -> None:
        self._t = transport

    async def get(self, *, workspace_id: Optional[str] = None) -> Result[WorkspaceSettings]:
        return await self._t.request("GET", "/settings", workspace_id=workspace_id)

    async def update(
        self, params: SettingsUpdateParams, *, workspace_id: Optional[str] = None
    ) -> Result[WorkspaceSettings]:
        """Turn the office mode on or off, or set the default DPS series (``None`` resets it).

        Errors: ``ERROR_PROXY_MODE_UNAVAILABLE``, ``ERROR_PROXY_MODE_IN_USE``,
        ``ERROR_DPS_SERIES_INVALID``.
        """
        return await self._t.request("PATCH", "/settings", json=params, workspace_id=workspace_id)
