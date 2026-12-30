import warnings
from typing import Any, Callable, Dict, List

import resend
from resend import pagination_helper
from tests.conftest import ResendBaseTest

# flake8: noqa


def _page(ids: List[str], has_more: bool) -> Dict[str, Any]:
    return {
        "object": "list",
        "has_more": has_more,
        "data": [{"id": i} for i in ids],
    }


class TestListWithoutLimitWarning(ResendBaseTest):
    def setUp(self) -> None:
        super().setUp()
        pagination_helper._warned_list_without_limit.clear()
        self.set_mock_json(_page([], False))

    def _limit_notices(self, fn: Callable[[], Any]) -> List[warnings.WarningMessage]:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            fn()
        return [
            w
            for w in caught
            if issubclass(w.category, FutureWarning)
            and "without `limit`" in str(w.message)
        ]

    def test_warns_without_limit(self) -> None:
        calls: Dict[str, Callable[[], Any]] = {
            "resend.ApiKeys.list": lambda: resend.ApiKeys.list(),
            "resend.Broadcasts.list": lambda: resend.Broadcasts.list(),
            "resend.Domains.list": lambda: resend.Domains.list(),
            "resend.Segments.list": lambda: resend.Segments.list(),
            "resend.Contacts.list": lambda: resend.Contacts.list(segment_id="seg_1"),
        }
        for method, fn in calls.items():
            caught = self._limit_notices(fn)
            assert len(caught) == 1, method
            assert f"{method}()" in str(caught[0].message)
            assert "March 9, 2027" in str(caught[0].message)
            assert caught[0].filename == __file__

    def test_request_is_unchanged_without_limit(self) -> None:
        self._limit_notices(lambda: resend.Domains.list())
        assert self.mock.call_args.kwargs["url"].endswith("/domains")

    def test_warns_once_per_method(self) -> None:
        assert len(self._limit_notices(lambda: resend.Domains.list())) == 1
        assert len(self._limit_notices(lambda: resend.Domains.list())) == 0

    def test_audiences_list_warns_without_limit(self) -> None:
        assert len(self._limit_notices(lambda: resend.Audiences.list())) == 1

    def test_contacts_list_with_audience_warns_without_limit(self) -> None:
        caught = self._limit_notices(lambda: resend.Contacts.list(audience_id="aud_1"))
        assert len(caught) == 1

    def test_does_not_warn_with_limit(self) -> None:
        assert self._limit_notices(lambda: resend.ApiKeys.list({"limit": 10})) == []
        assert self._limit_notices(lambda: resend.Broadcasts.list({"limit": 10})) == []
        assert self._limit_notices(lambda: resend.Domains.list({"limit": 10})) == []
        assert self._limit_notices(lambda: resend.Segments.list({"limit": 10})) == []
        assert (
            self._limit_notices(
                lambda: resend.Contacts.list(segment_id="seg_1", params={"limit": 10})
            )
            == []
        )

    def test_global_contacts_list_does_not_warn(self) -> None:
        assert self._limit_notices(lambda: resend.Contacts.list()) == []
