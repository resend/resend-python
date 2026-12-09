from typing import Any, AsyncIterator, Dict, Iterator, List, Optional, cast

from typing_extensions import NotRequired, TypedDict

from resend import request
from resend._base_response import BaseResponse
from resend.pagination_helper import (ListAllParams, PaginationHelper,
                                      iterate_pages, iterate_pages_async,
                                      warn_list_without_limit)

from ._segment import Segment

# Async imports (optional - only available with pip install resend[async])
try:
    from resend.async_request import AsyncRequest
except ImportError:
    pass


class Segments:

    class RemoveSegmentResponse(BaseResponse):
        """
        RemoveSegmentResponse is the type that wraps the response of the segment that was removed

        Attributes:
            object (str): The object type, "audience"
            id (str): The ID of the removed segment
            deleted (bool): Whether the segment was deleted
        """

        object: str
        """
        The object type, "audience"
        """
        id: str
        """
        The ID of the removed segment
        """
        deleted: bool
        """
        Whether the segment was deleted
        """

    class ListParams(TypedDict):
        limit: NotRequired[int]
        """
        Number of segments to retrieve. Maximum is 100, and minimum is 1.
        """
        after: NotRequired[str]
        """
        The ID after which we'll retrieve more segments (for pagination).
        This ID will not be included in the returned list.
        Cannot be used with the before parameter.
        """
        before: NotRequired[str]
        """
        The ID before which we'll retrieve more segments (for pagination).
        This ID will not be included in the returned list.
        Cannot be used with the after parameter.
        """

    class ListResponse(BaseResponse):
        """
        ListResponse type that wraps a list of segment objects with pagination metadata

        Attributes:
            object (str): The object type, always "list"
            data (List[Segment]): A list of segment objects
            has_more (bool): Whether there are more results available
        """

        object: str
        """
        The object type, always "list"
        """
        data: List[Segment]
        """
        A list of segment objects
        """
        has_more: bool
        """
        Whether there are more results available for pagination
        """

    class CreateSegmentResponse(BaseResponse):
        """
        CreateSegmentResponse is the type that wraps the response of the segment that was created

        Attributes:
            object (str): The object type, "audience"
            id (str): The ID of the created segment
            name (str): The name of the created segment
        """

        object: str
        """
        The object type, "audience"
        """
        id: str
        """
        The ID of the created segment
        """
        name: str
        """
        The name of the created segment
        """

    class CreateParams(TypedDict):
        name: str
        """
        The name of the segment.
        """

    class UpdateSegmentResponse(BaseResponse):
        """
        UpdateSegmentResponse is the type that wraps the response of the segment that was updated

        Attributes:
            object (str): The object type, "segment"
            id (str): The ID of the updated segment
        """

        object: str
        """
        The object type, "segment"
        """
        id: str
        """
        The ID of the updated segment
        """

    class UpdateParams(TypedDict):
        name: str
        """
        The new name of the segment.
        """

    @classmethod
    def create(cls, params: CreateParams) -> CreateSegmentResponse:
        """
        Create a segment.
        see more: https://resend.com/docs/api-reference/segments/create-segment

        Args:
            params (CreateParams): The segment creation parameters

        Returns:
            CreateSegmentResponse: The created segment response
        """

        path = "/segments"
        resp = request.Request[Segments.CreateSegmentResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="post"
        ).perform_with_content()
        return resp

    @classmethod
    def list(cls, params: Optional[ListParams] = None) -> ListResponse:
        """
        Retrieve a list of segments.
        see more: https://resend.com/docs/api-reference/segments/list-segments

        Args:
            params (Optional[ListParams]): Optional pagination parameters
                - limit: Number of segments to retrieve (max 100, min 1).
                  If not provided, all segments will be returned without pagination.
                - after: ID after which to retrieve more segments
                - before: ID before which to retrieve more segments

        Returns:
            ListResponse: A list of segment objects

        .. deprecated::
            Calling without `limit` is deprecated. From March 9, 2027 the API
            requires `limit`. Pass `limit`, or use Segments.list_all().
        """
        warn_list_without_limit(
            "resend.Segments.list", "resend.Segments.list_all", params
        )
        base_path = "/segments"
        query_params = cast(Dict[Any, Any], params) if params else None
        path = PaginationHelper.build_paginated_path(base_path, query_params)
        resp = request.Request[Segments.ListResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    def list_all(cls, params: Optional[ListAllParams] = None) -> Iterator[Segment]:
        """
        Iterate over every segment, fetching pages lazily.
        see more: https://resend.com/docs/api-reference/pagination

        Args:
            params (Optional[ListAllParams]): Optional parameters
                - limit: Page size (max 100, min 1). Defaults to 100.

        Returns:
            Iterator[Segment]: An iterator over all segment objects
        """
        return iterate_pages(cls.list, params)

    @classmethod
    def get(cls, id: str) -> Segment:
        """
        Retrieve a single segment.
        see more: https://resend.com/docs/api-reference/segments/get-segment

        Args:
            id (str): The segment ID

        Returns:
            Segment: The segment object
        """
        path = f"/segments/{id}"
        resp = request.Request[Segment](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    def update(cls, id: str, params: UpdateParams) -> UpdateSegmentResponse:
        """
        Update an existing segment's name.
        see more: https://resend.com/docs/api-reference/segments/update-segment

        Args:
            id (str): The segment ID
            params (UpdateParams): The segment update parameters
                - name: The new name of the segment

        Returns:
            UpdateSegmentResponse: The updated segment response
        """
        path = f"/segments/{id}"
        resp = request.Request[Segments.UpdateSegmentResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="patch"
        ).perform_with_content()
        return resp

    @classmethod
    def remove(cls, id: str) -> RemoveSegmentResponse:
        """
        Delete a single segment.
        see more: https://resend.com/docs/api-reference/segments/delete-segment

        Args:
            id (str): The segment ID

        Returns:
            RemoveSegmentResponse: The removed segment response
        """
        path = f"/segments/{id}"
        resp = request.Request[Segments.RemoveSegmentResponse](
            path=path, params={}, verb="delete"
        ).perform_with_content()
        return resp

    @classmethod
    async def create_async(cls, params: CreateParams) -> CreateSegmentResponse:
        """
        Create a segment (async).
        see more: https://resend.com/docs/api-reference/segments/create-segment

        Args:
            params (CreateParams): The segment creation parameters

        Returns:
            CreateSegmentResponse: The created segment response
        """
        path = "/segments"
        resp = await AsyncRequest[Segments.CreateSegmentResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="post"
        ).perform_with_content()
        return resp

    @classmethod
    async def list_async(cls, params: Optional[ListParams] = None) -> ListResponse:
        """
        Retrieve a list of segments (async).
        see more: https://resend.com/docs/api-reference/segments/list-segments

        Args:
            params (Optional[ListParams]): Optional pagination parameters

        Returns:
            ListResponse: A list of segment objects

        .. deprecated::
            Calling without `limit` is deprecated. From March 9, 2027 the API
            requires `limit`. Pass `limit`, or use Segments.list_all_async().
        """
        warn_list_without_limit(
            "resend.Segments.list_async", "resend.Segments.list_all_async", params
        )
        base_path = "/segments"
        query_params = cast(Dict[Any, Any], params) if params else None
        path = PaginationHelper.build_paginated_path(base_path, query_params)
        resp = await AsyncRequest[Segments.ListResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    def list_all_async(
        cls, params: Optional[ListAllParams] = None
    ) -> AsyncIterator[Segment]:
        """
        Iterate over every segment, fetching pages lazily (async).
        Use with `async for`.
        see more: https://resend.com/docs/api-reference/pagination

        Args:
            params (Optional[ListAllParams]): Optional parameters
                - limit: Page size (max 100, min 1). Defaults to 100.

        Returns:
            AsyncIterator[Segment]: An async iterator over all segment objects
        """
        return iterate_pages_async(cls.list_async, params)

    @classmethod
    async def get_async(cls, id: str) -> Segment:
        """
        Retrieve a single segment (async).
        see more: https://resend.com/docs/api-reference/segments/get-segment

        Args:
            id (str): The segment ID

        Returns:
            Segment: The segment object
        """
        path = f"/segments/{id}"
        resp = await AsyncRequest[Segment](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    async def update_async(cls, id: str, params: UpdateParams) -> UpdateSegmentResponse:
        """
        Update an existing segment's name (async).
        see more: https://resend.com/docs/api-reference/segments/update-segment

        Args:
            id (str): The segment ID
            params (UpdateParams): The segment update parameters
                - name: The new name of the segment

        Returns:
            UpdateSegmentResponse: The updated segment response
        """
        path = f"/segments/{id}"
        resp = await AsyncRequest[Segments.UpdateSegmentResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="patch"
        ).perform_with_content()
        return resp

    @classmethod
    async def remove_async(cls, id: str) -> RemoveSegmentResponse:
        """
        Delete a single segment (async).
        see more: https://resend.com/docs/api-reference/segments/delete-segment

        Args:
            id (str): The segment ID

        Returns:
            RemoveSegmentResponse: The removed segment response
        """
        path = f"/segments/{id}"
        resp = await AsyncRequest[Segments.RemoveSegmentResponse](
            path=path, params={}, verb="delete"
        ).perform_with_content()
        return resp
