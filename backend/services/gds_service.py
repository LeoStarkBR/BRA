"""Graph Data Science (GDS) service for computing centralities and communities."""
import logging
from backend.core.neo4j import get_neo4j

logger = logging.getLogger(__name__)

class GDSService:
    def __init__(self, neo4j_client=None):
        self.client = neo4j_client or get_neo4j()

    async def compute_pagerank(self):
        """Compute PageRank for nodes based on SPENT_AT relationships."""
        # Simple algorithm execution (assumes GDS plugin is available)
        cypher = """
        CALL gds.pageRank.write({
            nodeProjection: ['POLITICIAN', 'COMPANY'],
            relationshipProjection: 'SPENT_AT',
            writeProperty: 'pagerank'
        })
        YIELD nodePropertiesWritten, ranIterations
        RETURN nodePropertiesWritten, ranIterations
        """
        try:
            res = await self.client.run(cypher)
            logger.info(f"PageRank computed: {res}")
            return res
        except Exception as e:
            logger.error(f"Error computing PageRank: {e}")
            return None

    async def compute_louvain(self):
        """Compute communities using Louvain algorithm."""
        cypher = """
        CALL gds.louvain.write({
            nodeProjection: ['POLITICIAN', 'COMPANY'],
            relationshipProjection: {
                SPENT_AT: {
                    orientation: 'UNDIRECTED'
                }
            },
            writeProperty: 'community'
        })
        YIELD communityCount, modularity
        RETURN communityCount, modularity
        """
        try:
            res = await self.client.run(cypher)
            logger.info(f"Louvain computed: {res}")
            return res
        except Exception as e:
            logger.error(f"Error computing Louvain: {e}")
            return None

    async def compute_similarity(self):
        """Compute node similarity (Jaccard) between politicians based on shared companies."""
        cypher = """
        CALL gds.nodeSimilarity.stream({
            nodeProjection: ['POLITICIAN', 'COMPANY'],
            relationshipProjection: 'SPENT_AT'
        })
        YIELD node1, node2, similarity
        WHERE gds.util.asNode(node1):POLITICIAN AND gds.util.asNode(node2):POLITICIAN AND similarity > 0.5
        RETURN gds.util.asNode(node1).nome AS p1, gds.util.asNode(node2).nome AS p2, similarity
        ORDER BY similarity DESC
        LIMIT 20
        """
        try:
            res = await self.client.run(cypher)
            return res
        except Exception as e:
            logger.error(f"Error computing Similarity: {e}")
            return []
