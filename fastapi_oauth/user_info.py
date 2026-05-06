from typing import TypedDict
from abc import abstractmethod
from abc import ABC

from fastapi.requests import Request

from .base import OAuthBase

class UserInfo(TypedDict):
    name: str
    email: str

class OAuth(OAuthBase, ABC):
    @abstractmethod
    async def get_user_info(self, request: Request) -> UserInfo: 
        ...
