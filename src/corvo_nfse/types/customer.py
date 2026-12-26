"""Customer, CNPJ lookup, schedule, import and integration wire types."""

from __future__ import annotations

from . import models

SavedCustomer = models.SavedCustomer
CustomerUpdateParams = models.UpdateCustomer
CnpjProfile = models.CnpjProfile
SavedForeignCustomer = models.SavedForeignCustomer

Schedule = models.Schedule
ScheduleRun = models.ScheduleRun
ScheduleUpdateParams = models.UpdateSchedule

ImportJob = models.ImportJob
ImportStart = models.ImportStart
ImportRow = models.ImportRow
ImportCounters = models.ImportCounters


ImportEmitParams = models.EmitImport

ImportRowUpdateParams = models.UpdateImportRow

IntegrationProvider = models.IntegrationProvider
IntegrationConnection = models.IntegrationConnection
IntegrationConnectionCreated = models.IntegrationConnectionCreated
IntegrationConnectionCreateParams = models.CreateConnection
IntegrationCredentialsUpdateParams = models.UpdateCredentials
IntegrationRule = models.IntegrationRule
IntegrationRuleInput = models.IntegrationRuleInput
IntegrationRulesParams = models.PutRules
IntegrationEvent = models.IntegrationEvent
IntegrationOperation = models.IntegrationOperation
IntegrationOperationRetry = models.IntegrationOperationRetry
IntegrationCompleteCustomerParams = models.CompleteCustomer
IntegrationOperationDetail = models.IntegrationOperationDetail
IntegrationOperationResolved = models.IntegrationOperationResolved
IntegrationOperationResolveParams = models.ResolveOperation
IntegrationOperationIgnoreParams = models.IgnoreOperation
