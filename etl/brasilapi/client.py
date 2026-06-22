"""BrasilAPI Client for fetching Company data and QSA."""
import httpx
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class BrasilAPIClient:
    def __init__(self, base_url: str = "https://brasilapi.com.br/api"):
        self.base_url = base_url
        # Rate limits apply, consider a local cache or retry logic in production
        self.client = httpx.AsyncClient(base_url=self.base_url, timeout=10.0)

    async def get_cnpj(self, cnpj: str) -> Optional[Dict[str, Any]]:
        """Fetch CNPJ data including QSA (Quadro Societário)."""
        clean_cnpj = ''.join(filter(str.isdigit, cnpj))
        if len(clean_cnpj) != 14:
            return None
            
        try:
            response = await self.client.get(f"/cnpj/v1/{clean_cnpj}")
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                logger.warning(f"CNPJ {clean_cnpj} not found in BrasilAPI.")
            else:
                logger.error(f"BrasilAPI error {response.status_code} for CNPJ {clean_cnpj}")
        except httpx.RequestError as e:
            logger.error(f"Request error fetching CNPJ {clean_cnpj}: {e}")
            
        return None

    async def close(self):
        await self.client.aclose()
