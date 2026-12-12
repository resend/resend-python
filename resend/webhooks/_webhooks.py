import base64
import hmac
import json
import time
from hashlib import sha256
from typing import Any, Dict, List, Optional, cast

from typing_extensions import Literal, NotRequired, TypedDict

from resend import request
from resend._base_response import BaseResponse
from resend.pagination_helper import PaginationHelper

# Async imports (optional - only available with pip install resend[async])
try:
    from resend.async_request import AsyncRequest
except ImportError:
    pass
from resend.webhooks._webhook import (VerifyWebhookOptions, Webhook,
                                      WebhookEvent, WebhookStatus)
from resend.webhooks._webhook_event import WebhookEventPayload

# Default tolerance for timestamp validation (5 minutes)
DEFAULT_WEBHOOK_TOLERANCE_SECONDS = 300


class Webhooks:
    class ListEventsParams(TypedDict):
        limit: NotRequired[int]
        """
        Number of webhook events to retrieve. Maximum is 100, and minimum is 1.
        """
        after: NotRequired[str]
        """
        The ID after which we'll retrieve more webhook events.
        """

    class ListEventAttemptsParams(TypedDict):
        limit: NotRequired[int]
        """
        Number of delivery attempts to retrieve. Maximum is 100, and minimum is 1.
        """
        after: NotRequired[str]
        """
        The ID after which we'll retrieve more delivery attempts.
        """

    class WebhookEventSummary(TypedDict):
        id: str
        """
        The webhook event ID.
        """
        type: WebhookEvent
        """
        The webhook event type.
        """
        created_at: str
        """
        The date and time when the webhook event was created.
        """
        status: Literal["pending", "attempting", "success", "failed"]
        """
        The delivery status of the webhook event.
        """

    class ListEventsResponse(BaseResponse):
        object: str
        """
        The object type, always "list".
        """
        has_more: bool
        """
        Whether there are more webhook events available for pagination.
        """
        data: List["Webhooks.WebhookEventSummary"]
        """
        A list of webhook events.
        """

    class GetEventResponse(BaseResponse):
        object: str
        """
        The object type, always "webhook_event".
        """
        id: str
        """
        The webhook event ID.
        """
        type: WebhookEvent
        """
        The webhook event type.
        """
        created_at: str
        """
        The date and time when the webhook event was created.
        """
        status: Literal["pending", "attempting", "success", "failed"]
        """
        The delivery status of the webhook event.
        """
        next_attempt_at: Optional[str]
        """
        The date and time of the next delivery attempt, if one is scheduled.
        """
        payload: WebhookEventPayload
        """
        The webhook event payload.
        """

    class ReplayEventResponse(BaseResponse):
        object: str
        """
        The object type, always "webhook_event".
        """
        id: str
        """
        The webhook event ID.
        """

    class WebhookEventAttempt(TypedDict):
        id: str
        """
        The delivery attempt ID.
        """
        http_status_code: int
        """
        The HTTP status code returned by the webhook endpoint.
        """
        response: str
        """
        The response returned by the webhook endpoint.
        """
        sent_at: str
        """
        The date and time when the delivery attempt was sent.
        """

    class ListEventAttemptsResponse(BaseResponse):
        object: str
        """
        The object type, always "list".
        """
        has_more: bool
        """
        Whether there are more delivery attempts available for pagination.
        """
        data: List["Webhooks.WebhookEventAttempt"]
        """
        A list of webhook event delivery attempts.
        """

    class ListParams(TypedDict):
        limit: NotRequired[int]
        """
        Number of webhooks to retrieve. Maximum is 100, and minimum is 1.
        """
        after: NotRequired[str]
        """
        The ID after which we'll retrieve more webhooks (for pagination).
        This ID will not be included in the returned list.
        Cannot be used with the before parameter.
        """
        before: NotRequired[str]
        """
        The ID before which we'll retrieve more webhooks (for pagination).
        This ID will not be included in the returned list.
        Cannot be used with the after parameter.
        """

    class ListResponse(BaseResponse):
        """
        ListResponse type that wraps a list of webhook objects with pagination metadata

        Attributes:
            object (str): The object type, always "list"
            data (List[Webhook]): A list of webhook objects
            has_more (bool): Whether there are more results available
        """

        object: str
        """
        The object type, always "list"
        """
        data: List[Webhook]
        """
        A list of webhook objects
        """
        has_more: bool
        """
        Whether there are more results available for pagination
        """

    class CreateWebhookResponse(BaseResponse):
        """
        CreateWebhookResponse is the type that wraps the response of the webhook that was created

        Attributes:
            object (str): The object type, always "webhook"
            id (str): The ID of the created webhook
            signing_secret (str): The signing secret for webhook verification
        """

        object: str
        """
        The object type, always "webhook"
        """
        id: str
        """
        The ID of the created webhook
        """
        signing_secret: str
        """
        The signing secret for webhook verification
        """

    class CreateParams(TypedDict):
        endpoint: str
        """
        The URL where webhook events will be sent.
        """
        events: List[WebhookEvent]
        """
        Array of event types to subscribe to.
        See https://resend.com/docs/dashboard/webhooks/event-types for available options.
        """

    class UpdateParams(TypedDict):
        webhook_id: str
        """
        The webhook ID.
        """
        endpoint: NotRequired[str]
        """
        The URL where webhook events will be sent.
        """
        events: NotRequired[List[WebhookEvent]]
        """
        Array of event types to subscribe to.
        """
        status: NotRequired[WebhookStatus]
        """
        The webhook status. Can be either "enabled" or "disabled".
        """

    class UpdateWebhookResponse(BaseResponse):
        """
        UpdateWebhookResponse is the type that wraps the response of the webhook that was updated

        Attributes:
            object (str): The object type, always "webhook"
            id (str): The ID of the updated webhook
        """

        object: str
        """
        The object type, always "webhook"
        """
        id: str
        """
        The ID of the updated webhook
        """

    class DeleteWebhookResponse(BaseResponse):
        """
        DeleteWebhookResponse is the type that wraps the response of the webhook that was deleted

        Attributes:
            object (str): The object type, always "webhook"
            id (str): The ID of the deleted webhook
            deleted (bool): Whether the webhook was successfully deleted
        """

        object: str
        """
        The object type, always "webhook"
        """
        id: str
        """
        The ID of the deleted webhook
        """
        deleted: bool
        """
        Whether the webhook was successfully deleted
        """

    class RotateSigningSecretResponse(BaseResponse):
        """
        RotateSigningSecretResponse is the type that wraps the response of the webhook whose signing secret was rotated

        Attributes:
            object (str): The object type, always "webhook"
            id (str): The ID of the webhook
            signing_secret (str): The new signing secret for webhook verification
        """

        object: str
        """
        The object type, always "webhook"
        """
        id: str
        """
        The ID of the webhook
        """
        signing_secret: str
        """
        The new signing secret for webhook verification
        """

    @classmethod
    def create(cls, params: CreateParams) -> CreateWebhookResponse:
        """
        Create a webhook to receive real-time notifications about email events.
        see more: https://resend.com/docs/api-reference/webhooks/create-webhook

        Args:
            params (CreateParams): The webhook creation parameters
                - endpoint: The URL where webhook events will be sent
                - events: Array of event types to subscribe to

        Returns:
            CreateWebhookResponse: The created webhook response with id and signing_secret
        """
        path = "/webhooks"
        resp = request.Request[Webhooks.CreateWebhookResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="post"
        ).perform_with_content()
        return resp

    @classmethod
    def get(cls, webhook_id: str) -> Webhook:
        """
        Retrieve a single webhook for the authenticated user.
        see more: https://resend.com/docs/api-reference/webhooks/get-webhook

        Args:
            webhook_id (str): The webhook ID

        Returns:
            Webhook: The webhook object
        """
        path = f"/webhooks/{webhook_id}"
        resp = request.Request[Webhook](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    def update(cls, params: UpdateParams) -> UpdateWebhookResponse:
        """
        Update an existing webhook configuration.
        see more: https://resend.com/docs/api-reference/webhooks/update-webhook

        Args:
            params (UpdateParams): The webhook update parameters
                - webhook_id: The webhook ID
                - endpoint: (Optional) The URL where webhook events will be sent
                - events: (Optional) Array of event types to subscribe to
                - status: (Optional) The webhook status ("enabled" or "disabled")

        Returns:
            UpdateWebhookResponse: The updated webhook response with id
        """
        webhook_id = params["webhook_id"]
        path = f"/webhooks/{webhook_id}"

        resp = request.Request[Webhooks.UpdateWebhookResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="patch"
        ).perform_with_content()
        return resp

    @classmethod
    def list(cls, params: Optional[ListParams] = None) -> ListResponse:
        """
        Retrieve a list of webhooks for the authenticated user.
        see more: https://resend.com/docs/api-reference/webhooks/list-webhooks

        Args:
            params (Optional[ListParams]): Optional pagination parameters
                - limit: Number of webhooks to retrieve (max 100, min 1).
                  If not provided, all webhooks will be returned without pagination.
                - after: ID after which to retrieve more webhooks
                - before: ID before which to retrieve more webhooks

        Returns:
            ListResponse: A list of webhook objects
        """
        base_path = "/webhooks"
        query_params = cast(Dict[Any, Any], params) if params else None
        path = PaginationHelper.build_paginated_path(base_path, query_params)
        resp = request.Request[Webhooks.ListResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    def list_events(
        cls, webhook_id: str, params: Optional[ListEventsParams] = None
    ) -> ListEventsResponse:
        """
        Retrieve a list of events delivered to a webhook.
        see more: https://resend.com/docs/api-reference/webhooks/list-events

        Args:
            webhook_id (str): The webhook ID
            params (Optional[ListEventsParams]): Optional pagination parameters

        Returns:
            ListEventsResponse: A list of webhook events
        """
        base_path = f"/webhooks/{webhook_id}/events"
        query_params = cast(Dict[Any, Any], params) if params else None
        path = PaginationHelper.build_paginated_path(base_path, query_params)
        return request.Request[Webhooks.ListEventsResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()

    @classmethod
    def get_event(cls, webhook_id: str, event_id: str) -> GetEventResponse:
        """
        Retrieve a single event delivered to a webhook.
        see more: https://resend.com/docs/api-reference/webhooks/get-event

        Args:
            webhook_id (str): The webhook ID
            event_id (str): The webhook event ID

        Returns:
            GetEventResponse: The webhook event
        """
        path = f"/webhooks/{webhook_id}/events/{event_id}"
        return request.Request[Webhooks.GetEventResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()

    @classmethod
    def replay_event(cls, webhook_id: str, event_id: str) -> ReplayEventResponse:
        """
        Queue one more delivery of a webhook event to its webhook.
        see more: https://resend.com/docs/api-reference/webhooks/replay-event

        Args:
            webhook_id (str): The webhook ID
            event_id (str): The webhook event ID

        Returns:
            ReplayEventResponse: The replayed webhook event
        """
        path = f"/webhooks/{webhook_id}/events/{event_id}/replay"
        return request.Request[Webhooks.ReplayEventResponse](
            path=path, params={}, verb="post"
        ).perform_with_content()

    @classmethod
    def list_event_attempts(
        cls,
        webhook_id: str,
        event_id: str,
        params: Optional[ListEventAttemptsParams] = None,
    ) -> ListEventAttemptsResponse:
        """
        Retrieve the delivery attempts for a webhook event.
        see more: https://resend.com/docs/api-reference/webhooks/list-event-attempts

        Args:
            webhook_id (str): The webhook ID
            event_id (str): The webhook event ID
            params (Optional[ListEventAttemptsParams]): Optional pagination parameters

        Returns:
            ListEventAttemptsResponse: A list of delivery attempts
        """
        base_path = f"/webhooks/{webhook_id}/events/{event_id}/attempts"
        query_params = cast(Dict[Any, Any], params) if params else None
        path = PaginationHelper.build_paginated_path(base_path, query_params)
        return request.Request[Webhooks.ListEventAttemptsResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()

    @classmethod
    def remove(cls, webhook_id: str) -> DeleteWebhookResponse:
        """
        Remove an existing webhook.
        see more: https://resend.com/docs/api-reference/webhooks/delete-webhook

        Args:
            webhook_id (str): The webhook ID

        Returns:
            DeleteWebhookResponse: The deleted webhook response
        """
        path = f"/webhooks/{webhook_id}"
        resp = request.Request[Webhooks.DeleteWebhookResponse](
            path=path, params={}, verb="delete"
        ).perform_with_content()
        return resp

    @classmethod
    def rotate_signing_secret(cls, webhook_id: str) -> RotateSigningSecretResponse:
        """
        Rotate the signing secret of a webhook.
        see more: https://resend.com/docs/api-reference/webhooks/rotate-signing-secret

        Args:
            webhook_id (str): The webhook ID

        Returns:
            RotateSigningSecretResponse: The webhook with its new signing_secret
        """
        path = f"/webhooks/{webhook_id}/signing-secret/rotate"
        return request.Request[Webhooks.RotateSigningSecretResponse](
            path=path, params={}, verb="post"
        ).perform_with_content()

    @classmethod
    def verify(cls, options: VerifyWebhookOptions) -> WebhookEventPayload:
        """
        Verify validates a webhook payload using HMAC-SHA256 signature verification.
        This implements manual verification without external dependencies.

        On success, returns the parsed JSON payload (same contract as the Node SDK
        and https://resend.com/docs/webhooks/verify-webhooks-requests).

        see more: https://docs.svix.com/receiving/verifying-payloads/how-manual

        Args:
            options (VerifyWebhookOptions): The webhook verification parameters
                - payload: The raw request body as a string
                - headers: The Svix headers (svix-id, svix-timestamp, svix-signature)
                - webhook_secret: The webhook signing secret (starts with whsec_)

        Raises:
            ValueError: If verification fails, required parameters are missing,
                or the verified payload is not valid JSON

        Returns:
            WebhookEventPayload: The parsed webhook event after successful verification
        """
        # Validate required parameters
        if not options:
            raise ValueError("options cannot be None")

        if not options.get("payload"):
            raise ValueError("payload cannot be empty")

        if not options.get("webhook_secret"):
            raise ValueError("webhook_secret cannot be empty")

        headers = options.get("headers")
        if not headers:
            raise ValueError("headers are required")

        if not headers.get("id"):
            raise ValueError("svix-id header is required")

        if not headers.get("timestamp"):
            raise ValueError("svix-timestamp header is required")

        if not headers.get("signature"):
            raise ValueError("svix-signature header is required")

        # Step 1: Validate timestamp to prevent replay attacks
        try:
            timestamp = int(headers["timestamp"])
        except (ValueError, TypeError) as e:
            raise ValueError(f"invalid timestamp format: {e}")

        now = int(time.time())
        diff = now - timestamp
        if (
            diff > DEFAULT_WEBHOOK_TOLERANCE_SECONDS
            or diff < -DEFAULT_WEBHOOK_TOLERANCE_SECONDS
        ):
            raise ValueError(
                f"timestamp outside tolerance window: difference of {diff} seconds"
            )

        # Step 2: Construct signed content: {id}.{timestamp}.{payload}
        signed_content = f"{headers['id']}.{headers['timestamp']}.{options['payload']}"

        # Step 3: Decode the signing secret (strip whsec_ prefix and base64 decode)
        secret = options["webhook_secret"].strip()
        if secret.startswith("whsec_"):
            secret = secret[6:]  # Remove "whsec_" prefix

        if not secret:
            raise ValueError("webhook_secret cannot be empty")

        try:
            decoded_secret = base64.b64decode(secret, validate=True)
        except Exception as e:
            raise ValueError(f"failed to decode webhook secret: {e}") from e

        if not decoded_secret:
            raise ValueError("failed to decode webhook secret: decoded secret is empty")

        # Step 4: Calculate expected signature using HMAC-SHA256
        expected_signature = cls._generate_signature(
            decoded_secret, signed_content.encode("utf-8")
        )

        # Step 5: Compare signatures using constant-time comparison
        # The signature header contains space-separated signatures with version prefixes
        # (e.g., "v1,sig1 v1,sig2")
        signatures = headers["signature"].split(" ")
        for sig in signatures:
            # Strip version prefix (e.g., "v1,")
            parts = sig.split(",", 1)
            if len(parts) != 2 or parts[0] != "v1":
                continue

            received_signature = parts[1]
            # Compare bytes: str comparison raises TypeError on non-ASCII input
            if hmac.compare_digest(
                expected_signature.encode("utf-8"),
                received_signature.encode("utf-8", "replace"),
            ):
                try:
                    return cast(WebhookEventPayload, json.loads(options["payload"]))
                except json.JSONDecodeError as e:
                    raise ValueError(f"failed to parse webhook payload: {e}") from e

        raise ValueError("no matching signature found")

    @classmethod
    async def create_async(cls, params: CreateParams) -> CreateWebhookResponse:
        """
        Create a webhook (async).
        see more: https://resend.com/docs/api-reference/webhooks/create-webhook

        Args:
            params (CreateParams): The webhook creation parameters

        Returns:
            CreateWebhookResponse: The created webhook response with id and signing_secret
        """
        path = "/webhooks"
        resp = await AsyncRequest[Webhooks.CreateWebhookResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="post"
        ).perform_with_content()
        return resp

    @classmethod
    async def get_async(cls, webhook_id: str) -> Webhook:
        """
        Retrieve a single webhook (async).
        see more: https://resend.com/docs/api-reference/webhooks/get-webhook

        Args:
            webhook_id (str): The webhook ID

        Returns:
            Webhook: The webhook object
        """
        path = f"/webhooks/{webhook_id}"
        resp = await AsyncRequest[Webhook](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    async def update_async(cls, params: UpdateParams) -> UpdateWebhookResponse:
        """
        Update an existing webhook configuration (async).
        see more: https://resend.com/docs/api-reference/webhooks/update-webhook

        Args:
            params (UpdateParams): The webhook update parameters

        Returns:
            UpdateWebhookResponse: The updated webhook response with id
        """
        webhook_id = params["webhook_id"]
        path = f"/webhooks/{webhook_id}"
        resp = await AsyncRequest[Webhooks.UpdateWebhookResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="patch"
        ).perform_with_content()
        return resp

    @classmethod
    async def list_async(cls, params: Optional[ListParams] = None) -> ListResponse:
        """
        Retrieve a list of webhooks (async).
        see more: https://resend.com/docs/api-reference/webhooks/list-webhooks

        Args:
            params (Optional[ListParams]): Optional pagination parameters

        Returns:
            ListResponse: A list of webhook objects
        """
        base_path = "/webhooks"
        query_params = cast(Dict[Any, Any], params) if params else None
        path = PaginationHelper.build_paginated_path(base_path, query_params)
        resp = await AsyncRequest[Webhooks.ListResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    async def list_events_async(
        cls, webhook_id: str, params: Optional[ListEventsParams] = None
    ) -> ListEventsResponse:
        """
        Retrieve a list of events delivered to a webhook (async).
        see more: https://resend.com/docs/api-reference/webhooks/list-events

        Args:
            webhook_id (str): The webhook ID
            params (Optional[ListEventsParams]): Optional pagination parameters

        Returns:
            ListEventsResponse: A list of webhook events
        """
        base_path = f"/webhooks/{webhook_id}/events"
        query_params = cast(Dict[Any, Any], params) if params else None
        path = PaginationHelper.build_paginated_path(base_path, query_params)
        return await AsyncRequest[Webhooks.ListEventsResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()

    @classmethod
    async def get_event_async(cls, webhook_id: str, event_id: str) -> GetEventResponse:
        """
        Retrieve a single event delivered to a webhook (async).
        see more: https://resend.com/docs/api-reference/webhooks/get-event

        Args:
            webhook_id (str): The webhook ID
            event_id (str): The webhook event ID

        Returns:
            GetEventResponse: The webhook event
        """
        path = f"/webhooks/{webhook_id}/events/{event_id}"
        return await AsyncRequest[Webhooks.GetEventResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()

    @classmethod
    async def replay_event_async(
        cls, webhook_id: str, event_id: str
    ) -> ReplayEventResponse:
        """
        Queue one more delivery of a webhook event to its webhook (async).
        see more: https://resend.com/docs/api-reference/webhooks/replay-event

        Args:
            webhook_id (str): The webhook ID
            event_id (str): The webhook event ID

        Returns:
            ReplayEventResponse: The replayed webhook event
        """
        path = f"/webhooks/{webhook_id}/events/{event_id}/replay"
        return await AsyncRequest[Webhooks.ReplayEventResponse](
            path=path, params={}, verb="post"
        ).perform_with_content()

    @classmethod
    async def list_event_attempts_async(
        cls,
        webhook_id: str,
        event_id: str,
        params: Optional[ListEventAttemptsParams] = None,
    ) -> ListEventAttemptsResponse:
        """
        Retrieve the delivery attempts for a webhook event (async).
        see more: https://resend.com/docs/api-reference/webhooks/list-event-attempts

        Args:
            webhook_id (str): The webhook ID
            event_id (str): The webhook event ID
            params (Optional[ListEventAttemptsParams]): Optional pagination parameters

        Returns:
            ListEventAttemptsResponse: A list of delivery attempts
        """
        base_path = f"/webhooks/{webhook_id}/events/{event_id}/attempts"
        query_params = cast(Dict[Any, Any], params) if params else None
        path = PaginationHelper.build_paginated_path(base_path, query_params)
        return await AsyncRequest[Webhooks.ListEventAttemptsResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()

    @classmethod
    async def remove_async(cls, webhook_id: str) -> DeleteWebhookResponse:
        """
        Remove an existing webhook (async).
        see more: https://resend.com/docs/api-reference/webhooks/delete-webhook

        Args:
            webhook_id (str): The webhook ID

        Returns:
            DeleteWebhookResponse: The deleted webhook response
        """
        path = f"/webhooks/{webhook_id}"
        resp = await AsyncRequest[Webhooks.DeleteWebhookResponse](
            path=path, params={}, verb="delete"
        ).perform_with_content()
        return resp

    @classmethod
    async def rotate_signing_secret_async(
        cls, webhook_id: str
    ) -> RotateSigningSecretResponse:
        """
        Rotate the signing secret of a webhook (async).
        see more: https://resend.com/docs/api-reference/webhooks/rotate-signing-secret

        Args:
            webhook_id (str): The webhook ID

        Returns:
            RotateSigningSecretResponse: The webhook with its new signing_secret
        """
        path = f"/webhooks/{webhook_id}/signing-secret/rotate"
        return await AsyncRequest[Webhooks.RotateSigningSecretResponse](
            path=path, params={}, verb="post"
        ).perform_with_content()

    @staticmethod
    def _generate_signature(secret: bytes, content: bytes) -> str:
        """
        Generate an HMAC-SHA256 signature and return it as base64.

        Args:
            secret (bytes): The decoded webhook secret
            content (bytes): The content to sign

        Returns:
            str: The base64-encoded signature
        """
        h = hmac.new(secret, content, sha256)
        signature = h.digest()
        return base64.b64encode(signature).decode("utf-8")
