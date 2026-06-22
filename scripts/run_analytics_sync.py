import asyncio
import logging
from sqlalchemy import select, func, update, text
from database.connection import AsyncSessionLocal
from database.models.company import Company
from database.models.expense import Expense
from database.models.politician import Politician

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def sync_company_metrics():
    logger.info("Starting Company Analytics Sync...")
    
    async with AsyncSessionLocal() as session:
        # Group metrics from expenses
        stmt = (
            select(
                Expense.cnpj,
                func.sum(Expense.valor).label("total"),
                func.count(Expense.id).label("qtde_transacoes"),
                func.count(func.distinct(Expense.politician_id)).label("qtde_parlamentares"),
                func.min(Expense.ano).label("primeiro_ano"),
                func.max(Expense.ano).label("ultimo_ano")
            )
            .where(Expense.cnpj != None)
            .group_by(Expense.cnpj)
        )
        res = await session.execute(stmt)
        metrics = res.all()
        
        logger.info(f"Found {len(metrics)} companies with expenses to sync.")
        
        for m in metrics:
            cnpj = m.cnpj
            if len(cnpj) != 14:
                continue
                
            total = m.total or 0.0
            qtd_transacoes = m.qtde_transacoes or 0
            qtd_parl = m.qtde_parlamentares or 0
            anos_ativos = f"{m.primeiro_ano}-{m.ultimo_ano}" if m.primeiro_ano != m.ultimo_ano else str(m.primeiro_ano)
            
            # Additional logic to count senators vs deputies
            dep_stmt = (
                select(func.count(func.distinct(Expense.politician_id)))
                .join(Politician, Politician.id == Expense.politician_id)
                .where(Expense.cnpj == cnpj)
                .where(Politician.tipo_parlamentar == "FEDERAL_DEPUTY")
            )
            sen_stmt = (
                select(func.count(func.distinct(Expense.politician_id)))
                .join(Politician, Politician.id == Expense.politician_id)
                .where(Expense.cnpj == cnpj)
                .where(Politician.tipo_parlamentar == "SENATOR")
            )
            
            qtd_deputados = (await session.execute(dep_stmt)).scalar_one() or 0
            qtd_senadores = (await session.execute(sen_stmt)).scalar_one() or 0
            
            # Fetch Categories
            cat_stmt = (
                select(Expense.categoria, func.sum(Expense.valor))
                .where(Expense.cnpj == cnpj)
                .group_by(Expense.categoria)
            )
            cat_res = await session.execute(cat_stmt)
            categories = {row[0]: float(row[1]) for row in cat_res.all()}
            
            # Update Company
            upd_stmt = (
                update(Company)
                .where(Company.cnpj == cnpj)
                .values(
                    valor_total_recebido=float(total),
                    quantidade_transacoes=qtd_transacoes,
                    quantidade_parlamentares=qtd_parl,
                    qtd_deputados=qtd_deputados,
                    qtd_senadores=qtd_senadores,
                    anos_ativos=anos_ativos,
                    categorias_de_despesa=categories
                )
            )
            await session.execute(upd_stmt)
            
        await session.commit()
        logger.info("Company Analytics Sync Complete!")

if __name__ == "__main__":
    asyncio.run(sync_company_metrics())
