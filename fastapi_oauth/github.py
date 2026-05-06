from fastapi.requests import Request

from .user_info import OAuth, UserInfo

class GithubOAuth(OAuth):
    def __init__(
        self,
        client_id: str,
        client_secret: str,
        redirect_uri: str,
    ):
        super().__init__(
            client_id=client_id,
            client_secret=client_secret,
            authorize_url="https://github.com/login/oauth/authorize",
            access_token_url="https://github.com/login/oauth/access_token",
            api_base_url="https://api.github.com",
            redirect_uri=redirect_uri,
            scope="user:email",
        )
    
    async def get_user_info(self, request: Request) -> UserInfo:
        # Retrieve access token
        access_token = await self.authorize_access_token(request)

        # Retrieve user info
        user_data: dict[str, str] = await self.retrieve(access_token, "user")
        name = user_data["name"]

        # Retrieve user email
        email: str | None = user_data.get("email")
        if not email:
            email_data = await self.retrieve(access_token, "user/emails")
            email: str | None = next((e['email'] for e in email_data if e['primary'] and e['verified']), None)
        if not email: raise Exception("Failed to retrieve user email")

        # Return user info
        return UserInfo(
            name=name,
            email=email
        )

