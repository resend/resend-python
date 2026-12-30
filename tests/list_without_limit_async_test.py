import warnings
from typing import Any, Dict, List

import pytest

import resend
from resend import pagination_helper
from tests.conftest import AsyncResendBaseTest

# flake8: noqa

pytestmark = pytest.mark.asyncio


def _page(ids: List[str], has_more: bool) -> Dict[str, Any]:
    return {
        "object": "list",
        "has_more": has_more,
        "data": [{"id": i} for i in ids],
    }


def _limit_notices(
    caught: List[warnings.WarningMessage],
) -> List[warnings.WarningMessage]:
    return [
        w
        for w in caught
        if issubclass(w.category, FutureWarning) and "without `limit`" in str(w.message)
    ]


class TestListWithoutLimitAsync(AsyncResendBaseTest):
    def setup_method(self) -> None:
        super().setup_method()
        pagination_helper._warned_list_without_limit.clear()

    def _urls(self) -> List[str]:
        return [c.kwargs["url"] for c in self.mock.call_args_list]

    async def test_list_async_warns_once_without_limit(self) -> None:
        self.set_mock_json(_page([], False))
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            await resend.Broadcasts.list_async()
            await resend.Broadcasts.list_async()
        found = _limit_notices(caught)
        assert len(found) == 1
        assert "resend.Broadcasts.list_async()" in str(found[0].message)
        assert "Pass `limit` and page with `after`" in str(found[0].message)
        assert found[0].filename == __file__
        assert self.mock.call_args.kwargs["url"].endswith("/broadcasts")

    async def test_list_async_warns_for_each_resource(self) -> None:
        self.set_mock_json(_page([], False))
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            await resend.ApiKeys.list_async()
            await resend.Domains.list_async()
            await resend.Segments.list_async()
            await resend.Contacts.list_async(segment_id="seg_1")
        assert len(_limit_notices(caught)) == 4

    async def test_list_async_does_not_warn_with_limit(self) -> None:
        self.set_mock_json(_page([], False))
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            await resend.ApiKeys.list_async({"limit": 5})
            await resend.Broadcasts.list_async({"limit": 5})
            await resend.Domains.list_async({"limit": 5})
            await resend.Segments.list_async({"limit": 5})
            await resend.Contacts.list_async(segment_id="seg_1", params={"limit": 5})
            await resend.Contacts.list_async()
        assert _limit_notices(caught) == []
