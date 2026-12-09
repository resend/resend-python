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


class TestListWithoutLimitDeprecation(ResendBaseTest):
    def setUp(self) -> None:
        super().setUp()
        pagination_helper._warned_list_without_limit.clear()
        self.set_mock_json(_page([], False))

    def _deprecations(self, fn: Callable[[], Any]) -> List[warnings.WarningMessage]:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            fn()
        return [
            w
            for w in caught
            if issubclass(w.category, DeprecationWarning)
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
            caught = self._deprecations(fn)
            assert len(caught) == 1, method
            assert f"{method}()" in str(caught[0].message)
            assert "March 9, 2027" in str(caught[0].message)
            assert caught[0].filename == __file__

    def test_request_is_unchanged_without_limit(self) -> None:
        self._deprecations(lambda: resend.Domains.list())
        assert self.mock.call_args.kwargs["url"].endswith("/domains")

    def test_warns_once_per_method(self) -> None:
        assert len(self._deprecations(lambda: resend.Domains.list())) == 1
        assert len(self._deprecations(lambda: resend.Domains.list())) == 0

    def test_audiences_list_warns_without_limit(self) -> None:
        assert len(self._deprecations(lambda: resend.Audiences.list())) == 1

    def test_contacts_list_with_audience_warns_without_limit(self) -> None:
        caught = self._deprecations(lambda: resend.Contacts.list(audience_id="aud_1"))
        assert len(caught) == 1

    def test_does_not_warn_with_limit(self) -> None:
        assert self._deprecations(lambda: resend.ApiKeys.list({"limit": 10})) == []
        assert self._deprecations(lambda: resend.Broadcasts.list({"limit": 10})) == []
        assert self._deprecations(lambda: resend.Domains.list({"limit": 10})) == []
        assert self._deprecations(lambda: resend.Segments.list({"limit": 10})) == []
        assert (
            self._deprecations(
                lambda: resend.Contacts.list(segment_id="seg_1", params={"limit": 10})
            )
            == []
        )

    def test_global_contacts_list_does_not_warn(self) -> None:
        assert self._deprecations(lambda: resend.Contacts.list()) == []


class TestListAll(ResendBaseTest):
    def setUp(self) -> None:
        super().setUp()
        pagination_helper._warned_list_without_limit.clear()

    def _urls(self) -> List[str]:
        return [c.kwargs["url"] for c in self.mock.call_args_list]

    def test_walks_pages_and_passes_after(self) -> None:
        self.mock.side_effect = [
            _page(["d1", "d2"], True),
            _page(["d3", "d4"], True),
            _page(["d5"], False),
        ]
        with warnings.catch_warnings():
            warnings.simplefilter("error", DeprecationWarning)
            ids = [d["id"] for d in resend.Domains.list_all({"limit": 2})]

        assert ids == ["d1", "d2", "d3", "d4", "d5"]
        assert self._urls() == [
            "https://api.resend.com/domains?limit=2",
            "https://api.resend.com/domains?limit=2&after=d2",
            "https://api.resend.com/domains?limit=2&after=d4",
        ]

    def test_defaults_limit_to_100(self) -> None:
        self.mock.side_effect = [_page(["k1"], True), _page(["k2"], False)]
        ids = [k["id"] for k in resend.ApiKeys.list_all()]
        assert ids == ["k1", "k2"]
        assert self._urls() == [
            "https://api.resend.com/api-keys?limit=100",
            "https://api.resend.com/api-keys?limit=100&after=k1",
        ]

    def test_stops_when_has_more_is_false(self) -> None:
        self.mock.side_effect = [_page(["b1", "b2"], False)]
        assert [b["id"] for b in resend.Broadcasts.list_all()] == ["b1", "b2"]
        assert self.mock.call_count == 1

    def test_is_lazy(self) -> None:
        self.mock.side_effect = [_page(["s1"], True), _page(["s2"], False)]
        it = resend.Segments.list_all()
        assert self.mock.call_count == 0
        assert next(it)["id"] == "s1"
        assert self.mock.call_count == 1

    def test_contacts_of_segment(self) -> None:
        self.mock.side_effect = [_page(["c1"], True), _page(["c2"], False)]
        ids = [c["id"] for c in resend.Contacts.list_all(segment_id="seg_1")]
        assert ids == ["c1", "c2"]
        assert self._urls() == [
            "https://api.resend.com/segments/seg_1/contacts?limit=100",
            "https://api.resend.com/segments/seg_1/contacts?limit=100&after=c1",
        ]

    def test_audiences(self) -> None:
        self.mock.side_effect = [_page(["a1"], True), _page(["a2"], False)]
        ids = [a["id"] for a in resend.Audiences.list_all()]
        assert ids == ["a1", "a2"]
        assert self._urls()[1] == "https://api.resend.com/segments?limit=100&after=a1"

    def test_raises_errors(self) -> None:
        self.mock.side_effect = [
            _page(["d1"], True),
            resend.exceptions.ResendError(
                code=500,
                error_type="application_error",
                message="boom",
                suggested_action="",
            ),
        ]
        it = resend.Domains.list_all()
        assert next(it)["id"] == "d1"
        with self.assertRaises(resend.exceptions.ResendError):
            next(it)
