"""Alert Service for detecting anomalies in the graph database."""
import logging
from backend.core.neo4j import get_neo4j

logger = logging.getLogger(__name__)

class AlertService:
    def __init__(self, neo4j_client=None):
        self.client = neo4j_client or get_neo4j()

    async def check_concentration_alerts(self):
        """Detect politicians concentrating more than 40% of their expenses in a single company."""
        cypher = """
        MATCH (p:POLITICIAN)-[r:SPENT_AT]->(c:COMPANY)
        WITH p, sum(r.amount) as total_spent
        MATCH (p)-[r2:SPENT_AT]->(c2:COMPANY)
        WITH p, c2, r2.amount as spent, total_spent
        WHERE (spent / total_spent) > 0.40 AND total_spent > 10000
        RETURN p.nome AS politician, c2.nome_fantasia AS company, spent, total_spent, (spent / total_spent) AS percentage
        """
        try:
            results = await self.client.run(cypher)
            logger.info(f"Found {len(results)} concentration alerts.")
            return results
        except Exception as e:
            logger.error(f"Error checking concentration alerts: {e}")
            return []

    async def check_shared_partners(self):
        """Detect companies that share partners and receive funds from the same politician."""
        cypher = """
        MATCH (p:POLITICIAN)-[:SPENT_AT]->(c1:COMPANY)-[:HAS_PARTNER]->(person:PERSON)<-[:HAS_PARTNER]-(c2:COMPANY)<-[:SPENT_AT]-(p)
        WHERE id(c1) < id(c2)
        RETURN p.nome AS politician, person.nome AS partner, c1.cnpj AS company1, c2.cnpj AS company2
        LIMIT 50
        """
        try:
            results = await self.client.run(cypher)
            logger.info(f"Found {len(results)} shared partner alerts.")
            return results
        except Exception as e:
            logger.error(f"Error checking shared partners: {e}")
            return []
