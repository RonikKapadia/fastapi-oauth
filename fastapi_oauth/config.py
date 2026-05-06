from datetime import timedelta
from typing import Literal

COOKIE_KEY = "OAUTH_STATE"
COOKIE_TTL = timedelta(minutes=10)
COOKIE_SECURE = True
COOKIE_SAMESITE:Literal["lax", "strict", "none"] = "lax"