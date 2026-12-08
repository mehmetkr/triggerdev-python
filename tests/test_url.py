"""Tests for URL path parameter encoding."""

from __future__ import annotations

from triggerdev._url import quote


class TestQuotePlainIds:
    def test_alphanumeric_id_unchanged(self) -> None:
        assert quote("run_abc123") == "run_abc123"

    def test_hyphenated_id_unchanged(self) -> None:
        assert quote("batch-5678") == "batch-5678"

    def test_dotted_id_unchanged(self) -> None:
        assert quote("v1.2.3") == "v1.2.3"

    def test_tilde_unchanged(self) -> None:
        assert quote("~user") == "~user"


class TestQuoteReservedChars:
    def test_slash_encoded(self) -> None:
        assert quote("a/b") == "a%2Fb"

    def test_space_encoded(self) -> None:
        assert quote("hello world") == "hello%20world"

    def test_percent_encoded(self) -> None:
        assert quote("50%") == "50%25"

    def test_question_mark_encoded(self) -> None:
        assert quote("a?b=1") == "a%3Fb%3D1"

    def test_hash_encoded(self) -> None:
        assert quote("foo#bar") == "foo%23bar"

    def test_at_sign_encoded(self) -> None:
        assert quote("user@host") == "user%40host"


class TestQuoteEdgeCases:
    def test_empty_string(self) -> None:
        assert quote("") == ""

    def test_unicode_encoded(self) -> None:
        assert quote("café") == "caf%C3%A9"

    def test_already_encoded_input_double_encodes(self) -> None:
        assert quote("already%20encoded") == "already%2520encoded"

    def test_multiple_slashes(self) -> None:
        assert quote("a/b/c/d") == "a%2Fb%2Fc%2Fd"

    def test_all_reserved_chars(self) -> None:
        result = quote(":/?#[]@!$&'()*+,;=")
        assert "/" not in result
        assert "?" not in result
        assert "#" not in result
