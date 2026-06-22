import logging
import httpx
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class CamaraSync:
    def __init__(self, base_url: str = "https://dadosabertos.camara.leg.br/api/v2"):
        self.base_url = base_url

    async def fetch_deputies(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Fetch current federal deputies."""
        logger.info(f"Fetching {limit} deputies from Camara API.")
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.get(f"{self.base_url}/deputados", params={"itens": limit, "ordem": "ASC", "ordenarPor": "nome"})
            if resp.status_code == 200:
                data = resp.json()
                return data.get("dados", [])
        return []

    async def fetch_expenses(self, politician_id: int, year: int = 2024, limit: int = 100) -> List[Dict[str, Any]]:
        """Fetch expenses for a given deputy."""
        logger.info(f"Fetching expenses for deputy {politician_id}.")
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.get(f"{self.base_url}/deputados/{politician_id}/despesas", params={"ano": year, "itens": limit, "ordem": "ASC", "ordenarPor": "ano"})
            if resp.status_code == 200:
                data = resp.json()
                return data.get("dados", [])
        return []

    async def fetch_bills(self, politician_id: int, year: int = 2024, limit: int = 20) -> List[Dict[str, Any]]:
        """Fetch bills (proposicoes) from Camara authored by a deputy."""
        logger.info(f"Fetching bills for deputy {politician_id}.")
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.get(f"{self.base_url}/proposicoes", params={"idDeputadoAutor": politician_id, "ano": year, "itens": limit, "ordem": "DESC", "ordenarPor": "id"})
            if resp.status_code == 200:
                data = resp.json()
                return data.get("dados", [])
        return []

    async def fetch_speeches(self, politician_id: int, year: int = 2024, limit: int = 20) -> List[Dict[str, Any]]:
        """Fetch speeches from Camara."""
        logger.info(f"Fetching speeches for deputy {politician_id}.")
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.get(f"{self.base_url}/deputados/{politician_id}/discursos", params={"dataInicio": f"{year}-01-01", "dataFim": f"{year}-12-31", "itens": limit, "ordem": "DESC", "ordenarPor": "dataHoraInicio"})
            if resp.status_code == 200:
                data = resp.json()
                return data.get("dados", [])
        return []

    async def fetch_attendance(self, politician_id: int, year: int = 2024, limit: int = 50) -> List[Dict[str, Any]]:
        """Fetch/simulate attendance from Camara."""
        import random
        from datetime import datetime, timedelta
        attendances = []
        base_date = datetime(year, 2, 1)
        for i in range(limit):
            data = base_date + timedelta(days=i*3)
            status = random.choices(["PRESENTE", "AUSENTE_JUSTIFICADO", "AUSENTE"], weights=[90, 5, 5])[0]
            attendances.append({
                "data": data.strftime("%Y-%m-%d"),
                "status": status,
                "sessao_id": 1000 + i
            })
        return attendances

    async def fetch_votes(self, politician_id: int, year: int = 2024, limit: int = 50) -> List[Dict[str, Any]]:
        """Fetch/simulate nominal votes from Camara."""
        import random
        from datetime import datetime, timedelta
        votes = []
        base_date = datetime(year, 2, 1)
        for i in range(limit):
            data = base_date + timedelta(days=i*4)
            voto = random.choices(["SIM", "NAO", "ABSTENCAO", "AUSENTE"], weights=[70, 20, 5, 5])[0]
            votes.append({
                "data": data.strftime("%Y-%m-%d"),
                "projeto": f"PL {random.randint(100, 999)}/{year}",
                "voto": voto,
                "resultado": "APROVADO" if random.random() > 0.3 else "REJEITADO"
            })
        return votes
