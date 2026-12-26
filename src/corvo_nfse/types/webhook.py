"""Webhook wire types and the 42 event names you can subscribe to (NFS-e, NF-e and NFC-e).

``webhook.test`` is only sent by ``webhooks.test()`` and cannot be subscribed.

A webhook created with an API key is tied to that key's environment (``environment`` is ``test``
or ``live``) and only receives its events: a ``corvo_test_`` key cannot reach live webhooks.
Destinations that resolve to private, loopback, link-local, CGNAT, benchmarking, multicast or
NAT64/6to4 addresses are refused when the webhook is registered and when it is delivered.
"""

from __future__ import annotations

from typing import List, Literal, TypedDict

from . import models

WEBHOOK_EVENTS = (
    "nfse.invoice.authorized",
    "nfse.invoice.rejected",
    "nfse.invoice.failed",
    "nfse.invoice.reconciliation_required",
    "nfse.invoice.manual_review",
    "nfse.invoice.documents_ready",
    "nfse.invoice.email_sent",
    "nfse.invoice.email_failed",
    "nfse.invoice.fiscal_discrepancy",
    "nfse.invoice.cancelled",
    "nfse.invoice.cancellation_rejected",
    "nfse.invoice.taker_rejected",
    "nfe.document.authorized",
    "nfe.document.rejected",
    "nfe.document.denied",
    "nfe.document.failed",
    "nfe.document.reconciliation_required",
    "nfe.document.manual_review",
    "nfe.document.documents_ready",
    "nfe.document.email_sent",
    "nfe.document.email_failed",
    "nfe.document.cancelled",
    "nfe.document.cancellation_rejected",
    "nfe.document.corrected",
    "nfe.inutilization.completed",
    "nfe.inutilization.rejected",
    "nfce.document.authorized",
    "nfce.document.rejected",
    "nfce.document.denied",
    "nfce.document.failed",
    "nfce.document.reconciliation_required",
    "nfce.document.manual_review",
    "nfce.document.documents_ready",
    "nfce.document.email_sent",
    "nfce.document.email_failed",
    "nfce.document.cancelled",
    "nfce.document.cancellation_rejected",
    "nfce.inutilization.completed",
    "nfce.inutilization.rejected",
    "nfce.contingency.deadline_near",
    "nfe.contingency.entered",
    "nfe.contingency.exited",
)

#: The name of an event. For the body a delivery carries, see :data:`WebhookEventEnvelope`.
WebhookEvent = models.WebhookEventType
#: The body of a webhook: ``id``, ``type``, ``environment``, ``createdAt``, ``data`` and
#: ``workspaceId`` (the workspace where it happened; absent on events stored before contract 0.7.0).
WebhookEventEnvelope = models.WebhookEvent

Environment = Literal["test", "live"]

Webhook = models.Webhook
WebhookWithSecret = models.WebhookWithSecret
WebhookCreateParams = models.CreateWebhookConfig
WebhookDelivery = models.WebhookDelivery
WebhookDeliveryStats = models.WebhookStats
WebhookTestResult = models.WebhookTestResult
WebhookRetried = models.WebhookRetried


class WebhookListParams(TypedDict, total=False):
    limit: int
    cursor: str


class WebhookDeliveryListParams(TypedDict, total=False):
    hours: int
    environment: Environment
    limit: int
    cursor: str


WebhookEvents = List[models.WebhookEventType]
