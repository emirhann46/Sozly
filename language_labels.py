"""Turkish display names for the translation catalog shared by GTK and Qt."""

_NAMES = {
    "ar": "Arapça", "az": "Azerbaycanca", "bg": "Bulgarca", "bn": "Bengalce",
    "ca": "Katalanca", "cs": "Çekçe", "da": "Danca", "de": "Almanca",
    "el": "Yunanca", "en": "İngilizce", "eo": "Esperanto", "es": "İspanyolca",
    "et": "Estonca", "eu": "Baskça", "fa": "Farsça", "fi": "Fince",
    "fr": "Fransızca", "ga": "İrlandaca", "gl": "Galiçyaca", "he": "İbranice",
    "hi": "Hintçe", "hu": "Macarca", "id": "Endonezce", "it": "İtalyanca",
    "ja": "Japonca", "ko": "Korece", "ky": "Kırgızca", "lt": "Litvanca",
    "lv": "Letonca", "ms": "Malayca", "nb": "Norveççe", "nl": "Felemenkçe",
    "pb": "Portekizce (Brezilya)", "pl": "Lehçe", "pt": "Portekizce",
    "ro": "Rumence", "ru": "Rusça", "sk": "Slovakça", "sl": "Slovence",
    "sq": "Arnavutça", "sv": "İsveççe", "sw": "Svahili", "th": "Tayca",
    "tl": "Tagalogca", "tr": "Türkçe", "uk": "Ukraynaca", "ur": "Urduca",
    "vi": "Vietnamca", "zh": "Çince", "zt": "Çince (Geleneksel)",
}


def tr_name(code: str) -> str:
    """Keep unrecognized language codes legible after a catalog refresh."""
    return _NAMES.get(code.lower(), code.upper())


def turkish_languages(items, query=""):
    """Search by localized name, upstream name or code in a Turkish interface."""
    def fold(value):
        return value.casefold().replace("i\u0307", "i").replace("ı", "i")

    needle = fold(query.strip())
    labels = [(code, tr_name(code)) for code, upstream in items
              if any(needle in fold(value) for value in (code, upstream, tr_name(code)))]
    return sorted(labels, key=lambda item: fold(item[1]))
