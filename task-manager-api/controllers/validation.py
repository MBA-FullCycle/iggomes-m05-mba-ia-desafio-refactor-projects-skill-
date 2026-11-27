"""Validações de entrada comuns aos controllers."""
from errors.handlers import ValidationError

INVALID_DATA_MESSAGE = "Dados inválidos"


def require_object(data, allow_empty=False):
    """Garante que o corpo é um objeto JSON (e não vazio, salvo allow_empty)."""
    if not isinstance(data, dict) or (not data and not allow_empty):
        raise ValidationError(INVALID_DATA_MESSAGE)
    return data


def is_integer(value):
    return isinstance(value, int) and not isinstance(value, bool)


def is_optional_text(value):
    return value is None or isinstance(value, str)


def parse_int_param(raw, name):
    """Converte parâmetro de query string em inteiro; vazio vira None."""
    if not raw:
        return None
    try:
        return int(raw)
    except ValueError:
        raise ValidationError(f"Parâmetro {name} inválido") from None
