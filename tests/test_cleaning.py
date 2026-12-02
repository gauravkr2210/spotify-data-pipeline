
import pytest

from datetime import date

from src.cleaning import (
    is_missing,
    clean_text,
    safe_int,
    safe_float,
    parse_list,
    parse_dict,
    unique_strings,
    clean_genres,
    clean_markets,
    clean_release_date
)


def test_missing_values():

    assert is_missing(None)
    assert is_missing("")
    assert is_missing("NaN")
    assert is_missing("NULL")

    assert not is_missing("Spotify")
    assert not is_missing(0)


def test_clean_text():

    assert clean_text("  Spotify  ") == "Spotify"
    assert clean_text("") is None


def test_safe_integer():

    assert safe_int("183947.0") == 183947
    assert safe_int("85") == 85
    assert safe_int("0") == 0

    assert safe_int("85.5") is None
    assert safe_int("abc") is None
    assert safe_int("NaN") is None


def test_integer_precision():

    assert safe_int(
        "9007199254740993"
    ) == 9007199254740993


def test_integer_range():

    assert safe_int("85", 0, 100) == 85

    assert safe_int("105", 0, 100) is None

    assert safe_int("-5", 0, 100) is None


def test_safe_float():

    assert safe_float("0.71") == 0.71

    assert safe_float("3e-06") == 0.000003

    assert safe_float("NaN") is None

    assert safe_float("inf") is None


def test_float_range():

    assert safe_float("0.85", 0, 1) == 0.85

    assert safe_float("1.5", 0, 1) is None


def test_parse_list():

    assert parse_list(
        "['pop', 'rock']"
    ) == ["pop", "rock"]

    assert parse_list(
        '["pop", "rock"]'
    ) == ["pop", "rock"]

    assert parse_list("") == []


def test_invalid_list():

    with pytest.raises(ValueError):

        parse_list("invalid list")


def test_parse_dictionary():

    assert parse_dict(
        "{'spotify': 'example_url'}"
    ) == {"spotify": "example_url"}


def test_remove_duplicates():

    assert unique_strings(
        ["pop", "rock", "pop"]
    ) == ["pop", "rock"]


def test_clean_genres():

    assert clean_genres(
        "['Pop', 'rock', 'pop']"
    ) == ["pop", "rock"]


def test_clean_markets():

    assert clean_markets(
        "['in', 'US', 'IN']"
    ) == ["IN", "US"]


def test_invalid_market():

    with pytest.raises(ValueError):

        clean_markets("['IND']")


def test_year_release_date():

    assert clean_release_date(
        "2005"
    ) == (date(2005, 1, 1), "year")


def test_month_release_date():

    assert clean_release_date(
        "2005-08"
    ) == (date(2005, 8, 1), "month")


def test_day_release_date():

    assert clean_release_date(
        "2005-08-25"
    ) == (date(2005, 8, 25), "day")


def test_invalid_release_date():

    assert clean_release_date(
        "2005-99-25"
    ) == (None, None)


def test_release_precision_mismatch():

    assert clean_release_date(
        "2005", "day"
    ) == (None, None)
