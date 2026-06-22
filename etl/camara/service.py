"""ETL service for Câmara: orchestrates client, mapper, validators and persistence."""
from typing import List, Optional
import logging

from etl.camara.client import CamaraClient
from etl.camara.mapper import map_deputado
from etl.camara.validators import DeputadoRaw, DeputadoMapped
from etl.camara.persistence import persist_deputados
from backend.services.graph_service import GraphService

logger = logging.getLogger(__name__)


class CamaraETLService:
    def __init__(self, client: Optional[CamaraClient] = None) -> None:
        self.client = client or CamaraClient()
        self.graph = GraphService()

    async def sync_deputados(self, session) -> int:
        """Full sync: download deputados, validate, map, persist and update graph. Returns count persisted."""
        raw = await self.client.fetch_deputados()
        dados = raw.get('dados') or raw.get('items') or []

        mapped_items: List[dict] = []
        for r in dados:
            try:
                validated = DeputadoRaw.model_validate(r)
            except Exception as exc:
                logger.warning('invalid deputado payload', exc_info=exc)
                continue
            m = map_deputado(validated.model_dump())
            try:
                mapped = DeputadoMapped.model_validate(m).model_dump()
            except Exception as exc:
                logger.warning('mapping validation failed', exc_info=exc)
                continue
            mapped_items.append(mapped)

        # persist into relational DB
        count = await persist_deputados(session, mapped_items)

        # update graph asynchronously (best-effort)
        for item in mapped_items:
            try:
                await self.graph.upsert_politician(item)
            except Exception:
                logger.exception('graph upsert failed for %s', item.get('id'))

        return count
