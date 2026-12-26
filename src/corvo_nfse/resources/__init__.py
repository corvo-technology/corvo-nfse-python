"""Resource namespaces mounted on the Corvo client."""

from __future__ import annotations

from .accountant_package import AccountantPackage
from .billing import Billing
from .certificates import Certificates
from .companies import Companies
from .company_setup import DpsSequences, FiscalProfiles, ServiceTaxProfiles
from .credits import Credits
from .customers import Cnpj, Customers
from .fiscal_portal import FiscalPortal
from .health import Health
from .imports import Imports
from .integrations import IntegrationConnections, IntegrationOperations, Integrations
from .invoice_package import InvoicePackage
from .invoices import Invoices
from .mei_limit import MeiLimits
from .nfe_marketplaces import NfeMarketplaces
from .plans import Plans
from .schedules import Schedules
from .service_favorites import ServiceFavorites
from .settings import Settings
from .webhooks import Deliveries, Webhooks
from .workspaces import Workspaces

__all__ = [
    "AccountantPackage",
    "Billing",
    "Certificates",
    "Cnpj",
    "Companies",
    "Credits",
    "Customers",
    "Deliveries",
    "DpsSequences",
    "FiscalPortal",
    "FiscalProfiles",
    "Health",
    "Imports",
    "IntegrationConnections",
    "IntegrationOperations",
    "Integrations",
    "InvoicePackage",
    "Invoices",
    "MeiLimits",
    "NfeMarketplaces",
    "Plans",
    "Schedules",
    "ServiceFavorites",
    "ServiceTaxProfiles",
    "Settings",
    "Webhooks",
    "Workspaces",
]
