"""Workspace wire types: one workspace per company or client of your system, on your plan."""

from __future__ import annotations

from . import models

Workspace = models.Workspace
#: ``monthlyLimit`` absent or ``None`` means no limit.
WorkspaceCreateParams = models.CreateWorkspace
#: A key left out is unchanged; ``{"monthlyLimit": None}`` removes the limit.
WorkspaceUpdateParams = models.UpdateWorkspace
WorkspaceUsageReport = models.WorkspaceUsageReport
WorkspaceUsageRow = models.WorkspaceUsageRow
