from typing import List, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from database.connection import get_session
from database.models.company import Company
from database.models.expense import Expense
from backend.core.neo4j import get_neo4j

router = APIRouter(prefix="/companies", tags=["companies"])

@router.get("/")
async def list_companies(
    page: int = Query(1, ge=1),
    size: int = Query(15, le=100),
    q: Optional[str] = None,
    order_by: Optional[str] = Query("total_recebido_desc"),
    session: AsyncSession = Depends(get_session)
):
    stmt = select(Company)
    if q:
        search_term = f"%{q}%"
        stmt = stmt.where((Company.nome.ilike(search_term)) | (Company.cnpj.ilike(search_term)) | (Company.nome_fantasia.ilike(search_term)))
    
    # Sorting
    if order_by == "total_recebido_desc":
        stmt = stmt.order_by(desc(Company.valor_total_recebido))
    elif order_by == "transacoes_desc":
        stmt = stmt.order_by(desc(Company.quantidade_transacoes))
    elif order_by == "parlamentares_desc":
        stmt = stmt.order_by(desc(Company.quantidade_parlamentares))
        
    skip = (page - 1) * size
    
    total_stmt = select(func.count(Company.id))
    if q:
        total_stmt = total_stmt.where((Company.nome.ilike(search_term)) | (Company.cnpj.ilike(search_term)) | (Company.nome_fantasia.ilike(search_term)))
    total = (await session.execute(total_stmt)).scalar()
        
    stmt = stmt.offset(skip).limit(size)
    res = await session.execute(stmt)
    companies = res.scalars().all()
    
    return {
        "items": [
            {
                "cnpj": c.cnpj,
                "nome": c.nome,
                "nome_fantasia": c.nome_fantasia,
                "estado": c.estado,
                "atividade_principal": c.atividade_principal,
                "total_recebido": c.valor_total_recebido,
                "quantidade_transacoes": c.quantidade_transacoes,
                "quantidade_parlamentares": c.quantidade_parlamentares
            }
            for c in companies
        ],
        "total": total,
        "page": page,
        "size": size
    }

@router.get("/{cnpj}")
async def get_company_details(cnpj: str, session: AsyncSession = Depends(get_session)):
    stmt = select(Company).where(Company.cnpj == cnpj)
    c = (await session.execute(stmt)).scalars().first()
    if not c:
        raise HTTPException(status_code=404, detail="Company not found")
        
    # Get top politicians who spent here
    exp_stmt = (
        select(Expense.politician_id, func.sum(Expense.valor).label("total"))
        .where(Expense.cnpj == cnpj)
        .group_by(Expense.politician_id)
        .order_by(desc("total"))
        .limit(10)
    )
    exp_res = await session.execute(exp_stmt)
    top_politicians = [{"politician_id": row[0], "total_spent": float(row[1])} for row in exp_res.all()]
    
    return {
        "cnpj": c.cnpj,
        "nome": c.nome,
        "nome_fantasia": c.nome_fantasia,
        "estado": c.estado,
        "cidade": c.cidade,
        "atividade_principal": c.atividade_principal,
        "cnae": c.cnae,
        "data_abertura": c.data_abertura,
        "capital_social": c.capital_social,
        "valor_total_recebido": c.valor_total_recebido,
        "quantidade_transacoes": c.quantidade_transacoes,
        "quantidade_parlamentares": c.quantidade_parlamentares,
        "qtd_deputados": c.qtd_deputados,
        "qtd_senadores": c.qtd_senadores,
        "anos_ativos": c.anos_ativos,
        "categorias_de_despesa": c.categorias_de_despesa,
        "qsa": c.qsa,
        "top_politicians": top_politicians
    }

@router.get("/{cnpj}/network")
async def get_company_network(cnpj: str):
    neo4j = get_neo4j()
    q = (
        "MATCH (p:POLITICIAN)-[r:SPENT_AT]->(c:COMPANY {cnpj: $cnpj}) "
        "OPTIONAL MATCH (p)-[r2:USES_SAME_SUPPLIER_AS]-(p2:POLITICIAN)-[:SPENT_AT]->(c) "
        "RETURN p.nome AS politician, p.partido AS party, p.estado AS state, r.valor_total AS amount_spent, "
        "       collect({related_politician: p2.nome, valor_comum: r2.valor_em_comum}) AS relationships"
    )
    try:
        res = await neo4j.run(q, {'cnpj': cnpj})
        return {"network": res}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
