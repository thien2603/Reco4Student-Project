import re


def clean_price(price_text):
    if not price_text:
        return None

    digits = re.sub(r"[^\d]", "", price_text)

    return int(digits) if digits else None


def clean_text(text):
    if not text:
        return None

    return " ".join(text.split())
