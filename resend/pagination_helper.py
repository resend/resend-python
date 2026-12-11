import warnings
from typing import (Any, AsyncIterator, Awaitable, Callable, Dict, Iterator,
                    Mapping, Optional, Set)
from urllib.parse import urlencode

from typing_extensions import NotRequired, TypedDict

PAGINATION_DOCS_URL = "https://resend.com/docs/api-reference/pagination"
DEFAULT_LIST_ALL_LIMIT = 100

# Methods that already emitted the "list without limit" notice
_warned_list_without_limit: Set[str] = set()


class ListAllParams(TypedDict):
    limit: NotRequired[int]
    """
    Page size used while iterating (max 100, min 1). Defaults to 100.
    """


class PaginationHelper:
    """Helper class for building paginated URLs with query parameters."""

    @staticmethod
    def build_paginated_path(path: str, params: Optional[Dict[str, Any]] = None) -> str:
        """
        Build a path with query parameters for pagination.

        Args:
            path: The base API path (e.g., "/api-keys")
            params: Optional dictionary of query parameters

        Returns:
            The path with query parameters appended if any valid params exist
        """
        if not params:
            return path

        # Filter out None values
        query_params = {k: v for k, v in params.items() if v is not None}

        if not query_params:
            return path

        # Build the query string
        query_string = urlencode(query_params)

        # Append to path with proper separator
        separator = "&" if "?" in path else "?"
        return f"{path}{separator}{query_string}"


def warn_list_without_limit(
    method: str, auto_pager: str, params: Optional[Mapping[str, Any]]
) -> None:
    """
    Emit a FutureWarning (once per process per method) when a list endpoint
    whose no-`limit` behavior changes on March 9, 2027 is called without it.
    """
    if params and params.get("limit") is not None:
        return
    if method in _warned_list_without_limit:
        return
    warnings.warn(
        f"From March 9, 2027, calling {method}() without `limit` returns only "
        "the first 100 items (check `has_more`) instead of every item. "
        f"Pass `limit` and page with `after`, or use {auto_pager}() to fetch "
        f"every item. See {PAGINATION_DOCS_URL}",
        FutureWarning,
        stacklevel=3,
    )
    _warned_list_without_limit.add(method)


def _page_params(
    params: Optional[Mapping[str, Any]], after: Optional[str]
) -> Dict[str, Any]:
    query = {k: v for k, v in (params or {}).items() if k not in ("after", "before")}
    if query.get("limit") is None:
        query["limit"] = DEFAULT_LIST_ALL_LIMIT
    if after is not None:
        query["after"] = after
    return query


def iterate_pages(
    fetch: Callable[[Any], Mapping[str, Any]],
    params: Optional[Mapping[str, Any]] = None,
) -> Iterator[Any]:
    """
    Lazily yield every item of a cursor-paginated list endpoint.

    Calls `fetch` with `limit` (the caller's, or 100) and `after` set to the
    id of the last item of the previous page, until `has_more` is false.
    """
    after: Optional[str] = None
    while True:
        page = fetch(_page_params(params, after))
        data = page.get("data") or []
        yield from data
        if not page.get("has_more") or not data:
            return
        after = data[-1]["id"]


async def iterate_pages_async(
    fetch: Callable[[Any], Awaitable[Mapping[str, Any]]],
    params: Optional[Mapping[str, Any]] = None,
) -> AsyncIterator[Any]:
    """
    Async variant of `iterate_pages`.
    """
    after: Optional[str] = None
    while True:
        page = await fetch(_page_params(params, after))
        data = page.get("data") or []
        for item in data:
            yield item
        if not page.get("has_more") or not data:
            return
        after = data[-1]["id"]
