"""Unit tests covering all syntax features and error cases."""

import pytest
from src.parser import ConfigSyntaxError, parse_config
from src.xml_emitter import to_xml


def test_numbers_and_comments() -> None:
    """Test positive, negative, zero numbers and single-line comments."""
    src = "% leading comment\n0\n-42\n+15 % trailing comment\n"
    assert parse_config(src) == [0, -42, 15]


def test_nested_dictionaries() -> None:
    """Test nested dictionaries with trailing dots on entries."""
    src = "{ outer -> { inner -> 7. empty -> {}. }. }"
    assert parse_config(src) == [{"outer": {"inner": 7, "empty": {}}}]


def test_const_declaration_and_eval() -> None:
    """Test compile-time constants holding numbers and dictionaries."""
    src = (
        "const port = 8080;\n"
        "const net = { p -> ^(port). };\n"
        "{ cfg -> ^(net). }\n"
    )
    assert parse_config(src) == [{"cfg": {"p": 8080}}]


def test_undefined_constant_raises() -> None:
    """Test that referencing an undeclared constant fails."""
    with pytest.raises(ConfigSyntaxError):
        parse_config("^(missing)")


def test_invalid_syntax_raises() -> None:
    """Test that malformed dictionary entry raises ConfigSyntaxError."""
    with pytest.raises(ConfigSyntaxError):
        parse_config("{ a -> 10 }")


def test_xml_output_structure() -> None:
    """Test XML formatting for nested dictionary and number."""
    xml_out = to_xml(parse_config("{ a -> 1. b -> { c -> -2. }. }"))
    assert "<config>" in xml_out
    assert '<entry name="a">' in xml_out
    assert "<number>-2</number>" in xml_out