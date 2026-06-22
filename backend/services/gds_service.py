import logging
from backend.core.neo4j import get_neo4j

logger = logging.getLogger(__name__)

class GDSService:
    def __init__(self, neo4j_client=None):
        self.client = neo4j_client or get_neo4j()

    async def run_pagerank(self) -> bool:
        """Run PageRank on the Politician network based on shared suppliers."""
        q_drop = "CALL gds.graph.drop('pagerank_graph', false) YIELD graphName"
        q_create = (
            "CALL gds.graph.project("
            "  'pagerank_graph', "
            "  'POLITICIAN', "
            "  { USES_SAME_SUPPLIER_AS: { orientation: 'UNDIRECTED', properties: 'valor_em_comum' } } "
            ") YIELD graphName"
        )
        q_run = (
            "CALL gds.pageRank.write('pagerank_graph', { "
            "  maxIterations: 20, "
            "  dampingFactor: 0.85, "
            "  relationshipWeightProperty: 'valor_em_comum', "
            "  writeProperty: 'pagerank_score' "
            "}) YIELD nodePropertiesWritten, ranIterations"
        )
        try:
            await self.client.run(q_drop)
            await self.client.run(q_create)
            await self.client.run(q_run)
            logger.info("PageRank execution complete.")
            return True
        except Exception as e:
            logger.error(f"Error running PageRank: {e}")
            return False

    async def run_louvain(self) -> bool:
        """Run Louvain Modularity to detect political communities/factions."""
        q_drop = "CALL gds.graph.drop('louvain_graph', false) YIELD graphName"
        q_create = (
            "CALL gds.graph.project("
            "  'louvain_graph', "
            "  'POLITICIAN', "
            "  { USES_SAME_SUPPLIER_AS: { orientation: 'UNDIRECTED', properties: 'valor_em_comum' } } "
            ") YIELD graphName"
        )
        q_run = (
            "CALL gds.louvain.write('louvain_graph', { "
            "  relationshipWeightProperty: 'valor_em_comum', "
            "  writeProperty: 'community_id' "
            "}) YIELD communityCount, modularity"
        )
        try:
            await self.client.run(q_drop)
            await self.client.run(q_create)
            res = await self.client.run(q_run)
            logger.info(f"Louvain execution complete. Found communities.")
            return True
        except Exception as e:
            logger.error(f"Error running Louvain: {e}")
            return False

    async def run_all(self):
        await self.run_pagerank()
        await self.run_louvain()
