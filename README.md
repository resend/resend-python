# Resend Python SDK

[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
![Build](https://github.com/drish/resend-py/actions/workflows/ci.yaml/badge.svg)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![PyPI](https://img.shields.io/pypi/v/resend)](https://pypi.org/project/resend/)
[![PyPI - Python Version](https://img.shields.io/pypi/pyversions/resend)](https://pypi.org/project/resend)

---

## Installation

To install Resend Python SDK, simply execute the following command in a terminal:

```
pip install resend
```

## Setup

[Create an API key](https://resend.com/api-keys) and set `RESEND_API_KEY` in your server's environment before starting your app. Keep the key out of source code.

```py
import os
import resend

resend.api_key = os.environ["RESEND_API_KEY"]
```

If `RESEND_API_KEY` is set when `resend` is imported, the SDK uses it by default, so assigning `resend.api_key` is optional.

## Example

You can get an overview about all parameters in the [Send Email](https://resend.com/docs/api-reference/emails/send-email) API reference.

```py
import os
import resend

resend.api_key = os.environ["RESEND_API_KEY"]

params: resend.Emails.SendParams = {
    "from": "onboarding@resend.dev",
    "to": ["delivered@resend.dev"],
    "subject": "hi",
    "html": "<strong>hello, world!</strong>",
    "reply_to": "to@gmail.com",
    "bcc": "bcc@resend.dev",
    "cc": ["cc@resend.dev"],
    "tags": [
        {"name": "tag1", "value": "tagvalue1"},
        {"name": "tag2", "value": "tagvalue2"},
    ],
}

email: resend.Emails.SendResponse = resend.Emails.send(params)
print(email)
```

## Pagination

Paginated list methods take a `limit` (1-100) and `after`/`before` cursors. From March 9, 2027, listing API keys, audiences, broadcasts, domains, segments or the contacts of a segment or audience without `limit` returns only the first 20 items (check `has_more`) instead of every item. Calling those without `limit` emits a one-time `FutureWarning`.

```py
domains: resend.Domains.ListResponse = resend.Domains.list({"limit": 20})
```

To get every item, page with `after` until `has_more` is false:

```py
domains = []
params: resend.Domains.ListParams = {"limit": 100}

while True:
    page = resend.Domains.list(params)
    domains.extend(page["data"])
    if not page["has_more"]:
        break
    params["after"] = page["data"][-1]["id"]
```

See the [pagination docs](https://resend.com/docs/api-reference/pagination).

## Async Support

The SDK supports async operations via `httpx`. Install the async extra:

```bash
pip install resend[async]
```

Once installed, async methods (suffixed with `_async`) work automatically — no extra setup needed:

```py
import asyncio
import os
import resend

resend.api_key = os.environ["RESEND_API_KEY"]

async def main():
    params: resend.Emails.SendParams = {
        "from": "onboarding@resend.dev",
        "to": ["delivered@resend.dev"],
        "subject": "hi",
        "html": "<strong>hello, world!</strong>",
    }

    email: resend.Emails.SendResponse = await resend.Emails.send_async(params)
    print(email)

if __name__ == "__main__":
    asyncio.run(main())
```

### Custom async client

To use a custom async HTTP client or configure options like timeouts, set `resend.default_async_http_client`:

```py
import os
import resend

resend.api_key = os.environ["RESEND_API_KEY"]
resend.default_async_http_client = resend.HTTPXClient(timeout=60)
```

By default, `HTTPXClient` opens a new connection for every request. To reuse
connections, pass your own `httpx.AsyncClient`. You own its lifecycle, so close
it when you're done:

```py
import httpx
import resend

async with httpx.AsyncClient(timeout=60) as client:
    resend.default_async_http_client = resend.HTTPXClient(client=client)
    ...
```

Legacy configurations that assign an `AsyncHTTPClient` to
`resend.default_http_client` are also supported. Async requests select a client
in this order:

1. A replacement client assigned to `resend.default_async_http_client`.
2. An `AsyncHTTPClient` assigned to `resend.default_http_client`.
3. The automatic `HTTPXClient`, if httpx is installed.

Setting `resend.default_async_http_client = None` still permits the legacy
fallback. Prefer the dedicated async setting for new code, so the sync client
remains available for synchronous calls.
