# 🔐 FastAPI OAuth

<p align="center">
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/OAuth2-EB5424?style=for-the-badge&logo=auth0&logoColor=white" alt="OAuth2">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
</p>

<p align="center">
  <b>✨ Stateless OAuth2 for FastAPI with cookie-based state management ✨</b>
</p>

<p align="center">
  🚀 No sessions • 🔒 Secure • 📈 Horizontally scalable
</p>

## 🎯 What Makes This Special?

Traditional OAuth implementations store state in server-side sessions (middleware/database), making your server **stateful**:

| ❌ Stateful Approach                        | ✅ Stateless (This Library)  |
| ------------------------------------------ | --------------------------- |
| Requires sticky sessions or shared storage | No server-side state needed |
| Complex horizontal scaling                 | Effortless scaling 📈        |
| Database/memory overhead                   | Zero overhead 🪶             |
| Session management headaches               | HTTP-only cookies 🔒         |

**This library stores the OAuth state securely in HTTP-only cookies** — making your OAuth flow completely stateless!

## 🛡️ Security Features

| Feature                 | Protection                        |
| ----------------------- | --------------------------------- |
| 🔒 **HTTP-only cookies** | JavaScript can't access the state |
| 🔐 **Secure flag**       | HTTPS-only in production          |
| 🛡️ **SameSite=Lax**      | CSRF protection                   |
| ✅ **State validation**  | Prevents CSRF attacks             |
| ⏰ **10-minute expiry**  | Auto-expiring state cookies       |

## 📦 Installation

```bash
git clone https://github.com/RonikKapadia/fastapi-oauth.git
cd fastapi-oauth
pip install fastapi httpx uvicorn
```

## 🎬 Quick Start

```python
from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi_oauth import GoogleOAuth

app = FastAPI()

# 🔑 Initialize OAuth
google = GoogleOAuth(
    client_id="your-client-id.apps.googleusercontent.com",
    client_secret="your-client-secret",
    redirect_uri="http://localhost:8000/auth/callback"
)

# 🔗 Login endpoint
@app.get("/login")
def login():
    """Redirect user to Google for authentication"""
    return google.authorize_redirect()

# ✅ Callback endpoint
@app.get("/auth/callback")
async def callback(request: Request):
    """Handle OAuth callback and get user info"""
    user = await google.get_user_info(request)
    return {
        "message": f"👋 Welcome, {user['name']}!",
        "email": user['email']
    }
```

🎉 Navigate to `http://localhost:8000/login` and try it out!

## 📦 Supported Providers

| Provider        | Import                                     | Status        |
| --------------- | ------------------------------------------ | ------------- |
| 🔍 **Google**    | `from fastapi_oauth import GoogleOAuth`    | ✅ Ready       |
| 🐙 **GitHub**    | `from fastapi_oauth import GithubOAuth`    | ✅ Ready       |
| 🪟 **Microsoft** | `from fastapi_oauth import MicrosoftOAuth` | ✅ Ready       |
| 🎮 **Discord**   | `from fastapi_oauth import DiscordOAuth`   | ✅ Ready       |
| 🍎 **Apple**     | `from fastapi_oauth import AppleOAuth`     | 🚧 Coming Soon |

## ⚙️ Configuration

Customize cookie settings in [`fastapi_oauth/config.py`](fastapi_oauth/config.py:1):

```python
from datetime import timedelta
from typing import Literal

COOKIE_KEY = "OAUTH_STATE"           # 🍪 Cookie name
COOKIE_TTL = timedelta(minutes=10)   # ⏰ Expiry time
COOKIE_SECURE = True                 # 🔒 HTTPS only
COOKIE_SAMESITE: Literal["lax", "strict", "none"] = "lax"
```

## 📖 Usage Examples

### Multi Provider Complete App

```python
from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi_oauth import GoogleOAuth, GithubOAuth, DiscordOAuth
from fastapi_oauth.user_info import UserInfo

app = FastAPI(title="🔐 OAuth Demo")

# Initialize providers
google = GoogleOAuth(
    client_id="your-google-client-id",
    client_secret="your-google-client-secret",
    redirect_uri="http://localhost:8000/auth/google/callback"
)

github = GithubOAuth(
    client_id="your-github-client-id",
    client_secret="your-github-client-secret",
    redirect_uri="http://localhost:8000/auth/github/callback"
)

discord = DiscordOAuth(
    client_id="your-discord-client-id",
    client_secret="your-discord-client-secret",
    redirect_uri="http://localhost:8000/auth/discord/callback"
)

@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <h1>🔐 Choose Your Login</h1>
    <p>
        <a href="/auth/google"><button>🔍 Login with Google</button></a>
        <a href="/auth/github"><button>🐙 Login with GitHub</button></a>
        <a href="/auth/discord"><button>🎮 Login with Discord</button></a>
    </p>
    """

# 🔍 Google Routes
@app.get("/auth/google")
def login_google():
    return google.authorize_redirect()

@app.get("/auth/google/callback")
async def callback_google(request: Request):
    user: UserInfo = await google.get_user_info(request)
    return {
        "provider": "🔍 Google",
        "welcome": f"👋 Hello, {user['name']}!",
        "email": user['email']
    }

# 🐙 GitHub Routes
@app.get("/auth/github")
def login_github():
    return github.authorize_redirect()

@app.get("/auth/github/callback")
async def callback_github(request: Request):
    user: UserInfo = await github.get_user_info(request)
    return {
        "provider": "🐙 GitHub",
        "welcome": f"👋 Hello, {user['name']}!",
        "email": user['email']
    }

# 🎮 Discord Routes
@app.get("/auth/discord")
def login_discord():
    return discord.authorize_redirect()

@app.get("/auth/discord/callback")
async def callback_discord(request: Request):
    user: UserInfo = await discord.get_user_info(request)
    return {
        "provider": "🎮 Discord",
        "welcome": f"👋 Hello, {user['name']}!",
        "email": user['email']
    }
```

## 🚀 Advanced Usage

### 🎁 Access Full Token Payload

```python
@app.get("/auth/callback")
async def callback(request: Request):
    payload = await google.authorize_payload(request)
    return {
        "access_token": payload["access_token"],   # 🔑
        "token_type": payload["token_type"],       # "Bearer"
        "expires_in": payload["expires_in"],       # 3600
        "refresh_token": payload.get("refresh_token")  # 🔄 (if requested)
    }
```

### 🔑 Get Access Token Only

```python
@app.get("/auth/callback")
async def callback(request: Request):
    access_token = await google.authorize_access_token(request)
    # Use token to call APIs directly
    return {"token": access_token}
```

### 🌐 Fetch Custom API Data

```python
@app.get("/auth/callback")
async def callback(request: Request):
    access_token = await google.authorize_access_token(request)
    
    # Fetch any provider API endpoint
    user_data = await google.retrieve(access_token, "userinfo")
    # Or: emails = await google.retrieve(access_token, "user/emails")
    
    return user_data
```

### 🔧 Create Custom Provider

```python
from fastapi_oauth import OAuthBase
from fastapi.requests import Request

class LinkedInOAuth(OAuthBase):
    def __init__(self, client_id: str, client_secret: str, redirect_uri: str):
        super().__init__(
            client_id=client_id,
            client_secret=client_secret,
            authorize_url="https://www.linkedin.com/oauth/v2/authorization",
            access_token_url="https://www.linkedin.com/oauth/v2/accessToken",
            api_base_url="https://api.linkedin.com/v2",
            redirect_uri=redirect_uri,
            scope=["r_liteprofile", "r_emailaddress"]
        )
    
    async def get_user_info(self, request: Request):
        access_token = await self.authorize_access_token(request)
        data = await self.retrieve(access_token, "me")
        return {
            "name": data["localizedFirstName"] + " " + data["localizedLastName"],
            "email": data["email"]
        }
```

## 🔒 How It Works

### The Stateless Flow

```
┌─────────────┐
│  👤 User    │
└──────┬──────┘
       │ 1️⃣ Click "Login"
       ▼
┌─────────────┐     2️⃣ Generate UUID     ┌──────────────┐
│   🚀 App    │─────────────────────────▶│ 🍪 Cookie    │
│             │     3️⃣ Store state       │   (State)    │
│             │◀─────────────────────────│              │
└──────┬──────┘                          └──────────────┘
       │ 4️⃣ Redirect to Provider
       ▼
┌─────────────┐
│ 🔍 Google   │
│  /GitHub/   │
│ Microsoft/  │
│  Discord    │
└──────┬──────┘
       │ 5️⃣ User authenticates
       │ 6️⃣ Redirect back with code + state
       ▼
┌─────────────┐     7️⃣ Validate state    ┌──────────────┐
│   🚀 App    │◀────────────────────────▶│ 🍪 Cookie    │
│             │                          │   (Verify)   │
│             │     8️⃣ Exchange code     └──────────────┘
│             │◀────────────────────────▶ 🔑 Token
│             │
│             │     9️⃣ Fetch user info
│             │◀────────────────────────▶ 👤 User Data
└──────┬──────┘
       │ ✅ Return user info
       ▼
┌─────────────┐
│  👤 User    │  🎉 Logged in!
└─────────────┘
```

## 🌟 Production Checklist

- [x] 🔒 Set `COOKIE_SECURE = True`
- [x] 🔐 Store secrets in environment variables
- [x] 🗄️ Encrypt tokens at rest (if storing)
- [x] 🚦 Implement rate limiting
- [x] 📝 Log errors (never log credentials!)
- [x] 🌐 Use HTTPS everywhere

## 📄 License

MIT License - feel free to use this in your projects!