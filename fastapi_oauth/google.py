from fastapi.requests import Request

from .user_info import OAuth, UserInfo

class GoogleOAuth(OAuth):
    def __init__(
        self,
        client_id: str,
        client_secret: str,
        redirect_uri: str,
    ):
        super().__init__(
            client_id=client_id,
            client_secret=client_secret,
            authorize_url="https://accounts.google.com/o/oauth2/v2/auth",
            access_token_url="https://oauth2.googleapis.com/token",
            api_base_url="https://openidconnect.googleapis.com/v1",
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