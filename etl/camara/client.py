"""ETL client placeholder for Câmara data source."""
import httpx


class CamaraClient:
    """Simple HTTP client for Câmara APIs."""

    def __init__(self, base_url: str = "https://dadosabertos.camara.leg.br/api/v2") -> None:
        self.base_url = base_url
        self._client = httpx.AsyncClient()

    async def fetch_deputados(self) -> dict:
        resp = await self._client.get(f"{self.base_url}/deputados")
        resp.raise_for_status()
        return resp.json()
