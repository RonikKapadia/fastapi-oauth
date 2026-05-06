from uuid import uuid4
from urllib.parse import urlencode, urljoin
from typing import Literal

from fastapi.requests import Request
from fastapi.responses import RedirectResponse
import httpx

from .config import COOKIE_KEY, COOKIE_TTL, COOKIE_SECURE, COOKIE_SAMESITE

# OAuth Base
class OAuthBase:
    def __init__(
        self,
        client_id: str,
        authorize_url: str,
        access_token_url: str,
        redirect_uri: str,
        api_base_url: str | None = None,
        client_secret: str | None = None,
        scope: str | list[str] | None = None,
        extra_authorize_params: dict[str,str] | None = None,
    ):
        self.client_id = client_id
        self.client_secret = client_secret
        self.authorize_url = authorize_url
        self.access_token_url = access_token_url
        self.api_base_url = api_base_url
        self.redirect_uri = redirect_uri

        # Normalize scope
        if scope is None: self.scope: list[str] = []
        elif isinstance(scope, str): self.scope = [scope]
        else: self.scope = scope

        # Extra authorize kwargs
        self.extra_authorize_params = extra_authorize_params or {}

        # Cookie
        self.cookie_key = COOKIE_KEY
        self.cookie_ttl = COOKIE_TTL
        self.cookie_secure = COOKIE_SECURE
        self.cookie_samesite: Literal["lax", "strict", "none"] = COOKIE_SAMESITE

        if not self.cookie_secure:
            import warnings
            warnings.warn(
                "cookie_secure is False: the OAuth state cookie may be sent over plain HTTP. "
                "This is fine for local development, but in production you should set cookie_secure=True.",
                stacklevel=2
            )

    def authorize_redirect(self) -> RedirectResponse:
        # Generate state
        state = str(uuid4())

        # Create redirect URL
        params: dict[str, str] = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "response_type": "code",
            "state": state,
        }
        if self.scope: params["scope"] = " ".join(self.scope)
        for key, value in self.extra_authorize_params.items():
            if key not in params: params[key] = value
        redirect_url = f"{self.authorize_url}?{urlencode(params)}"

        # Create redirect response
        response = RedirectResponse(url=redirect_url, status_code=302)
        response.set_cookie(
            key=self.cookie_key,
            value=state,
            httponly=True,
            secure=self.cookie_secure,
            samesite=self.cookie_samesite,
            max_age=int(self.cookie_ttl.total_seconds()),
        )

        # Return redirect response
        return response
    
    # Retrieve payload
    async def authorize_payload(self, request: Request) -> dict[str, str]:
        # Get code
        code = request.query_params.get("code")
        if not code: raise Exception("Missing authorization code")

        # Get state
        state = request.query_params.get("state")
        if not state: raise Exception("Missing state")

        # Verify state
        if request.cookies.get(self.cookie_key) != state:
            raise Exception("Invalid state")

        # Get access token
        data = {
            "grant_type": "authorization_code",
            "client_id": self.client_id,
            "code": code,
            "redirect_uri": self.redirect_uri,
        }

        if self.client_secret is not None:
            data["client_secret"] = self.client_secret

        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.access_token_url,
                data=data,
                headers={"Accept": "application/json"},
            )

        # Check status code
        if response.status_code != 200:
            raise Exception("Failed to retrieve access token")

        # Check response
        payload: dict[str, str] = response.json()
        if "error" in payload: raise Exception(payload.get("error_description", payload["error"]))
        
        # Get access token
        if "access_token" not in payload: raise Exception("Invalid token response")
        if "token_type" not in payload: raise Exception("Invalid token response")
        if payload["token_type"].lower() != "bearer": raise Exception("Invalid access token")

        # Return payload
        return payload
    
    # Get access token
    async def authorize_access_token(self, request: Request) -> str:
        # Retrieve payload
        payload = await self.authorize_payload(request)

        # Get access token
        access_token = payload["access_token"]

        # Return access token
        return access_token

    # Retrieve data
    async def retrieve(self, access_token: str, attribute: str | None = None):
        # Check if api base url is set
        if self.api_base_url is None: raise Exception("API base url is not set")

        # Get url
        if attribute: url = urljoin(self.api_base_url + "/", attribute)
        else: url = self.api_base_url

        # Retrieve data
        async with httpx.AsyncClient() as client:
            response = await client.get(
                url,
                headers={"Authorization": f"Bearer {access_token}"}
            )

        # Check status code
        if response.status_code != 200:
            raise Exception(f"Failed to retrieve {attribute}")

        # Return data
        return response.json()