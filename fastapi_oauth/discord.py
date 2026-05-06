from fastapi.requests import Request

from .user_info import OAuth, UserInfo

class DiscordOAuth(OAuth):
    def __init__(
        self,
        client_id: str,
        client_secret: str,
        redirect_uri: str,
    ):
        super().__init__(
            client_id=client_id,
            client_secret=client_secret,
            authorize_url="https://discord.com/api/oauth2/authorize",
            access_token_url="https://discord.com/api/oauth2/token",
            api_base_url="https://discord.com/api",
            redirect_uri=redirect_uri,
            scope='email',
        )
    
    async def get_user_info(self, request: Request):
        # Retrieve access token
        access_token = await self.authorize_access_token(request)

        # Retrieve user info
        user_data: dict[str, str] = await self.retrieve(access_token, "users/@me")
        name = user_data["username"]
        email = user_data["email"]

        # Return user info
        return UserInfo(
            name=name,
            email=email
        )
