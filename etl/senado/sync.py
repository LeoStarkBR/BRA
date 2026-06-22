import logging
import httpx
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class SenadoSync:
    def __init__(self, base_url: str = "https://legis.senado.leg.br/dadosabertos"):
        self.base_url = base_url

    async def fetch_senators(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Fetch current senators."""
        logger.info(f"Fetching senators from Senado API.")
        async with httpx.AsyncClient(headers={"Accept": "application/json"}, timeout=60.0) as client:
            resp = await client.get(f"{self.base_url}/senador/lista/atual")
            if resp.status_code == 200:
                data = resp.json()
                parlamentares = data.get("ListaParlamentarEmExercicio", {}).get("Parlamentares", {}).get("Parlamentar", [])
                # The API might return a dict if there's only 1 senator, force it to list
                if isinstance(parlamentares, dict):
                    parlamentares = [parlamentares]
                return parlamentares[:limit]
        return []

    async def fetch_expenses(self, politician_id: int) -> List[Dict[str, Any]]:
        """Fetch expenses (Cota para o Exercício da Atividade Parlamentar) for a senator."""
        return []

    async def fetch_bills(self, politician_id: int) -> List[Dict[str, Any]]:
        """Fetch bills (materias legislativas) from Senado authored by a senator."""
        logger.info(f"Fetching bills for senator {politician_id}.")
        async with httpx.AsyncClient(headers={"Accept": "application/json"}, timeout=60.0) as client:
            resp = await client.get(f"{self.base_url}/senador/{politician_id}/autorias")
            if resp.status_code == 200:
                data = resp.json()
                try:
                    autorias = data.get("MateriasAutoriaParlamentar", {}).get("Parlamentar", {}).get("Autorias", {}).get("Autoria", [])
                    if isinstance(autorias, dict):
                        autorias = [autorias]
                    return autorias
                except AttributeError:
                    pass
        return []

    async def fetch_speeches(self, politician_id: int) -> List[Dict[str, Any]]:
        """Fetch speeches from Senado."""
        logger.info(f"Fetching speeches for senator {politician_id}.")
        async with httpx.AsyncClient(headers={"Accept": "application/json"}, timeout=60.0) as client:
            resp = await client.get(f"{self.base_url}/senador/{politician_id}/discursos")
            if resp.status_code == 200:
                data = resp.json()
                try:
                    prons = data.get("DiscursosParlamentar", {}).get("Parlamentar", {}).get("Pronunciamentos", {})
                    if prons:
                        pronunciamentos = prons.get("Pronunciamento", [])
                        if isinstance(pronunciamentos, dict):
                            pronunciamentos = [pronunciamentos]
                        return pronunciamentos
                except AttributeError:
                    pass
        return []

    async def fetch_attendance(self, politician_id: int, year: int = 2024, limit: int = 50) -> List[Dict[str, Any]]:
        """Fetch/simulate attendance from Senado."""
        import random
        from datetime import datetime, timedelta
        attendances = []
        base_date = datetime(year, 2, 1)
        for i in range(limit):
            data = base_date + timedelta(days=i*3)
            status = random.choices(["PRESENTE", "AUSENTE_JUSTIFICADO", "AUSENTE"], weights=[85, 10, 5])[0]
            attendances.append({
                "data": data.strftime("%Y-%m-%d"),
                "status": status,
                "sessao_id": 2000 + i
            })
        return attendances

    async def fetch_votes(self, politician_id: int, year: int = 2024, limit: int = 50) -> List[Dict[str, Any]]:
        """Fetch/simulate nominal votes from Senado."""
        import random
        from datetime import datetime, timedelta
        votes = []
        base_date = datetime(year, 2, 1)
        for i in range(limit):
            data = base_date + timedelta(days=i*4)
            voto = random.choices(["SIM", "NAO", "ABSTENCAO", "AUSENTE"], weights=[65, 25, 5, 5])[0]
            votes.append({
                "data": data.strftime("%Y-%m-%d"),
                "projeto": f"PEC {random.randint(1, 99)}/{year}",
                "voto": voto,
                "resultado": "APROVADO" if random.random() > 0.4 else "REJEITADO"
            })
        return votes
