from typing import (Any, AsyncIterator, Dict, Iterator, List, Optional, Union,
                    cast)

from typing_extensions import NotRequired, TypedDict

from resend import request
from resend._base_response import BaseResponse
from resend.pagination_helper import (ListAllParams, PaginationHelper,
                                      iterate_pages, iterate_pages_async,
                                      warn_list_without_limit)

from ._broadcast import Broadcast
from ._broadcast_recipient import (BroadcastRecipient,
                                   BroadcastRecipientBounceType,
                                   BroadcastRecipientEventType)
from ._clicked_link import ClickedLink

# Async imports (optional - only available with pip install resend[async])
try:
    from resend.async_request import AsyncRequest
except ImportError:
    pass

# _CreateParamsFrom is declared with functional TypedDict syntax here because
# "from" is a reserved keyword in Python, and this is the best way to
# support type-checking for it.
_CreateParamsFrom = TypedDict(
    "_CreateParamsFrom",
    {
        "from": str,
    },
)

_UpdateParamsFrom = TypedDict(
    "_UpdateParamsFrom",
    {
        "from": NotRequired[str],
    },
)


class Broadcasts:

    class CreateParams(_CreateParamsFrom):
        """CreateParams is the class that wraps the parameters for the create method.

        Attributes:
            from (str): The sender email address
            segment_id (NotRequired[str]): The ID of the segment you want to send to.
            audience_id (NotRequired[str]): The ID of the audience you want to send to. (deprecated: use segment_id)
            subject (str): Email subject.
            reply_to (NotRequired[Union[List[str], str]]): Reply-to email address(es).
            html (NotRequired[str]): The HTML version of the message.
            text (NotRequired[str]): The text version of the message.
            name (NotRequired[str]): The friendly name of the broadcast. Only used for internal reference.
            preview_text (NotRequired[str]): The preview text of the email.
            topic_id (NotRequired[Union[str, None]]): The topic ID that the broadcast will be scoped to.
            send (NotRequired[bool]): When true, the broadcast will be sent immediately after creation.
            scheduled_at (NotRequired[str]): Schedule the broadcast to be sent later. Only valid when send is true.
        """

        segment_id: NotRequired[str]
        """
        The ID of the segment you want to send to.
        """
        audience_id: NotRequired[str]
        """
        The ID of the audience you want to send to.

        .. deprecated::
            Use segment_id instead.
        """
        subject: str
        """
        Email subject.
        """
        reply_to: NotRequired[Union[List[str], str]]
        """
        Reply-to email address. For multiple addresses, send as an array of strings.
        """
        html: NotRequired[str]
        """
        The HTML version of the message.
        """
        text: NotRequired[str]
        """
        The text version of the message.
        """
        name: NotRequired[str]
        """
        The friendly name of the broadcast. Only used for internal reference.
        """
        preview_text: NotRequired[str]
        """
        The preview text of the email.
        """
        topic_id: NotRequired[Union[str, None]]
        """
        The topic ID that the broadcast will be scoped to.
        """
        send: NotRequired[bool]
        """
        When set to true, the broadcast will be sent immediately after creation.
        If false or not provided, the broadcast will be created as a draft.
        """
        scheduled_at: NotRequired[str]
        """
        Schedule the broadcast to be sent later.
        Only valid when send is set to true.
        The date should be in natural language (e.g.: in 1 min) or ISO 8601 format (e.g: 2024-08-05T11:52:01.858Z).
        """

    class UpdateParams(_UpdateParamsFrom):
        """UpdateParams is the class that wraps the parameters for the update method.

        Attributes:
            broadcast_id (str): The ID of the broadcast you want to update.
            segment_id (NotRequired[str]): The ID of the segment you want to send to.
            audience_id (NotRequired[str]): The ID of the audience you want to send to. (deprecated: use segment_id)
            from (NotRequired[str]): The sender email address
            subject (NotRequired[str]): Email subject.
            reply_to (NotRequired[Union[List[str], str]]): Reply-to email address(es).
            html (NotRequired[str]): The HTML version of the message.
            text (NotRequired[str]): The text version of the message.
            name (NotRequired[str]): The friendly name of the broadcast. Only used for internal reference.
            preview_text (NotRequired[str]): The preview text of the email.
            topic_id (NotRequired[Union[str, None]]): The topic ID that the broadcast will be scoped to.
        """

        broadcast_id: str
        """
        The ID of the broadcast you want to update.
        """
        segment_id: NotRequired[str]
        """
        The ID of the segment you want to send to.
        """
        audience_id: NotRequired[str]
        """
        The ID of the audience you want to send to.

        .. deprecated::
            Use segment_id instead.
        """
        subject: NotRequired[str]
        """
        Email subject.
        """
        reply_to: NotRequired[Union[List[str], str]]
        """
        Reply-to email address. For multiple addresses, send as an array of strings.
        """
        html: NotRequired[str]
        """
        The HTML version of the message.
        """
        text: NotRequired[str]
        """
        The text version of the message.
        """
        name: NotRequired[str]
        """
        The friendly name of the broadcast. Only used for internal reference.
        """
        preview_text: NotRequired[str]
        """
        The preview text of the email.
        """
        topic_id: NotRequired[Union[str, None]]
        """
        The topic ID that the broadcast will be scoped to.
        Set to None to remove the topic from the broadcast.
        """

    class SendParams(TypedDict):
        """SendParams is the class that wraps the parameters for the send method.

        Attributes:
            broadcast_id (str): The ID of the broadcast to send.
            scheduled_at (NotRequired[str]): Schedule email to be sent later.
            The date should be in natural language (e.g.: in 1 min) or ISO 8601 format (e.g: 2024-08-05T11:52:01.858Z).
        """

        broadcast_id: str
        """
        The ID of the broadcast to send.
        """
        scheduled_at: NotRequired[str]
        """
        Schedule email to be sent later.
        The date should be in natural language (e.g.: in 1 min) or ISO 8601 format (e.g: 2024-08-05T11:52:01.858Z).
        """

    class CreateResponse(BaseResponse):
        """
        CreateResponse is the class that wraps the response of the create method.

        Attributes:
            id (str): id of the created broadcast
        """

        id: str
        """
        id of the created broadcast
        """

    class UpdateResponse(BaseResponse):
        """
        UpdateResponse is the class that wraps the response of the update method.

        Attributes:
            id (str): id of the updated broadcast
        """

        id: str
        """
        id of the updated broadcast
        """

    class SendResponse(CreateResponse):
        """
        SendResponse is the class that wraps the response of the send method.

        Attributes:
            id (str): id of the created broadcast
        """

    class ListParams(TypedDict):
        limit: NotRequired[int]
        """
        Number of broadcasts to retrieve. Maximum is 100, and minimum is 1.
        """
        after: NotRequired[str]
        """
        The ID after which we'll retrieve more broadcasts (for pagination).
        This ID will not be included in the returned list.
        Cannot be used with the before parameter.
        """
        before: NotRequired[str]
        """
        The ID before which we'll retrieve more broadcasts (for pagination).
        This ID will not be included in the returned list.
        Cannot be used with the after parameter.
        """

    class ListResponse(BaseResponse):
        """
        ListResponse is the class that wraps the response of the list method with pagination metadata.

        Attributes:
            object (str): object type, always "list"
            data (List[Broadcast]): A list of broadcast objects
            has_more (bool): Whether there are more results available
        """

        object: str
        """
        object type, always "list"
        """
        data: List[Broadcast]
        """
        A list of broadcast objects
        """
        has_more: bool
        """
        Whether there are more results available for pagination
        """

    class RecipientsParams(TypedDict):
        """RecipientsParams is the class that wraps the parameters for the recipients method.

        Attributes:
            type (BroadcastRecipientEventType): The recipient event type to filter by.
            email (NotRequired[str]): Filter recipients by email address (substring match).
            bounce_type (NotRequired[BroadcastRecipientBounceType]): Filter bounced recipients
                by bounce type. Only valid when type is "bounced".
            limit (NotRequired[int]): Number of recipients to retrieve. Maximum is 100, and minimum is 1.
            after (NotRequired[str]): The ID after which we'll retrieve more recipients (for pagination).
            before (NotRequired[str]): The ID before which we'll retrieve more recipients (for pagination).
        """

        type: BroadcastRecipientEventType
        """
        The recipient event type to filter by.
        """
        email: NotRequired[str]
        """
        Filter recipients by email address (substring match).
        """
        bounce_type: NotRequired[BroadcastRecipientBounceType]
        """
        Filter bounced recipients by bounce type.
        Only valid when type is "bounced".
        """
        limit: NotRequired[int]
        """
        Number of recipients to retrieve. Maximum is 100, and minimum is 1.
        """
        after: NotRequired[str]
        """
        The ID after which we'll retrieve more recipients (for pagination).
        This ID will not be included in the returned list.
        Cannot be used with the before parameter.
        """
        before: NotRequired[str]
        """
        The ID before which we'll retrieve more recipients (for pagination).
        This ID will not be included in the returned list.
        Cannot be used with the after parameter.
        """

    class RecipientsResponse(BaseResponse):
        """
        RecipientsResponse is the class that wraps the response of the recipients method with pagination metadata.

        Attributes:
            object (str): object type, always "list"
            data (List[BroadcastRecipient]): A list of broadcast recipient objects
            has_more (bool): Whether there are more results available
        """

        object: str
        """
        object type, always "list"
        """
        data: List[BroadcastRecipient]
        """
        A list of broadcast recipient objects
        """
        has_more: bool
        """
        Whether there are more results available for pagination
        """

    class ListClickedLinksParams(TypedDict):
        limit: NotRequired[int]
        """
        Number of clicked links to retrieve. Maximum is 100, and minimum is 1.
        """
        after: NotRequired[str]
        """
        The cursor after which we'll retrieve more clicked links (for pagination).
        This cursor will not be included in the returned list.
        Cannot be used with the before parameter.
        """
        before: NotRequired[str]
        """
        The cursor before which we'll retrieve more clicked links (for pagination).
        This cursor will not be included in the returned list.
        Cannot be used with the after parameter.
        """

    class ListClickedLinksResponse(BaseResponse):
        """
        ListClickedLinksResponse is the class that wraps the response of the clicked_links method with pagination metadata.

        Attributes:
            object (str): object type, always "list"
            data (List[ClickedLink]): A list of clicked link objects
            has_more (bool): Whether there are more results available
        """

        object: str
        """
        object type, always "list"
        """
        data: List[ClickedLink]
        """
        A list of clicked link objects
        """
        has_more: bool
        """
        Whether there are more results available for pagination
        """

    class CancelResponse(BaseResponse):
        """
        CancelResponse is the class that wraps the response of the cancel method.

        Attributes:
            object (str): object type: "broadcast"
            id (str): id of the canceled broadcast
        """

        object: str
        """
        object type: "broadcast"
        """
        id: str
        """
        id of the canceled broadcast
        """

    class DuplicateResponse(BaseResponse):
        """
        DuplicateResponse is the class that wraps the response of the duplicate method.

        Attributes:
            object (str): object type: "broadcast"
            id (str): id of the duplicated broadcast
        """

        object: str
        """
        object type: "broadcast"
        """
        id: str
        """
        id of the duplicated broadcast
        """

    class RemoveResponse(BaseResponse):
        """
        RemoveResponse is the class that wraps the response of the remove method.

        Attributes:
            object (str): object type: "broadcast"
            id (str): id of the removed broadcast
            deleted (bool): True if the broadcast was deleted
        """

        object: str
        """
        object type: "broadcast"
        """
        id: str
        """
        id of the removed broadcast
        """
        deleted: bool
        """
        True if the broadcast was deleted
        """

    @classmethod
    def create(cls, params: CreateParams) -> CreateResponse:
        """
        Create a broadcast.
        see more: https://resend.com/docs/api-reference/broadcasts/create-broadcast

        Args:
            params (CreateParams): The broadcast creation parameters

        Returns:
            CreateResponse: The new broadcast object response
        """

        path = "/broadcasts"
        resp = request.Request[Broadcasts.CreateResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="post"
        ).perform_with_content()
        return resp

    @classmethod
    def update(cls, params: UpdateParams) -> UpdateResponse:
        """
        Update a broadcast.
        see more: https://resend.com/docs/api-reference/broadcasts/update-broadcast

        Args:
            params (UpdateParams): The broadcast update parameters

        Returns:
            UpdateResponse: The updated broadcast object response
        """

        path = f"/broadcasts/{params['broadcast_id']}"
        resp = request.Request[Broadcasts.UpdateResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="patch"
        ).perform_with_content()
        return resp

    @classmethod
    def send(cls, params: SendParams) -> SendResponse:
        """
        Sends a broadcast.
        see more: https://resend.com/docs/api-reference/broadcasts/send-broadcast

        Args:
            params (CreateParams): The broadcast creation parameters

        Returns:
            SendResponse: The new broadcast object response
        """

        path = f"/broadcasts/{params['broadcast_id']}/send"
        resp = request.Request[Broadcasts.SendResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="post"
        ).perform_with_content()
        return resp

    @classmethod
    def list(cls, params: Optional[ListParams] = None) -> ListResponse:
        """
        Retrieve a list of broadcasts.
        see more: https://resend.com/docs/api-reference/broadcasts/list-broadcasts

        Args:
            params (Optional[ListParams]): Optional pagination parameters
                - limit: Number of broadcasts to retrieve (max 100, min 1).
                  If not provided, all broadcasts will be returned without pagination.
                - after: ID after which to retrieve more broadcasts
                - before: ID before which to retrieve more broadcasts

        Returns:
            ListResponse: A list of broadcast objects

        .. deprecated::
            Calling without `limit` is deprecated. From March 9, 2027 the API
            requires `limit`. Pass `limit`, or use Broadcasts.list_all().
        """
        warn_list_without_limit(
            "resend.Broadcasts.list", "resend.Broadcasts.list_all", params
        )
        base_path = "/broadcasts"
        query_params = cast(Dict[Any, Any], params) if params else None
        path = PaginationHelper.build_paginated_path(base_path, query_params)
        resp = request.Request[Broadcasts.ListResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    def list_all(cls, params: Optional[ListAllParams] = None) -> Iterator[Broadcast]:
        """
        Iterate over every broadcast, fetching pages lazily.
        see more: https://resend.com/docs/api-reference/pagination

        Args:
            params (Optional[ListAllParams]): Optional parameters
                - limit: Page size (max 100, min 1). Defaults to 100.

        Returns:
            Iterator[Broadcast]: An iterator over all broadcast objects
        """
        return iterate_pages(cls.list, params)

    @classmethod
    def get(cls, id: str) -> Broadcast:
        """
        Retrieve a single broadcast.
        see more: https://resend.com/docs/api-reference/broadcasts/get-broadcast

        Args:
            id (str): The broadcast ID

        Returns:
            Broadcast: The broadcast object
        """
        path = f"/broadcasts/{id}"
        resp = request.Request[Broadcast](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    def recipients(cls, id: str, params: RecipientsParams) -> RecipientsResponse:
        """
        Retrieve a broadcast's recipients for a given event type.
        see more: https://resend.com/docs/api-reference/broadcasts/list-broadcast-recipients

        Args:
            id (str): The broadcast ID
            params (RecipientsParams): The recipients filter and pagination parameters

        Returns:
            RecipientsResponse: A list of broadcast recipient objects
        """
        base_path = f"/broadcasts/{id}/recipients"
        path = PaginationHelper.build_paginated_path(
            base_path, cast(Dict[Any, Any], params)
        )
        resp = request.Request[Broadcasts.RecipientsResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    def clicked_links(
        cls, id: str, params: Optional[ListClickedLinksParams] = None
    ) -> ListClickedLinksResponse:
        """
        Retrieve a broadcast's clicked links.
        see more: https://resend.com/docs/api-reference/broadcasts/list-broadcast-clicked-links

        Args:
            id (str): The broadcast ID
            params (Optional[ListClickedLinksParams]): Optional pagination parameters
                - limit: Number of clicked links to retrieve (max 100, min 1).
                  If not provided, all clicked links will be returned without pagination.
                - after: cursor after which to retrieve more clicked links
                - before: cursor before which to retrieve more clicked links

        Returns:
            ListClickedLinksResponse: A list of clicked link objects
        """
        base_path = f"/broadcasts/{id}/clicked-links"
        query_params = cast(Dict[Any, Any], params) if params else None
        path = PaginationHelper.build_paginated_path(base_path, query_params)
        resp = request.Request[Broadcasts.ListClickedLinksResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    def cancel(cls, id: str) -> CancelResponse:
        """
        Cancel a queued or scheduled broadcast.
        see more: https://resend.com/docs/api-reference/broadcasts/cancel-broadcast

        Args:
            id (str): The broadcast ID

        Returns:
            CancelResponse: The cancel response object
        """
        path = f"/broadcasts/{id}/cancel"
        resp = request.Request[Broadcasts.CancelResponse](
            path=path, params={}, verb="post"
        ).perform_with_content()
        return resp

    @classmethod
    def duplicate(cls, id: str) -> DuplicateResponse:
        """
        Duplicate a broadcast.
        see more: https://resend.com/docs/api-reference/broadcasts/duplicate-broadcast

        Creates a new draft with the same content as the source, named after it with " (copy)" appended.

        Args:
            id (str): The broadcast ID

        Returns:
            DuplicateResponse: The duplicate response object
        """
        path = f"/broadcasts/{id}/duplicate"
        resp = request.Request[Broadcasts.DuplicateResponse](
            path=path, params={}, verb="post"
        ).perform_with_content()
        return resp

    @classmethod
    def remove(cls, id: str) -> RemoveResponse:
        """
        Delete a single broadcast.
        see more: https://resend.com/docs/api-reference/broadcasts/delete-broadcasts

        Args:
            id (str): The broadcast ID

        Returns:
            RemoveResponse: The remove response object
        """
        path = f"/broadcasts/{id}"
        resp = request.Request[Broadcasts.RemoveResponse](
            path=path, params={}, verb="delete"
        ).perform_with_content()
        return resp

    @classmethod
    async def create_async(cls, params: CreateParams) -> CreateResponse:
        """
        Create a broadcast (async).
        see more: https://resend.com/docs/api-reference/broadcasts/create-broadcast

        Args:
            params (CreateParams): The broadcast creation parameters

        Returns:
            CreateResponse: The new broadcast object response
        """
        path = "/broadcasts"
        resp = await AsyncRequest[Broadcasts.CreateResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="post"
        ).perform_with_content()
        return resp

    @classmethod
    async def update_async(cls, params: UpdateParams) -> UpdateResponse:
        """
        Update a broadcast (async).
        see more: https://resend.com/docs/api-reference/broadcasts/update-broadcast

        Args:
            params (UpdateParams): The broadcast update parameters

        Returns:
            UpdateResponse: The updated broadcast object response
        """
        path = f"/broadcasts/{params['broadcast_id']}"
        resp = await AsyncRequest[Broadcasts.UpdateResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="patch"
        ).perform_with_content()
        return resp

    @classmethod
    async def send_async(cls, params: SendParams) -> SendResponse:
        """
        Sends a broadcast (async).
        see more: https://resend.com/docs/api-reference/broadcasts/send-broadcast

        Args:
            params (SendParams): The broadcast send parameters

        Returns:
            SendResponse: The new broadcast object response
        """
        path = f"/broadcasts/{params['broadcast_id']}/send"
        resp = await AsyncRequest[Broadcasts.SendResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="post"
        ).perform_with_content()
        return resp

    @classmethod
    async def list_async(cls, params: Optional[ListParams] = None) -> ListResponse:
        """
        Retrieve a list of broadcasts (async).
        see more: https://resend.com/docs/api-reference/broadcasts/list-broadcasts

        Args:
            params (Optional[ListParams]): Optional pagination parameters

        Returns:
            ListResponse: A list of broadcast objects

        .. deprecated::
            Calling without `limit` is deprecated. From March 9, 2027 the API
            requires `limit`. Pass `limit`, or use Broadcasts.list_all_async().
        """
        warn_list_without_limit(
            "resend.Broadcasts.list_async", "resend.Broadcasts.list_all_async", params
        )
        base_path = "/broadcasts"
        query_params = cast(Dict[Any, Any], params) if params else None
        path = PaginationHelper.build_paginated_path(base_path, query_params)
        resp = await AsyncRequest[Broadcasts.ListResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    def list_all_async(
        cls, params: Optional[ListAllParams] = None
    ) -> AsyncIterator[Broadcast]:
        """
        Iterate over every broadcast, fetching pages lazily (async).
        Use with `async for`.
        see more: https://resend.com/docs/api-reference/pagination

        Args:
            params (Optional[ListAllParams]): Optional parameters
                - limit: Page size (max 100, min 1). Defaults to 100.

        Returns:
            AsyncIterator[Broadcast]: An async iterator over all broadcast objects
        """
        return iterate_pages_async(cls.list_async, params)

    @classmethod
    async def get_async(cls, id: str) -> Broadcast:
        """
        Retrieve a single broadcast (async).
        see more: https://resend.com/docs/api-reference/broadcasts/get-broadcast

        Args:
            id (str): The broadcast ID

        Returns:
            Broadcast: The broadcast object
        """
        path = f"/broadcasts/{id}"
        resp = await AsyncRequest[Broadcast](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    async def recipients_async(
        cls, id: str, params: RecipientsParams
    ) -> RecipientsResponse:
        """
        Retrieve a broadcast's recipients for a given event type (async).
        see more: https://resend.com/docs/api-reference/broadcasts/list-broadcast-recipients

        Args:
            id (str): The broadcast ID
            params (RecipientsParams): The recipients filter and pagination parameters

        Returns:
            RecipientsResponse: A list of broadcast recipient objects
        """
        base_path = f"/broadcasts/{id}/recipients"
        path = PaginationHelper.build_paginated_path(
            base_path, cast(Dict[Any, Any], params)
        )
        resp = await AsyncRequest[Broadcasts.RecipientsResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    async def clicked_links_async(
        cls, id: str, params: Optional[ListClickedLinksParams] = None
    ) -> ListClickedLinksResponse:
        """
        Retrieve a broadcast's clicked links (async).
        see more: https://resend.com/docs/api-reference/broadcasts/list-broadcast-clicked-links

        Args:
            id (str): The broadcast ID
            params (Optional[ListClickedLinksParams]): Optional pagination parameters

        Returns:
            ListClickedLinksResponse: A list of clicked link objects
        """
        base_path = f"/broadcasts/{id}/clicked-links"
        query_params = cast(Dict[Any, Any], params) if params else None
        path = PaginationHelper.build_paginated_path(base_path, query_params)
        resp = await AsyncRequest[Broadcasts.ListClickedLinksResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    async def cancel_async(cls, id: str) -> CancelResponse:
        """
        Cancel a queued or scheduled broadcast (async).
        see more: https://resend.com/docs/api-reference/broadcasts/cancel-broadcast

        Args:
            id (str): The broadcast ID

        Returns:
            CancelResponse: The cancel response object
        """
        path = f"/broadcasts/{id}/cancel"
        resp = await AsyncRequest[Broadcasts.CancelResponse](
            path=path, params={}, verb="post"
        ).perform_with_content()
        return resp

    @classmethod
    async def duplicate_async(cls, id: str) -> DuplicateResponse:
        """
        Duplicate a broadcast (async).
        see more: https://resend.com/docs/api-reference/broadcasts/duplicate-broadcast

        Creates a new draft with the same content as the source, named after it with " (copy)" appended.

        Args:
            id (str): The broadcast ID

        Returns:
            DuplicateResponse: The duplicate response object
        """
        path = f"/broadcasts/{id}/duplicate"
        resp = await AsyncRequest[Broadcasts.DuplicateResponse](
            path=path, params={}, verb="post"
        ).perform_with_content()
        return resp

    @classmethod
    async def remove_async(cls, id: str) -> RemoveResponse:
        """
        Delete a single broadcast (async).
        see more: https://resend.com/docs/api-reference/broadcasts/delete-broadcasts

        Args:
            id (str): The broadcast ID

        Returns:
            RemoveResponse: The remove response object
        """
        path = f"/broadcasts/{id}"
        resp = await AsyncRequest[Broadcasts.RemoveResponse](
            path=path, params={}, verb="delete"
        ).perform_with_content()
        return resp
