def validate_name(value: str | None) -> str | None:
    """Валидация имени: strip + проверка на пустоту"""
    if value is None:
        return None
    value = value.strip()
    if not value:
        raise ValueError("Имя не может быть пустым")
    return value


def normalize_email(value: str | None) -> str | None:
    """Нормализация email: приведение к lowercase"""
    return value.lower() if value is not None else None
