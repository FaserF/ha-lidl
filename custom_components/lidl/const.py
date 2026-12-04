"""Constants for the Lidl Weekly Offers integration."""

DOMAIN = "lidl"
ATTRIBUTION = "Data provided by Lidl Plus API"
PLATFORMS = ["sensor", "button", "image"]

CONF_STORE_KEY = "store_key"
CONF_COUNTRY = "country"
CONF_LANGUAGE = "language"
CONF_UPDATE_INTERVAL = "update_interval"
CONF_REFRESH_TOKEN = "refresh_token"
CONF_AUTO_ACTIVATE_COUPONS = "auto_activate_coupons"
CONF_SKIP_SPECIAL_COUPONS = "skip_special_coupons"
CONF_FILTER_LOCAL_STORE = "filter_local_store"
CONF_CARD_NUMBER = "card_number"
CONF_PRODUCT_FILTERS = "product_filters"

DEFAULT_UPDATE_INTERVAL = 24  # hours
MIN_UPDATE_INTERVAL = 1  # hours
MAX_UPDATE_INTERVAL = 168  # hours (1 week)

# Auto-discovery
DISCOVERY_RADIUS_KM = 20.0

# Sensor attributes
ATTR_DISCOUNTS = "discounts"
ATTR_VALID_DATE = "valid_until"
ATTR_VALID_FROM = "valid_from"

# Standard BCP 47 language tags for Lidl Plus supported countries.
# Format: country_code (upper) -> Accept-Language value
_COUNTRY_LANGUAGE_MAP: dict[str, str] = {
    "AT": "de-AT",
    "BE": "nl-BE",
    "BG": "bg-BG",
    "CH": "de-CH",
    "CZ": "cs-CZ",
    "DE": "de-DE",
    "DK": "da-DK",
    "EE": "et-EE",
    "ES": "es-ES",
    "FI": "fi-FI",
    "FR": "fr-FR",
    "GB": "en-GB",
    "GR": "el-GR",
    "HR": "hr-HR",
    "HU": "hu-HU",
    "IE": "en-IE",
    "IT": "it-IT",
    "LT": "lt-LT",
    "LU": "fr-LU",
    "LV": "lv-LV",
    "NI": "en-GB",
    "NL": "nl-NL",
    "PL": "pl-PL",
    "PT": "pt-PT",
    "RO": "ro-RO",
    "SE": "sv-SE",
    "SI": "sl-SI",
    "SK": "sk-SK",
    "US": "en-US",
}

# Countries that use "com" as their TLD (lidl.com) instead of lidl.<cc>
_COUNTRY_TLD_OVERRIDES: dict[str, str] = {
    "US": "com",
    "GB": "com",
    "NI": "co.uk",
}

# Multilingual countries where users may pick a preferred UI/coupon language.
MULTILINGUAL_COUNTRIES: dict[str, list[str]] = {
    "BE": ["nl-BE", "fr-BE"],
    "CH": ["de-CH", "fr-CH", "it-CH"],
    "LU": ["fr-LU", "de-LU"],
}


def language_for_country(country: str, preferred: str | None = None) -> str:
    """Return the Accept-Language / language tag for a Lidl Plus country code."""
    if preferred and preferred.strip():
        return preferred.strip()
    country_upper = country.upper()
    if country_upper in _COUNTRY_LANGUAGE_MAP:
        return _COUNTRY_LANGUAGE_MAP[country_upper]
    cc = country_upper.lower()
    return f"{cc}-{country_upper}"


def tld_for_country(country: str) -> str:
    """Return the top-level domain for the Lidl website of a given country."""
    country_upper = country.upper()
    if country_upper in _COUNTRY_TLD_OVERRIDES:
        return _COUNTRY_TLD_OVERRIDES[country_upper]
    return country_upper.lower()
