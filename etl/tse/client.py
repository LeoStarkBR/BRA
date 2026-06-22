"""TSE Client for fetching campaign donors and assets (Stub)."""
import logging
from typing import Optional, Dict, Any, List

logger = logging.getLogger(__name__)

class TSEClient:
    def __init__(self):
        # Stub for future implementation
        pass

    async def get_donors(self, politician_cpf: str) -> List[Dict[str, Any]]:
        """Fetch donors for a given politician."""
        logger.info(f"TSE get_donors called for {politician_cpf} - currently a stub.")
        return []

    async def get_assets(self, politician_cpf: str) -> Optional[Dict[str, Any]]:
        """Fetch declared assets for a given politician."""
        logger.info(f"TSE get_assets called for {politician_cpf} - currently a stub.")
        return None
