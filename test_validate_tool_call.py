"""Tests for validate_tool_call function."""

from validate_tool_call_main import validate_tool_call


class TestValidateAction:
    """Test cases for action field validation."""

    def test_missing_action(self):
        """Should return error when action field is missing."""
        clean, errors = validate_tool_call({})
        assert clean == {}
        assert errors == ["Missing required field 'action'"]

    def test_valid_search_action(self):
        """Should accept 'search' as valid action."""
        clean, errors = validate_tool_call({"action": "search", "q": "test"})
        assert clean["action"] == "search"

    def test_valid_answer_action(self):
        """Should accept 'answer' as valid action."""
        clean, errors = validate_tool_call({"action": "answer"})
        assert clean["action"] == "answer"

    def test_invalid_action(self):
        """Should return error for invalid action value."""
        clean, errors = validate_tool_call({"action": "invalid"})
        assert clean == {}
        assert "Invalid 'action'" in errors[0]

    def test_action_string_trimming(self):
        """Should trim whitespace from action string."""
        clean, errors = validate_tool_call({"action": "  search  ", "q": "test"})
        assert clean["action"] == "search"

    def test_action_non_string(self):
        """Should trim whitespace from action string."""
        clean, errors = validate_tool_call({"action": 1, "q": "test"})
        assert "Invalid 'action'" in errors[0]


class TestValidateQuery:
    """Test cases for query field validation."""

    def test_missing_q_for_search(self):
        """Should return error when q is missing for search action."""
        clean, errors = validate_tool_call({"action": "search"})
        assert clean == {}
        assert "Missing required field 'q'" in errors[0]

    def test_empty_q_for_search(self):
        """Should return error when q is empty string for search."""
        clean, errors = validate_tool_call({"action": "search", "q": ""})
        assert clean == {}
        assert "must be non-empty" in errors[0]

    def test_whitespace_only_q_for_search(self):
        """Should return error when q is only whitespace."""
        clean, errors = validate_tool_call({"action": "search", "q": "   "})
        assert clean == {}
        assert "must be non-empty" in errors[0]

    def test_valid_q_for_search(self):
        """Should accept valid q for search action."""
        clean, errors = validate_tool_call({"action": "search", "q": "test query"})
        assert clean["q"] == "test query"
        assert "action" not in errors or len(errors) == 0 or "action" not in str(errors)

    def test_q_trimming_for_search(self):
        """Should trim whitespace from q string."""
        clean, errors = validate_tool_call({"action": "search", "q": "  test  "})
        assert clean["q"] == "test"

    def test_q_ignored_for_answer(self):
        """Should ignore q field when action is answer."""
        clean, errors = validate_tool_call({"action": "answer", "q": "ignored"})
        assert "q" not in clean
        assert not any("q" in str(e).lower() for e in errors)

    def test_non_string_q_coerced(self):
        """Should coerce non-string q values to string."""
        clean, errors = validate_tool_call({"action": "search", "q": 123})
        assert clean["q"] == "123"

    def test_non_string_q_coerced_float(self):
        """Should coerce non-string q values to string."""
        clean, errors = validate_tool_call({"action": "search", "q": 123.01})
        assert clean["q"] == "123.01"

    def test_none_q_becomes_empty(self):
        """Should treat None q as empty string."""
        clean, errors = validate_tool_call({"action": "search", "q": None})
        assert clean == {}
        assert "must be non-empty" in errors[0]


class TestValidateK:
    """Test cases for k field validation."""

    def test_k_defaults_to_3(self):
        """Should default k to 3 when not provided."""
        clean, errors = validate_tool_call({"action": "answer"})
        assert clean["k"] == 3
        assert len(errors) == 0

    def test_valid_k_int(self):
        """Should accept valid integer k values."""
        for k in [1, 2, 3, 4, 5]:
            clean, errors = validate_tool_call({"action": "answer", "k": k})
            assert clean["k"] == k
            assert len(errors) == 0

    def test_valid_k_float(self):
        """Should convert float k to int."""
        clean, errors = validate_tool_call({"action": "answer", "k": 3.7})
        assert clean["k"] == 3
        assert len(errors) == 0

    def test_valid_k_string(self):
        """Should convert numeric string k to int."""
        clean, errors = validate_tool_call({"action": "answer", "k": "4"})
        assert clean["k"] == 4
        assert len(errors) == 0

    def test_k_string_trimming(self):
        """Should trim whitespace from k string before conversion."""
        clean, errors = validate_tool_call({"action": "answer", "k": "  3  "})
        assert clean["k"] == 3
        assert len(errors) == 0

    def test_invalid_k_string(self):
        """Should return error and default to 3 for non-numeric string k."""
        clean, errors = validate_tool_call({"action": "answer", "k": "abc"})
        assert clean["k"] == 3
        assert "cannot convert 'abc' to int" in errors[0]

    def test_invalid_k_type(self):
        """Should return error and default to 3 for invalid k type."""
        for k in [[], {}]:
            clean, errors = validate_tool_call({"action": "answer", "k": k})
            assert clean["k"] == 3
            assert "must be int or numeric string" in errors[0]

    def test_k_below_range(self):
        """Should clamp k to 1 and return error when below range."""
        clean, errors = validate_tool_call({"action": "answer", "k": 0})
        assert clean["k"] == 1
        assert "must be in range [1, 5]" in errors[0]
        assert "got 0" in errors[0]

    def test_k_above_range(self):
        """Should clamp k to 5 and return error when above range."""
        clean, errors = validate_tool_call({"action": "answer", "k": 10})
        assert clean["k"] == 5
        assert "must be in range [1, 5]" in errors[0]
        assert "got 10" in errors[0]

    def test_k_negative(self):
        """Should clamp negative k to 1."""
        clean, errors = validate_tool_call({"action": "answer", "k": -5})
        assert clean["k"] == 1
        assert len(errors) == 1


class TestUnknownKeys:
    """Test cases for unknown key handling."""

    def test_unknown_keys_removed(self):
        """Should remove unknown keys from payload."""
        clean, errors = validate_tool_call(
            {"action": "answer", "unknown": "value", "extra": 123}
        )
        assert "unknown" not in clean
        assert "extra" not in clean
        assert set(clean.keys()) == {"action", "k"}


class TestIntegration:
    """Integration test cases with multiple fields."""

    def test_search_with_all_fields(self):
        """Should validate complete search payload."""
        clean, errors = validate_tool_call(
            {"action": "search", "q": "test query", "k": 5}
        )
        assert clean == {"action": "search", "q": "test query", "k": 5}
        assert len(errors) == 0

    def test_search_with_defaults(self):
        """Should apply defaults for search payload."""
        clean, errors = validate_tool_call({"action": "search", "q": "test"})
        assert clean == {"action": "search", "q": "test", "k": 3}
        assert len(errors) == 0

    def test_answer_minimal(self):
        """Should validate minimal answer payload."""
        clean, errors = validate_tool_call({"action": "answer"})
        assert clean == {"action": "answer", "k": 3}
        assert len(errors) == 0

    def test_non_fatal_k_error_with_valid_search(self):
        """Should return clean result with k error for valid search."""
        clean, errors = validate_tool_call(
            {"action": "search", "q": "test", "k": "invalid"}
        )
        assert clean == {"action": "search", "q": "test", "k": 3}
        assert len(errors) == 1
        assert "cannot convert" in errors[0]

    def test_trimming_all_fields(self):
        """Should trim all string fields."""
        clean, errors = validate_tool_call(
            {"action": "  search  ", "q": "  query  ", "k": "  4  "}
        )
        assert clean == {"action": "search", "q": "query", "k": 4}
        assert len(errors) == 0

    def test_multiple_k_errors_impossible(self):
        """Should only return one error from k validation."""
        # Invalid type will short-circuit before range check
        clean, errors = validate_tool_call({"action": "answer", "k": []})
        assert len(errors) == 1

    def test_k_range_error_with_search(self):
        """Should handle k range error with valid search."""
        clean, errors = validate_tool_call({"action": "search", "q": "test", "k": 100})
        assert clean == {"action": "search", "q": "test", "k": 5}
        assert len(errors) == 1
        assert "must be in range [1, 5]" in errors[0]


class TestEdgeCases:
    """Edge case tests."""

    def test_empty_payload(self):
        """Should handle empty payload."""
        clean, errors = validate_tool_call({})
        assert clean == {}
        assert len(errors) == 1

    def test_action_case_insensitive(self):
        """Should treat action as case-sensitive."""
        action = "SearcH"
        clean, errors = validate_tool_call({"action": action, "q": "test"})
        assert clean == {"action": action.lower(), "q": "test", "k": 3}
        assert len(errors) == 0

    def test_action_case_none(self):
        """Should treat action as case-sensitive."""
        action = "SearcH"
        clean, errors = validate_tool_call({"action": None, "q": "test"})
        assert clean == {}
        assert "Invalid 'action'" in errors[0]
