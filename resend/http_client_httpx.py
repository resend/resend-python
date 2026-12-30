import sys
from typing import (TYPE_CHECKING, Any, Awaitable, Dict, List, Mapping,
                    Optional, Protocol, Tuple, Type, Union)

from resend.http_client_async import AsyncHTTPClient

if TYPE_CHECKING:
    import httpx
else:
    try:
        import httpx
    except ModuleNotFoundError as error:
        if error.name != "httpx":
            raise
        import httpx2 as httpx


class _AsyncClient(Protocol):
    def request(self, *args: Any, **kwargs: Any) -> Awaitable[Any]: ...


def _request_errors() -> Tuple[Type[Exception], ...]:
    # A caller-owned client can come from the library this module did not import.
    libraries = (sys.modules.get("httpx"), sys.modules.get("httpx2"))
    return tuple(library.RequestError for library in libraries if library)


class HTTPXClient(AsyncHTTPClient):
    """
    Async HTTP client implementation using the httpx library, or httpx2 when
    httpx is not installed.

    Pass an ``AsyncClient`` of either library as ``client`` to reuse its
    connections across requests. The caller owns that client and is responsible
    for closing it.
    """

    def __init__(
        self,
        timeout: Optional[int] = None,
        client: Optional[_AsyncClient] = None,
    ):
        self._timeout = timeout
        self._client = client

    async def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        json: Optional[Union[Dict[str, object], List[object]]] = None,
        files: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, str]] = None,
    ) -> Tuple[bytes, int, Mapping[str, str]]:
        try:
            if self._client is not None:
                return await self._send(
                    self._client, method, url, headers, json, files, data
                )
            timeout = 30 if self._timeout is None else self._timeout
            async with httpx.AsyncClient(timeout=timeout) as client:
                return await self._send(client, method, url, headers, json, files, data)
        except _request_errors() as e:
            # This gets caught by the async request.perform() method
            # and raises a ResendError with the error type "HttpClientError"
            raise RuntimeError(f"Request failed: {e}") from e

    async def _send(
        self,
        client: _AsyncClient,
        method: str,
        url: str,
        headers: Mapping[str, str],
        json: Optional[Union[Dict[str, object], List[object]]],
        files: Optional[Dict[str, Any]],
        data: Optional[Dict[str, str]],
    ) -> Tuple[bytes, int, Mapping[str, str]]:
        options: Dict[str, Any] = {}
        if self._timeout is not None:
            options["timeout"] = self._timeout
        if files is not None:
            resp = await client.request(
                method=method,
                url=url,
                headers=headers,
                files=files,
                data=data,
                **options,
            )
        else:
            resp = await client.request(
                method=method,
                url=url,
                headers=headers,
                json=json if data is None else None,
                data=data,
                **options,
            )
        return resp.content, resp.status_code, resp.headers
