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


def _limit_deprecations(
    caught: List[warnings.WarningMessage],
) -> List[warnings.WarningMessage]:
    return [
        w
        for w in caught
        if issubclass(w.category, DeprecationWarning)
        and "without `limit`" in str(w.message)
    ]


class TestListAllAsync(AsyncResendBaseTest):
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
        found = _limit_deprecations(caught)
        assert len(found) == 1
        assert "resend.Broadcasts.list_async()" in str(found[0].message)
        assert "resend.Broadcasts.list_all_async()" in str(found[0].message)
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
        assert len(_limit_deprecations(caught)) == 4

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
        assert _limit_deprecations(caught) == []

    async def test_list_all_async_walks_pages(self) -> None:
        self.mock.side_effect = [
            _page(["s1", "s2"], True),
            _page(["s3", "s4"], True),
            _page(["s5"], False),
        ]
        with warnings.catch_warnings():
            warnings.simplefilter("error", DeprecationWarning)
            ids = [s["id"] async for s in resend.Segments.list_all_async({"limit": 2})]

        assert ids == ["s1", "s2", "s3", "s4", "s5"]
        assert self._urls() == [
            "https://api.resend.com/segments?limit=2",
            "https://api.resend.com/segments?limit=2&after=s2",
            "https://api.resend.com/segments?limit=2&after=s4",
        ]

    async def test_list_all_async_stops_when_has_more_is_false(self) -> None:
        self.mock.side_effect = [_page(["k1", "k2"], False)]
        ids = [k["id"] async for k in resend.ApiKeys.list_all_async()]
        assert ids == ["k1", "k2"]
        assert self._urls() == ["https://api.resend.com/api-keys?limit=100"]

    async def test_list_all_async_other_resources(self) -> None:
        self.mock.side_effect = [
            _page(["b1"], False),
            _page(["d1"], False),
            _page(["c1"], True),
            _page(["c2"], False),
            _page(["a1"], False),
        ]
        assert [b["id"] async for b in resend.Broadcasts.list_all_async()] == ["b1"]
        assert [d["id"] async for d in resend.Domains.list_all_async()] == ["d1"]
        assert [
            c["id"] async for c in resend.Contacts.list_all_async(segment_id="seg_1")
        ] == ["c1", "c2"]
        assert [a["id"] async for a in resend.Audiences.list_all_async()] == ["a1"]
        assert self._urls()[3] == (
            "https://api.resend.com/segments/seg_1/contacts?limit=100&after=c1"
        )
