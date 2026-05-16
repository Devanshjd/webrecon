from abc import ABC, abstractmethod
import httpx

from .finding import Finding


class Module(ABC):
    name: str = "base"
    description: str = ""

    def __init__(self, client: httpx.AsyncClient):
        self.client = client

    @abstractmethod
    async def run(self, target: str) -> list[Finding]:
        ...
