from fastapi.requests import Request

from .user_info import OAuth, UserInfo

class MicrosoftOAuth(OAuth):
    def __init__(
        self,
        client_id: str,
        client_secret: str,
        redirect_uri: str,
    ):
        super().__init__(
            client_id=client_id,
            client_secret=client_secret,
            authorize_url="https://login.microsoftonline.com/common/oauth2/v2.0/authorize",
            access_token_url="https://login.microsoftonline.com/common/oauth2/v2.0/token",
            api_base_url="https://graph.microsoft.com/oidc",
            redirect_uri=redirect_uri,
            scope=["openid", "email", "profile"],
        )
    
    async def get_user_info(self, request: Request):
        # Retrieve access token
        access_token = await self.authorize_access_token(request)

        # Retrieve user info
        user_data: dict[str, str] = await self.retrieve(access_token, "userinfo")
        name = user_data["name"]
        email = user_data["email"]

        # Return user info
        return UserInfo(
            name=name,
            email=email
        )