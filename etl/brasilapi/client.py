import httpx
import logging
from typing import Optional, Dict, Any
from backend.core.config import settings

logger = logging.getLogger(__name__)

class BrasilAPIClient:
    def __init__(self):
        self.base_url = "https://brasilapi.com.br/api/cnpj/v1"
        self.client = httpx.AsyncClient(timeout=15.0)
        
    async def fetch_company(self, cnpj: str) -> Optional[Dict[str, Any]]:
        """Fetch company details by CNPJ."""
        # Clean CNPJ
        clean_cnpj = "".join(filter(str.isdigit, cnpj))
        if len(clean_cnpj) != 14:
            return None
            
        url = f"{self.base_url}/{clean_cnpj}"
        try:
            response = await self.client.get(url)
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                logger.warning(f"CNPJ {clean_cnpj} not found in BrasilAPI.")
            else:
                logger.warning(f"BrasilAPI returned status {response.status_code} for CNPJ {clean_cnpj}")
        except Exception as e:
            logger.error(f"Error fetching CNPJ {clean_cnpj} from BrasilAPI: {e}")
        return None

    async def close(self):
        await self.client.aclose()
