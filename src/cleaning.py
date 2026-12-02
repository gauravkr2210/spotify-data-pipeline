
import ast
import json
import math

from datetime import date
from decimal import Decimal, InvalidOperation


NULL_VALUES = {
    "",
    "nan",
    "none",
    "null",
    "nat",
    "<na>"
}


# ==========================================
# 1. CHECK MISSING VALUES
# ==========================================

def is_missing(value):

    if value is None:
        return True

    if isinstance(value, str):
        return value.strip().lower() in NULL_VALUES

    if isinstance(value, float):
        return math.isnan(value)

    return False


# ==========================================
# 2. CLEAN TEXT
# ==========================================

def clean_text(value):

    if is_missing(value):
        return None

    return str(value).strip()


# ==========================================
# 3. SAFE INTEGER CONVERSION
# ==========================================

def safe_int(value, minimum=None, maximum=None):

    if is_missing(value):
        return None

    try:

        number = Decimal(str(value).strip())

        if not number.is_finite():
            return None

        if number != number.to_integral_value():
            return None

        result = int(number)

        if minimum is not None and result < minimum:
            return None

        if maximum is not None and result > maximum:
            return None

        return result

    except (ValueError, TypeError, InvalidOperation):
        return None


# ==========================================
# 4. SAFE FLOAT CONVERSION
# ==========================================

def safe_float(value, minimum=None, maximum=None):

    if is_missing(value):
        return None

    try:

        result = float(value)

        if not math.isfinite(result):
            return None

        if minimum is not None and result < minimum:
            return None

        if maximum is not None and result > maximum:
            return None

        return result

    except (ValueError, TypeError, OverflowError):
        return None


# ==========================================
# 5. PARSE STRUCTURED VALUES
# ==========================================

def parse_structure(value, expected_type):

    if is_missing(value):
        return expected_type()

    if isinstance(value, expected_type):
        return value

    if not isinstance(value, str):
        raise ValueError("Unexpected structured value type")

    try:

        result = json.loads(value)

    except json.JSONDecodeError:

        try:

            result = ast.literal_eval(value)

        except (ValueError, SyntaxError) as error:

            raise ValueError(
                "Unable to parse structured value"
            ) from error

    if not isinstance(result, expected_type):

        raise ValueError(
            f"Expected {expected_type.__name__}"
        )

    return result


def parse_list(value):

    return parse_structure(value, list)


def parse_dict(value):

    return parse_structure(value, dict)


# ==========================================
# 6. REMOVE DUPLICATES FROM LIST
# ==========================================

def unique_strings(values):

    result = []
    seen = set()

    for value in values:

        if not isinstance(value, str):
            raise ValueError("Expected a string in list")

        value = clean_text(value)

        if value is not None and value not in seen:

            seen.add(value)
            result.append(value)

    return result


# ==========================================
# 7. CLEAN GENRES
# ==========================================

def clean_genres(value):

    genres = parse_list(value)

    normalized = [
        genre.strip().lower()
        for genre in genres
        if isinstance(genre, str)
    ]

    return unique_strings(normalized)


# ==========================================
# 8. CLEAN MARKET CODES
# ==========================================

def clean_markets(value):

    markets = parse_list(value)

    result = []

    for market in markets:

        if not isinstance(market, str):
            raise ValueError("Invalid market value")

        market = market.strip().upper()

        if (
            len(market) != 2
            or not market.isascii()
            or not market.isalpha()
        ):
            raise ValueError(
                f"Invalid market code: {market}"
            )

        result.append(market)

    return unique_strings(result)


# ==========================================
# 9. CLEAN RELEASE DATES
# ==========================================

def clean_release_date(value, precision=None):

    value = clean_text(value)
    precision = clean_text(precision)

    if value is None:
        return None, None

    try:

        parts = value.split("-")

        if len(parts) == 1:

            result = date(int(parts[0]), 1, 1)
            inferred_precision = "year"

        elif len(parts) == 2:

            result = date(
                int(parts[0]),
                int(parts[1]),
                1
            )

            inferred_precision = "month"

        elif len(parts) == 3:

            result = date.fromisoformat(value)
            inferred_precision = "day"

        else:
            return None, None

        if (
            precision is not None
            and precision != inferred_precision
        ):
            return None, None

        return result, inferred_precision

    except (ValueError, TypeError, OverflowError):
        return None, None
