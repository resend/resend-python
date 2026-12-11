import warnings
from typing import Any, Dict, Mapping, Optional, Set
from urllib.parse import urlencode

PAGINATION_DOCS_URL = "https://resend.com/docs/api-reference/pagination"

# Methods that already emitted the "list without limit" notice
_warned_list_without_limit: Set[str] = set()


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


def warn_list_without_limit(method: str, params: Optional[Mapping[str, Any]]) -> None:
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
        f"Pass `limit` and page with `after`. See {PAGINATION_DOCS_URL}",
        FutureWarning,
        stacklevel=3,
    )
    _warned_list_without_limit.add(method)

