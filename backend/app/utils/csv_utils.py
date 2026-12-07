from decimal import Decimal, InvalidOperation


def parse_optional_decimal(value: str | None) -> Decimal | None:
    if value is None:
        return None

    value = value.strip().replace("\u00a0", "").replace("−", "-")
    value = value.replace("€", "").replace("EUR", "").strip()

    if value in {"", "-", "—"}:
        return None

    if "," in value:
        value = value.replace(".", "").replace(",", ".")

    try:
        return Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid fee value in the CSV: {value!r}") from exc
