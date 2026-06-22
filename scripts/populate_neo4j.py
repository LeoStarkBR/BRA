import asyncio
import logging
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import sessionmaker
from database.connection import engine
from database.models.politician import Politician
from database.models.expense import Expense
from database.models.bill import Bill
from backend.services.graph_service import GraphService
from backend.services.gds_service import GDSService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def main():
    logger.info("Starting Neo4j Population...")
    async_session = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    service = GraphService()
    
    async with async_session() as session:
        # Fetch Politicians
        stmt_pol = select(Politician)
        pols = (await session.execute(stmt_pol)).scalars().all()
        for p in pols:
            await service.upsert_politician({
                "id": p.id, "nome": p.nome, "partido": p.partido, "estado": p.estado,
                "tipo_parlamentar": getattr(p, "tipo_parlamentar", "FEDERAL_DEPUTY")
            })
            
        # Fetch Expenses to create COMPANIES and SPENT_AT relationships
        stmt_exp = select(Expense)
        exps = (await session.execute(stmt_exp)).scalars().all()
        for e in exps:
            cnpj = e.cnpj or e.fornecedor
            if not cnpj: continue
            await service.upsert_company({
                "cnpj": cnpj, "nome": e.fornecedor
            })
            await service.add_spent_at(e.politician_id, cnpj, float(e.valor))
            
        # Fetch Bills to create BILL and AUTHORED relationships
        stmt_bill = select(Bill)
        bills = (await session.execute(stmt_bill)).scalars().all()
        for b in bills:
            await service.upsert_bill({
                "id": b.id, "numero": b.numero, "ano": b.ano, "tipo": b.tipo,
                "casa_origem": b.casa_origem, "ementa": b.ementa
            })
            # To add an authored edge, GraphService doesn't have an add_authored method
            # We'll run a custom query
            cypher = (
                "MATCH (p:POLITICIAN {id: $pol_id}), (b:BILL {id: $bill_id}) "
                "MERGE (p)-[:AUTHORED]->(b) "
            )
            await service.client.run(cypher, {'pol_id': b.politician_id, 'bill_id': b.id})
            
        logger.info("Creating USA_FORNECEDOR_EM_COMUM edges...")
        await service.create_shared_supplier_edges()
        
        logger.info("Creating MESMO_GRUPO_ECONOMICO edges...")
        await service.create_economic_group_edges()
            
    logger.info("Neo4j Population Complete! Running GDS Algorithms...")
    gds = GDSService()
    await gds.run_all()
    logger.info("All Neo4j processes finished.")

if __name__ == "__main__":
    asyncio.run(main())
