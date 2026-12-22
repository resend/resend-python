import pickle
import unittest

import pytest

from resend.exceptions import (ApplicationError, MissingApiKeyError,
                               MissingRequiredFieldsError, NoContentError,
                               RateLimitError, ResendError, ValidationError,
                               raise_for_code_and_type)


class TestResendError(unittest.TestCase):
    def test_raise_when_unknown_error(self) -> None:
        with pytest.raises(ResendError) as e:
            raise_for_code_and_type(999, "error_type", "msg")
        assert e.type is ResendError

    def test_raise_known_error(self) -> None:
        with pytest.raises(MissingApiKeyError) as e:
            raise_for_code_and_type(401, "missing_api_key", "err")
        assert e.type is MissingApiKeyError

    def test_validation_error_from_422(self) -> None:
        with pytest.raises(ValidationError) as e:
            raise_for_code_and_type(422, "validation_error", "err")
        assert e.type is ValidationError

    def test_missing_required_field_singular(self) -> None:
        # Resend API docs use singular `missing_required_field`.
        with pytest.raises(MissingRequiredFieldsError) as e:
            raise_for_code_and_type(422, "missing_required_field", "Missing `to` field")
        assert e.type is MissingRequiredFieldsError
        assert e.value.error_type == "missing_required_field"
        assert e.value.code == 422

    def test_missing_required_fields_plural_alias(self) -> None:
        # Keep plural as a backward-compatible alias.
        with pytest.raises(MissingRequiredFieldsError) as e:
            raise_for_code_and_type(
                422, "missing_required_fields", "Missing `to` field"
            )
        assert e.type is MissingRequiredFieldsError
        assert e.value.error_type == "missing_required_fields"

    def test_validation_error_from_400(self) -> None:
        with pytest.raises(ValidationError) as e:
            raise_for_code_and_type(400, "validation_error", "err")
        assert e.type is ValidationError

    def test_validation_error_from_401(self) -> None:
        # Sending endpoints answer an invalid API key with 401 validation_error.
        with pytest.raises(ValidationError) as e:
            raise_for_code_and_type(401, "validation_error", "API key is invalid")
        assert e.type is ValidationError
        assert e.value.code == 401

    def test_validation_error_from_403(self) -> None:
        # An unverified sending domain is a 403 validation_error.
        with pytest.raises(ValidationError) as e:
            raise_for_code_and_type(
                403, "validation_error", "The example.com domain is not verified."
            )
        assert e.type is ValidationError
        assert e.value.code == 403
        assert e.value.message == "The example.com domain is not verified."

    def test_validation_error_suggested_action_is_not_about_missing_fields(
        self,
    ) -> None:
        # validation_error also covers auth and domain problems, so the
        # suggested action must not point users at missing fields.
        for code, message in [
            (400, "Invalid `to` field"),
            (401, "API key is invalid"),
            (403, "The example.com domain is not verified."),
        ]:
            with pytest.raises(ValidationError) as e:
                raise_for_code_and_type(code, "validation_error", message)
            assert e.value.suggested_action == (
                "Check the error message for details on what needs to be fixed."
            )

    def test_error_500(self) -> None:
        with pytest.raises(ApplicationError) as e:
            raise_for_code_and_type(500, "application_error", "err")
        assert e.type is ApplicationError

    def test_rate_limit_exceeded_error(self) -> None:
        with pytest.raises(RateLimitError) as e:
            raise_for_code_and_type(429, "rate_limit_exceeded", "Rate limit exceeded")
        assert e.type is RateLimitError
        assert e.value.code == 429
        assert e.value.error_type == "rate_limit_exceeded"

    def test_daily_quota_exceeded_error(self) -> None:
        with pytest.raises(RateLimitError) as e:
            raise_for_code_and_type(429, "daily_quota_exceeded", "Daily quota exceeded")
        assert e.type is RateLimitError
        assert e.value.code == 429
        assert e.value.error_type == "daily_quota_exceeded"

    def test_monthly_quota_exceeded_error(self) -> None:
        with pytest.raises(RateLimitError) as e:
            raise_for_code_and_type(
                429, "monthly_quota_exceeded", "Monthly quota exceeded"
            )
        assert e.type is RateLimitError
        assert e.value.code == 429
        assert e.value.error_type == "monthly_quota_exceeded"

    def test_headers_default_to_empty_dict(self) -> None:
        with pytest.raises(ResendError) as e:
            raise_for_code_and_type(999, "error_type", "msg")
        assert e.value.headers == {}

    def test_headers_passed_to_known_error(self) -> None:
        headers = {
            "retry-after": "5",
            "x-ratelimit-limit": "100",
            "x-ratelimit-remaining": "0",
            "x-ratelimit-reset": "1699564800",
        }
        with pytest.raises(RateLimitError) as e:
            raise_for_code_and_type(
                429,
                "rate_limit_exceeded",
                "Rate limit exceeded",
                headers=headers,
            )
        assert e.value.headers == headers
        assert e.value.headers["retry-after"] == "5"
        assert e.value.headers["x-ratelimit-remaining"] == "0"

    def test_headers_passed_to_unknown_error(self) -> None:
        headers = {"x-request-id": "req_123"}
        with pytest.raises(ResendError) as e:
            raise_for_code_and_type(999, "unknown", "msg", headers=headers)
        assert e.value.headers == headers

    def test_headers_passed_to_unknown_error_type(self) -> None:
        headers = {"x-request-id": "req_456"}
        with pytest.raises(ResendError) as e:
            raise_for_code_and_type(500, "unknown_type", "msg", headers=headers)
        assert e.value.headers == headers

    def test_headers_on_validation_error(self) -> None:
        headers = {"x-request-id": "req_789"}
        with pytest.raises(ValidationError) as e:
            raise_for_code_and_type(
                400,
                "validation_error",
                "err",
                headers=headers,
            )
        assert e.value.headers == headers

    def test_headers_on_application_error(self) -> None:
        headers = {"x-request-id": "req_abc"}
        with pytest.raises(ApplicationError) as e:
            raise_for_code_and_type(
                500,
                "application_error",
                "err",
                headers=headers,
            )
        assert e.value.headers == headers


@pytest.mark.parametrize(  # type: ignore
    "protocol", range(pickle.HIGHEST_PROTOCOL + 1)
)
@pytest.mark.parametrize(  # type: ignore
    ("code", "error_type"),
    [
        (999, "unknown"),
        (400, "validation_error"),
        (401, "missing_api_key"),
        (403, "invalid_api_key"),
        (422, "missing_required_field"),
        (429, "rate_limit_exceeded"),
        (500, "application_error"),
    ],
)
def test_error_pickle_round_trip(code: int, error_type: str, protocol: int) -> None:
    with pytest.raises(ResendError) as caught:
        raise_for_code_and_type(code, error_type, "msg", headers={"retry-after": "5"})

    error = caught.value
    restored = pickle.loads(pickle.dumps(error, protocol=protocol))

    assert type(restored) is type(error)
    assert restored.args == error.args
    assert str(restored) == str(error)
    assert restored.__dict__ == error.__dict__


@pytest.mark.parametrize(  # type: ignore
    "protocol", range(pickle.HIGHEST_PROTOCOL + 1)
)
def test_no_content_error_pickle_round_trip(protocol: int) -> None:
    error = NoContentError()
    restored = pickle.loads(pickle.dumps(error, protocol=protocol))

    assert type(restored) is NoContentError
    assert restored.args == error.args
    assert restored.message == error.message
