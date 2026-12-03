import os

from dotenv import load_dotenv

load_dotenv()

# Sample instance from the original exercise. It is often offline (HTTP 404).
# CI never falls back to it: set SERVER_URL (or URBAN_ROUTES_URL) explicitly.
_SAMPLE_URL = (
    "https://cnt-6c0a83b5-8f45-4d4b-ae50-0537ddd748f7.containerhub.tripleten-services.com/?lng=pt"
)


def _ci_enabled():
    return os.getenv("CI", "").strip().lower() in {"1", "true", "yes"}


def resolve_urban_routes_url():
    """Return the Urban Routes base URL.

    SERVER_URL is the CI setting (repository variable or secret).
    URBAN_ROUTES_URL is the local .env name. The first value that is set wins.
    Outside CI, the sample URL is used when neither variable is set.
    """
    for name in ("SERVER_URL", "URBAN_ROUTES_URL"):
        value = os.getenv(name, "").strip()
        if value:
            return value
    if _ci_enabled():
        return ""
    return _SAMPLE_URL


URBAN_ROUTES_URL = resolve_urban_routes_url()
ADDRESS_FROM = os.getenv("ADDRESS_FROM", "East 2nd Street, 601")
ADDRESS_TO = os.getenv("ADDRESS_TO", "1300 1st St")
PHONE_NUMBER = os.getenv("PHONE_NUMBER", "+11231231212")
CARD_NUMBER = os.getenv("CARD_NUMBER", "1234 5678 9100")
CARD_CODE = os.getenv("CARD_CODE", "1111")
MESSAGE_FOR_DRIVER = os.getenv("MESSAGE_FOR_DRIVER", "Please, stop in the Juices bar")
