import os
from typing import Optional, Union

from .api_keys._api_key import ApiKey
from .api_keys._api_keys import ApiKeys
from .audiences._audience import Audience
from .audiences._audiences import Audiences
from .automations._automation import (Automation, AutomationConnection,
                                      AutomationConnectionType,
                                      AutomationListItem,
                                      AutomationResponseStep, AutomationRun,
                                      AutomationRunListItem,
                                      AutomationRunSkipReason,
                                      AutomationRunStatus, AutomationRunStep,
                                      AutomationStatus, AutomationStep,
                                      AutomationStepType,
                                      SkipRepeatsAlwaysConfig,
                                      SkipRepeatsForConfig,
                                      SkipRepeatsStepConfig,
                                      SkipRepeatsStepOutput,
                                      TopicUpdateStepConfig)
from .automations._automations import Automations
from .broadcasts._broadcast import Broadcast
from .broadcasts._broadcast_recipient import (BroadcastRecipient,
                                              BroadcastRecipientBounceType,
                                              BroadcastRecipientClickedLink,
                                              BroadcastRecipientEventType)
from .broadcasts._broadcasts import Broadcasts
from .broadcasts._clicked_link import ClickedLink
from .contact_properties._contact_properties import ContactProperties
from .contact_properties._contact_property import ContactProperty
from .contacts._contact import Contact
from .contacts._contact_topic import ContactTopic, TopicSubscriptionUpdate
from .contacts._contacts import Contacts
from .contacts._topics import Topics as ContactsTopics
from .contacts.imports._contact_import import (ContactImport,
                                               ContactImportCounts)
from .contacts.imports._contact_imports import ContactImports
from .contacts.segments._contact_segment import ContactSegment
from .contacts.segments._contact_segments import ContactSegments
from .domains._domain import (Domain, DomainCapabilities,
                              DomainCapabilityStatus, DomainConnectLink,
                              DomainConnectLinkPurpose)
from .domains._domains import Domains
from .domains.claims._domain_claim import DomainClaim, DomainClaimRecord
from .domains.claims._domain_claims import DomainClaims
from .domains.forge._domain_forge import DomainForge
from .emails._attachment import Attachment, RemoteAttachment
from .emails._attachments import Attachments as EmailAttachments
from .emails._batch import Batch, BatchValidationError
from .emails._email import Email
from .emails._emails import Emails, EmailTemplate
from .emails._received_email import (AttachmentWithSignedUrl, EmailAttachment,
                                     EmailAttachmentDetails, ListReceivedEmail,
                                     ReceivedEmail)
from .emails._receiving import Receiving as EmailsReceiving
from .emails._tag import Tag
from .events._event import (Event, EventListItem, EventSchema,
                            EventSchemaFieldType)
from .events._events import Events
from .http_client import HTTPClient
from .http_client_async import \
    AsyncHTTPClient  # Okay to import AsyncHTTPClient since it is just an interface.
from .http_client_requests import RequestsClient
from .inboxes._inbox import (Inbox, InboxListItem, InboxMessageFolder,
                             MoveThreadFolder)
from .inboxes._inboxes import Inboxes
from .inboxes.agent._inbox_agent import InboxAgent
from .inboxes.agent._inbox_agent_settings import (InboxAgentAction,
                                                  InboxAgentSettings,
                                                  InboxAgentTone)
from .inboxes.drafts._inbox_draft import (InboxDraft, InboxDraftAttachment,
                                          InboxDraftListItem, InboxDraftType)
from .inboxes.drafts._inbox_drafts import InboxDrafts
from .inboxes.labels._inbox_label import InboxLabel
from .inboxes.labels._inbox_labels import InboxLabels
from .inboxes.threads._inbox_thread import (InboxThread, InboxThreadLabel,
                                            InboxThreadSearchResult,
                                            InboxThreadSummary)
from .inboxes.threads._inbox_threads import InboxThreads
from .inboxes.threads.emails._inbox_thread_email import (
    InboxThreadEmail, InboxThreadEmailAttachment)
from .inboxes.threads.emails._inbox_thread_emails import InboxThreadEmails
from .inboxes.threads.labels._inbox_thread_labels import InboxThreadLabels
from .logs._log import Log
from .logs._logs import Logs
from .oauth_grants._oauth_grant import OAuthGrant, OAuthGrantClient
from .oauth_grants._oauth_grants import OAuthGrants
from .request import Request
from .security_checks._security_check import (SecurityCheck,
                                              SecurityCheckApiKeyFinding,
                                              SecurityCheckFinding,
                                              SecurityCheckId,
                                              SecurityCheckOAuthGrantFinding,
                                              SecurityCheckSdkVersionFinding)
from .security_checks._security_checks import SecurityChecks
from .segments._segment import Segment
from .segments._segments import Segments
from .suppressions._suppression import (Suppression, SuppressionListItem,
                                        SuppressionOrigin)
from .suppressions._suppressions import Suppressions
from .suppressions.batch._suppressions_batch import (BatchRemovedSuppression,
                                                     BatchSuppression,
                                                     SuppressionsBatch)
from .templates._template import Template, TemplateListItem, Variable
from .templates._templates import Templates
from .topics._topic import Topic, TopicVisibility
from .topics._topics import Topics
from .usage._usage import (AiCreditsUsage, AutomationRunsUsage,
                           BroadcastsUsage, ContactsUsage, DomainsUsage,
                           EmailsDailyUsage, EmailsMonthlyUsage, EmailsUsage,
                           RateLimitUsage, SegmentsUsage, Usage)
from .version import __version__, get_version
from .webhooks._webhook import (VerifyWebhookOptions, Webhook, WebhookEvent,
                                WebhookHeaders, WebhookStatus)
from .webhooks._webhook_event import (BaseEmailEventData, ContactCreatedEvent,
                                      ContactDeletedEvent, ContactEventData,
                                      ContactTopicsEventData,
                                      ContactTopicSubscription,
                                      ContactTopicsUpdatedEvent,
                                      ContactUpdatedEvent, DomainCreatedEvent,
                                      DomainDeletedEvent, DomainEventData,
                                      DomainUpdatedEvent, EmailBouncedEvent,
                                      EmailClickedEvent, EmailComplainedEvent,
                                      EmailDeliveredEvent,
                                      EmailDeliveryDelayedEvent,
                                      EmailFailedEvent, EmailOpenedEvent,
                                      EmailReceivedEvent, EmailScheduledEvent,
                                      EmailSentEvent, EmailSuppressedEvent,
                                      InboxCreatedEvent, InboxDeletedEvent,
                                      InboxDeletedEventData,
                                      InboxDraftCreatedEvent,
                                      InboxDraftDeletedEvent,
                                      InboxDraftEventData, InboxDraftSentEvent,
                                      InboxDraftSentEventData,
                                      InboxDraftUpdatedEvent,
                                      InboxEmailReceivedEvent,
                                      InboxEmailSentEvent, InboxEventData,
                                      InboxEventDraft, InboxEventEmail,
                                      InboxEventEmailAttachment,
                                      InboxEventSource,
                                      InboxThreadAssignedEvent,
                                      InboxThreadAssignedEventData,
                                      InboxThreadCreatedEvent,
                                      InboxThreadEmailEventData,
                                      InboxThreadFolderUpdatedEvent,
                                      InboxThreadFolderUpdatedEventData,
                                      InboxThreadLabelsUpdatedEvent,
                                      InboxThreadLabelsUpdatedEventData,
                                      InboxThreadUnassignedEvent,
                                      InboxThreadUnassignedEventData,
                                      InboxUpdatedEvent,
                                      ReceivedEmailEventData,
                                      SuppressionAddedEvent,
                                      SuppressionEventData,
                                      SuppressionRemovedEvent,
                                      TopicCreatedEvent, TopicDeletedEvent,
                                      TopicEventData, TopicUpdatedEvent,
                                      WebhookEventPayload)
from .webhooks._webhooks import Webhooks

# Type for clients that support both sync and async
ResendHTTPClient = Union[HTTPClient, AsyncHTTPClient]

# Sync HTTP client — always set, can be overridden with a custom HTTPClient.
default_http_client: ResendHTTPClient = RequestsClient()

# Async HTTP client — auto-detected if httpx or httpx2 is installed, can be
# overridden with any AsyncHTTPClient subclass. Set to None if no async library
# is available.
default_async_http_client: Optional[AsyncHTTPClient] = None
_auto_async_http_client: Optional[AsyncHTTPClient] = None

# Config vars
api_key = os.environ.get("RESEND_API_KEY")
api_url = os.environ.get("RESEND_API_URL", "https://api.resend.com")


__all__ = [
    "__version__",
    "get_version",
    "Request",
    "Emails",
    "ApiKeys",
    "Domains",
    "DomainClaims",
    "DomainForge",
    "Batch",
    "Audiences",
    "Automations",
    "Contacts",
    "ContactImports",
    "ContactProperties",
    "Broadcasts",
    "Events",
    "Segments",
    "Templates",
    "Webhooks",
    "Topics",
    "Logs",
    "OAuthGrants",
    "SecurityChecks",
    "Suppressions",
    "SuppressionsBatch",
    "Usage",
    "Inboxes",
    "InboxAgent",
    "InboxLabels",
    "InboxThreads",
    "InboxThreadEmails",
    "InboxThreadLabels",
    "InboxDrafts",
    # Types
    "Audience",
    "Automation",
    "AutomationConnection",
    "AutomationConnectionType",
    "AutomationListItem",
    "AutomationResponseStep",
    "AutomationRun",
    "AutomationRunListItem",
    "AutomationRunStatus",
    "AutomationRunStep",
    "AutomationStatus",
    "AutomationStep",
    "AutomationStepType",
    "AutomationRunSkipReason",
    "SkipRepeatsAlwaysConfig",
    "SkipRepeatsForConfig",
    "SkipRepeatsStepConfig",
    "SkipRepeatsStepOutput",
    "TopicUpdateStepConfig",
    "Event",
    "EventListItem",
    "EventSchema",
    "EventSchemaFieldType",
    "Contact",
    "ContactImport",
    "ContactImportCounts",
    "ContactSegment",
    "ContactSegments",
    "ContactProperty",
    "ContactTopic",
    "TopicSubscriptionUpdate",
    "Domain",
    "DomainCapabilities",
    "DomainCapabilityStatus",
    "DomainConnectLink",
    "DomainConnectLinkPurpose",
    "DomainClaim",
    "DomainClaimRecord",
    "ApiKey",
    "Log",
    "Email",
    "Attachment",
    "RemoteAttachment",
    "EmailTemplate",
    "Tag",
    "Broadcast",
    "ClickedLink",
    "BroadcastRecipient",
    "BroadcastRecipientBounceType",
    "BroadcastRecipientClickedLink",
    "BroadcastRecipientEventType",
    "Segment",
    "Suppression",
    "SuppressionListItem",
    "SuppressionOrigin",
    "BatchSuppression",
    "BatchRemovedSuppression",
    "Template",
    "TemplateListItem",
    "Variable",
    "Webhook",
    "WebhookEvent",
    "WebhookEventPayload",
    "WebhookHeaders",
    "WebhookStatus",
    "VerifyWebhookOptions",
    "BaseEmailEventData",
    "ReceivedEmailEventData",
    "ContactEventData",
    "DomainEventData",
    "EmailSentEvent",
    "EmailScheduledEvent",
    "EmailDeliveredEvent",
    "EmailDeliveryDelayedEvent",
    "EmailComplainedEvent",
    "EmailBouncedEvent",
    "EmailOpenedEvent",
    "EmailClickedEvent",
    "EmailReceivedEvent",
    "EmailFailedEvent",
    "EmailSuppressedEvent",
    "ContactCreatedEvent",
    "ContactUpdatedEvent",
    "ContactDeletedEvent",
    "ContactTopicsEventData",
    "ContactTopicsUpdatedEvent",
    "ContactTopicSubscription",
    "DomainCreatedEvent",
    "DomainUpdatedEvent",
    "DomainDeletedEvent",
    "SuppressionEventData",
    "SuppressionAddedEvent",
    "SuppressionRemovedEvent",
    "TopicEventData",
    "TopicCreatedEvent",
    "TopicUpdatedEvent",
    "TopicDeletedEvent",
    "InboxEventSource",
    "InboxEventEmail",
    "InboxEventEmailAttachment",
    "InboxEventDraft",
    "InboxEventData",
    "InboxDeletedEventData",
    "InboxThreadEmailEventData",
    "InboxThreadFolderUpdatedEventData",
    "InboxThreadAssignedEventData",
    "InboxThreadUnassignedEventData",
    "InboxThreadLabelsUpdatedEventData",
    "InboxDraftEventData",
    "InboxDraftSentEventData",
    "InboxCreatedEvent",
    "InboxUpdatedEvent",
    "InboxDeletedEvent",
    "InboxThreadCreatedEvent",
    "InboxEmailReceivedEvent",
    "InboxEmailSentEvent",
    "InboxThreadFolderUpdatedEvent",
    "InboxThreadAssignedEvent",
    "InboxThreadUnassignedEvent",
    "InboxThreadLabelsUpdatedEvent",
    "InboxDraftCreatedEvent",
    "InboxDraftUpdatedEvent",
    "InboxDraftSentEvent",
    "InboxDraftDeletedEvent",
    "Inbox",
    "InboxListItem",
    "InboxMessageFolder",
    "MoveThreadFolder",
    "InboxAgentAction",
    "InboxAgentSettings",
    "InboxAgentTone",
    "InboxLabel",
    "InboxThread",
    "InboxThreadLabel",
    "InboxThreadSearchResult",
    "InboxThreadSummary",
    "InboxThreadEmail",
    "InboxThreadEmailAttachment",
    "InboxDraft",
    "InboxDraftAttachment",
    "InboxDraftListItem",
    "InboxDraftType",
    "Topic",
    "TopicVisibility",
    "OAuthGrant",
    "OAuthGrantClient",
    "SecurityCheck",
    "SecurityCheckFinding",
    "SecurityCheckId",
    "SecurityCheckApiKeyFinding",
    "SecurityCheckOAuthGrantFinding",
    "SecurityCheckSdkVersionFinding",
    "BatchValidationError",
    "ReceivedEmail",
    "EmailAttachment",
    "AttachmentWithSignedUrl",
    "EmailAttachmentDetails",
    "ListReceivedEmail",
    # Receiving types (for type hints)
    "EmailsReceiving",
    "EmailAttachments",
    "ContactsTopics",
    "EmailsUsage",
    "EmailsDailyUsage",
    "EmailsMonthlyUsage",
    "ContactsUsage",
    "SegmentsUsage",
    "BroadcastsUsage",
    "AiCreditsUsage",
    "AutomationRunsUsage",
    "DomainsUsage",
    "RateLimitUsage",
    # HTTP Clients
    "HTTPClient",
    # Default HTTP Client
    "RequestsClient",
]

# Add async exports and auto-detect async client if httpx or httpx2 is available
try:
    from .async_request import AsyncRequest  # noqa: F401
    from .http_client_httpx import HTTPXClient  # noqa: F401

    _auto_async_http_client = HTTPXClient()
    default_async_http_client = _auto_async_http_client
    __all__.extend(["AsyncHTTPClient", "HTTPXClient", "AsyncRequest"])
except ImportError:
    pass
