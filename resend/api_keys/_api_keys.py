from typing import Any, AsyncIterator, Dict, Iterator, List, Optional, cast

from typing_extensions import NotRequired, TypedDict

from resend import request
from resend._base_response import BaseResponse
from resend.api_keys._api_key import ApiKey
from resend.pagination_helper import (ListAllParams, PaginationHelper,
                                      iterate_pages, iterate_pages_async,
                                      warn_list_without_limit)

# Async imports (optional - only available with pip install resend[async])
try:
    from resend.async_request import AsyncRequest
except ImportError:
    pass


class ApiKeys:

    class ListResponse(BaseResponse):
        """
        ListResponse type that wraps a list of API key objects with pagination metadata

        Attributes:
            object (str): The object type, always "list"
            data (List[ApiKey]): A list of API key objects
            has_more (bool): Whether there are more results available
        """

        object: str
        """
        The object type, always "list"
        """
        data: List[ApiKey]
        """
        A list of API key objects
        """
        has_more: bool
        """
        Whether there are more results available for pagination
        """

    class CreateApiKeyResponse(BaseResponse):
        """
        CreateApiKeyResponse is the type that wraps the response of the API key that was created

        Attributes:
            id (str): The ID of the created API key
            token (str): The token of the created API key
        """

        id: str
        """
        The ID of the created API key
        """
        token: str
        """
        The token of the created API key
        """

    class DeleteApiKeyResponse(BaseResponse):
        """
        DeleteApiKeyResponse is the type that wraps the deleted API key response.

        Attributes:
            object (str): The object type, always "api_key"
            id (str): The ID of the deleted API key
            deleted (bool): Whether the API key was deleted
        """

        object: str
        """
        The object type, always "api_key"
        """
        id: str
        """
        The ID of the deleted API key
        """
        deleted: bool
        """
        Whether the API key was deleted
        """

    class UpdateApiKeyResponse(BaseResponse):
        """
        UpdateApiKeyResponse is the type that wraps the response of the API key that was updated

        Attributes:
            object (str): The object type, always "api_key"
            id (str): The ID of the updated API key
        """

        object: str
        """
        The object type, always "api_key"
        """
        id: str
        """
        The ID of the updated API key
        """

    class ListParams(TypedDict):
        limit: NotRequired[int]
        """
        Number of API keys to retrieve. Maximum is 100, and minimum is 1.
        """
        after: NotRequired[str]
        """
        The ID after which we'll retrieve more API keys (for pagination).
        This ID will not be included in the returned list.
        Cannot be used with the before parameter.
        """
        before: NotRequired[str]
        """
        The ID before which we'll retrieve more API keys (for pagination).
        This ID will not be included in the returned list.
        Cannot be used with the after parameter.
        """

    class CreateParams(TypedDict):
        name: str
        """
        The API key name.
        """
        permission: NotRequired[str]
        """
        The API key can have full access to Resend's API or be only
        restricted to send emails. * full_access: Can create, delete, get,
        and update any resource. * sending_access: Can only send emails.
        """
        domain_id: NotRequired[str]
        """
        Restrict an API key to send emails only from a specific domain.
        This is only used when the permission is set to sending_access.
        """

    class UpdateParams(TypedDict):
        id: str
        """
        The API key ID.
        """
        name: str
        """
        The API key name.
        """

    @classmethod
    def create(cls, params: CreateParams) -> CreateApiKeyResponse:
        """
        Add a new API key to authenticate communications with Resend.
        see more: https://resend.com/docs/api-reference/api-keys/create-api-key

        Args:
            params (CreateParams): The API key creation parameters

        Returns:
            CreateApiKeyResponse: The created API key response with id and token
        """
        path = "/api-keys"
        resp = request.Request[ApiKeys.CreateApiKeyResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="post"
        ).perform_with_content()
        return resp

    @classmethod
    def update(cls, params: UpdateParams) -> UpdateApiKeyResponse:
        """
        Update an existing API key's name.
        see more: https://resend.com/docs/api-reference/api-keys/update-api-key

        Args:
            params (UpdateParams): The API key update parameters
                - id: The API key ID
                - name: The new API key name

        Returns:
            UpdateApiKeyResponse: The updated API key response with id
        """
        api_key_id = params["id"]
        path = f"/api-keys/{api_key_id}"
        resp = request.Request[ApiKeys.UpdateApiKeyResponse](
            path=path, params={"name": params["name"]}, verb="patch"
        ).perform_with_content()
        return resp

    @classmethod
    def list(cls, params: Optional[ListParams] = None) -> ListResponse:
        """
        Retrieve a list of API keys for the authenticated user.
        see more: https://resend.com/docs/api-reference/api-keys/list-api-keys

        Args:
            params (Optional[ListParams]): Optional pagination parameters
                - limit: Number of API keys to retrieve (max 100, min 1)
                - after: ID after which to retrieve more API keys
                - before: ID before which to retrieve more API keys

        Returns:
            ListResponse: A list of API key objects

        .. deprecated::
            Calling without `limit` is deprecated. From March 9, 2027 the API
            requires `limit`. Pass `limit`, or use ApiKeys.list_all().
        """
        warn_list_without_limit(
            "resend.ApiKeys.list", "resend.ApiKeys.list_all", params
        )
        base_path = "/api-keys"
        query_params = cast(Dict[Any, Any], params) if params else None
        path = PaginationHelper.build_paginated_path(base_path, query_params)
        resp = request.Request[ApiKeys.ListResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    def list_all(cls, params: Optional[ListAllParams] = None) -> Iterator[ApiKey]:
        """
        Iterate over every API key, fetching pages lazily.
        see more: https://resend.com/docs/api-reference/pagination

        Args:
            params (Optional[ListAllParams]): Optional parameters
                - limit: Page size (max 100, min 1). Defaults to 100.

        Returns:
            Iterator[ApiKey]: An iterator over all API key objects
        """
        return iterate_pages(cls.list, params)

    @classmethod
    def remove(cls, api_key_id: str) -> DeleteApiKeyResponse:
        """
        Remove an existing API key.
        see more: https://resend.com/docs/api-reference/api-keys/delete-api-key

        Args:
            api_key_id (str): The ID of the API key to remove

        Returns:
            DeleteApiKeyResponse: The deleted API key response
        """
        path = f"/api-keys/{api_key_id}"
        resp = request.Request[ApiKeys.DeleteApiKeyResponse](
            path=path, params={}, verb="delete"
        ).perform_with_content()
        return resp

    @classmethod
    async def create_async(cls, params: CreateParams) -> CreateApiKeyResponse:
        """
        Add a new API key to authenticate communications with Resend (async).
        see more: https://resend.com/docs/api-reference/api-keys/create-api-key

        Args:
            params (CreateParams): The API key creation parameters

        Returns:
            CreateApiKeyResponse: The created API key response with id and token
        """
        path = "/api-keys"
        resp = await AsyncRequest[ApiKeys.CreateApiKeyResponse](
            path=path, params=cast(Dict[Any, Any], params), verb="post"
        ).perform_with_content()
        return resp

    @classmethod
    async def update_async(cls, params: UpdateParams) -> UpdateApiKeyResponse:
        """
        Update an existing API key's name (async).
        see more: https://resend.com/docs/api-reference/api-keys/update-api-key

        Args:
            params (UpdateParams): The API key update parameters
                - id: The API key ID
                - name: The new API key name

        Returns:
            UpdateApiKeyResponse: The updated API key response with id
        """
        api_key_id = params["id"]
        path = f"/api-keys/{api_key_id}"
        resp = await AsyncRequest[ApiKeys.UpdateApiKeyResponse](
            path=path, params={"name": params["name"]}, verb="patch"
        ).perform_with_content()
        return resp

    @classmethod
    async def list_async(cls, params: Optional[ListParams] = None) -> ListResponse:
        """
        Retrieve a list of API keys for the authenticated user (async).
        see more: https://resend.com/docs/api-reference/api-keys/list-api-keys

        Args:
            params (Optional[ListParams]): Optional pagination parameters

        Returns:
            ListResponse: A list of API key objects

        .. deprecated::
            Calling without `limit` is deprecated. From March 9, 2027 the API
            requires `limit`. Pass `limit`, or use ApiKeys.list_all_async().
        """
        warn_list_without_limit(
            "resend.ApiKeys.list_async", "resend.ApiKeys.list_all_async", params
        )
        base_path = "/api-keys"
        query_params = cast(Dict[Any, Any], params) if params else None
        path = PaginationHelper.build_paginated_path(base_path, query_params)
        resp = await AsyncRequest[ApiKeys.ListResponse](
            path=path, params={}, verb="get"
        ).perform_with_content()
        return resp

    @classmethod
    def list_all_async(
        cls, params: Optional[ListAllParams] = None
    ) -> AsyncIterator[ApiKey]:
        """
        Iterate over every API key, fetching pages lazily (async).
        Use with `async for`.
        see more: https://resend.com/docs/api-reference/pagination

        Args:
            params (Optional[ListAllParams]): Optional parameters
                - limit: Page size (max 100, min 1). Defaults to 100.

        Returns:
            AsyncIterator[ApiKey]: An async iterator over all API key objects
        """
        return iterate_pages_async(cls.list_async, params)

    @classmethod
    async def remove_async(cls, api_key_id: str) -> DeleteApiKeyResponse:
        """
        Remove an existing API key (async).
        see more: https://resend.com/docs/api-reference/api-keys/delete-api-key

        Args:
            api_key_id (str): The ID of the API key to remove

        Returns:
            DeleteApiKeyResponse: The deleted API key response
        """
        path = f"/api-keys/{api_key_id}"
        resp = await AsyncRequest[ApiKeys.DeleteApiKeyResponse](
            path=path, params={}, verb="delete"
        ).perform_with_content()
        return resp
