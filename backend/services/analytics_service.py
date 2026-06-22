import math
from typing import Dict, Any, List
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from backend.core.neo4j import get_neo4j
from database.models.expense import Expense

class AnalyticsService:
    def __init__(self, neo4j_client=None):
        self.client = neo4j_client or get_neo4j()

    async def calculate_concentration(self, session: AsyncSession, politician_id: int) -> Dict[str, Any]:
        """Calculates the concentration of expenses for a single supplier."""
        # Total expenses
        total_stmt = select(func.sum(Expense.valor)).where(Expense.politician_id == politician_id)
        total_res = await session.execute(total_stmt)
        total = total_res.scalar() or 0.0

        if total == 0:
            return {"percentual_maior_fornecedor": 0, "classificacao": "Baixa concentração"}

        # Top supplier
        top_stmt = (
            select(Expense.fornecedor, func.sum(Expense.valor).label("total_supplier"))
            .where(Expense.politician_id == politician_id)
            .group_by(Expense.fornecedor)
            .order_by(desc("total_supplier"))
            .limit(1)
        )
        top_res = await session.execute(top_stmt)
        top_row = top_res.first()

        if not top_row:
            return {"percentual_maior_fornecedor": 0, "classificacao": "Baixa concentração"}

        top_fornecedor, top_valor = top_row
        percentual = (top_valor / total) * 100

        if percentual > 80:
            classificacao = "Muito alta"
        elif percentual > 50:
            classificacao = "Alta"
        elif percentual > 20:
            classificacao = "Média"
        else:
            classificacao = "Baixa concentração"

        return {
            "maior_fornecedor": top_fornecedor,
            "valor_fornecedor": float(top_valor),
            "percentual_maior_fornecedor": round(percentual, 2),
            "classificacao": classificacao
        }

    async def calculate_atypical_growth(self, session: AsyncSession, politician_id: int) -> Dict[str, Any]:
        """Calculates Z-Score of the current year's average monthly expense vs historical."""
        # Get monthly totals
        stmt = (
            select(Expense.ano, Expense.mes, func.sum(Expense.valor))
            .where(Expense.politician_id == politician_id)
            .group_by(Expense.ano, Expense.mes)
            .order_by(Expense.ano, Expense.mes)
        )
        res = await session.execute(stmt)
        rows = res.all()

        if not rows:
            return {"z_score": 0, "alerta": False, "mensagem": "Dados insuficientes"}

        history = []
        current_year_vals = []
        
        # We assume 2024 is the "current" year for the sake of the exercise
        current_year = 2024
        
        for ano, mes, valor in rows:
            if ano < current_year:
                history.append(float(valor))
            elif ano == current_year:
                current_year_vals.append(float(valor))

        if len(history) < 3 or len(current_year_vals) == 0:
            return {"z_score": 0, "alerta": False, "mensagem": "Histórico insuficiente para cálculo estatístico seguro"}

        mean_hist = sum(history) / len(history)
        variance = sum((x - mean_hist) ** 2 for x in history) / len(history)
        std_dev = math.sqrt(variance) if variance > 0 else 1.0

        current_mean = sum(current_year_vals) / len(current_year_vals)
        z_score = (current_mean - mean_hist) / std_dev
        
        percent_growth = ((current_mean - mean_hist) / mean_hist * 100) if mean_hist > 0 else 0

        alerta = z_score > 2.0 or percent_growth > 300  # More than 2 std devs or 300% growth
        
        return {
            "media_historica": round(mean_hist, 2),
            "media_atual": round(current_mean, 2),
            "z_score": round(z_score, 2),
            "crescimento_percentual": round(percent_growth, 2),
            "alerta": alerta,
            "mensagem": "Crescimento acima da média histórica" if alerta else "Crescimento dentro do esperado"
        }

    async def calculate_geographic_concentration(self, session: AsyncSession, politician_id: int) -> Dict[str, Any]:
        # Em uma implementação completa com CEPs, faríamos o group by cidade/estado
        # O banco atual PostgreSQL tem estado do fornecedor? Precisaríamos buscar do Neo4j
        cypher = (
            "MATCH (p:POLITICIAN {id: $pol_id})-[r:USA_EMPRESA]->(c:COMPANY) "
            "WITH c.cidade AS cidade, sum(r.amount) AS total "
            "WHERE cidade IS NOT NULL "
            "ORDER BY total DESC "
            "WITH collect({cidade: cidade, total: total}) AS cidades, sum(total) AS total_geral "
            "RETURN cidades, total_geral"
        )
        try:
            results = await self.client.run(cypher, {"pol_id": politician_id})
            if not results:
                return {"alerta": False}
            
            record = results[0]
            cidades = record.get("cidades", [])
            total_geral = record.get("total_geral", 0.0)
            
            if not cidades or total_geral == 0:
                return {"alerta": False}
                
            maior = cidades[0]
            pct = (maior["total"] / total_geral) * 100
            
            return {
                "cidade_principal": maior["cidade"],
                "percentual": round(pct, 2),
                "alerta": pct > 90
            }
        except Exception:
            return {"alerta": False}

    async def get_attention_indicators(self, session: AsyncSession, politician_id: int, year: int = None) -> Dict[str, Any]:
        """Gera o 'Score de Atenção' com base nas métricas permitidas."""
        concentration = await self.calculate_concentration(session, politician_id)
        growth = await self.calculate_atypical_growth(session, politician_id)
        geo = await self.calculate_geographic_concentration(session, politician_id)
        
        score = 0
        justificativas = []
        
        if concentration.get("percentual_maior_fornecedor", 0) > 70:
            score += 30
            justificativas.append("Alta concentração de gastos em um único fornecedor (>70%).")
        elif concentration.get("percentual_maior_fornecedor", 0) > 50:
            score += 15
            justificativas.append("Concentração significativa de gastos em um único fornecedor (>50%).")
            
        if growth.get("alerta"):
            score += 30
            justificativas.append(f"Forte crescimento de despesas ({growth['crescimento_percentual']}% acima da média histórica).")
            
        if geo.get("alerta"):
            score += 20
            justificativas.append(f"Mais de 90% dos gastos concentrados em uma única cidade ({geo['cidade_principal']}).")
            
        # Determinar grau
        if score > 60:
            grau = "Elevado"
        elif score > 30:
            grau = "Moderado"
        else:
            grau = "Baixo"
            if not justificativas:
                justificativas.append("Nenhuma anomalia estatística detectada nas métricas avaliadas.")

        return {
            "score_atencao": min(score, 100),
            "grau": grau,
            "justificativas": justificativas,
            "metricas": {
                "concentracao": concentration,
                "crescimento": growth,
                "geografica": geo
            },
            "aviso_legal": "O sistema jamais sugere corrupção ou fraude. Toda análise é baseada em métricas estatísticas objetivas e concentrações calculadas automaticamente. As conclusões pertencem exclusivamente ao usuário."
        }

    async def get_global_recurrence(self) -> List[Dict[str, Any]]:
        """Recorrência de Empresa (Qtd de parlamentares que utilizaram o mesmo fornecedor)"""
        cypher = (
            "MATCH (p:POLITICIAN)-[r:USA_EMPRESA]->(c:COMPANY) "
            "WITH c, count(DISTINCT p) as qtd_parlamentares, sum(r.amount) as total "
            "WHERE qtd_parlamentares > 1 "
            "ORDER BY qtd_parlamentares DESC "
            "LIMIT 50 "
            "RETURN c.razao_social as empresa, c.cnpj as cnpj, qtd_parlamentares, total"
        )
        results = await self.client.run(cypher)
        out = []
        for rec in results:
            qtd = rec["qtd_parlamentares"]
            if qtd >= 20:
                faixa = "20+ parlamentares"
            elif qtd >= 5:
                faixa = "5-20 parlamentares"
            else:
                faixa = "2-5 parlamentares"
                
            out.append({
                "empresa": rec["empresa"],
                "cnpj": rec["cnpj"],
                "qtd_parlamentares": qtd,
                "faixa": faixa,
                "total_recebido": round(rec["total"], 2)
            })
        return out

    async def project_gds_graph(self) -> bool:
        """Inicializa ou atualiza a projeção do GDS na memória do Neo4j."""
        drop_query = "CALL gds.graph.drop('analytics_graph', false) YIELD graphName"
        try:
            await self.client.run(drop_query)
        except Exception:
            pass
            
        project_query = (
            "CALL gds.graph.project("
            "  'analytics_graph', "
            "  ['POLITICIAN', 'COMPANY'], "
            "  { "
            "    USA_EMPRESA: { orientation: 'UNDIRECTED', properties: 'amount' }, "
            "    USA_FORNECEDOR_EM_COMUM: { orientation: 'UNDIRECTED', properties: 'weight' }, "
            "    MESMO_GRUPO_ECONOMICO: { orientation: 'UNDIRECTED' } "
            "  } "
            ") YIELD graphName, nodeCount, relationshipCount"
        )
        try:
            res = await self.client.run(project_query)
            return len(res) > 0
        except Exception as e:
            print(f"GDS Projection Error: {e}")
            return False

    async def run_centrality(self) -> Dict[str, Any]:
        """Executa PageRank e Degree Centrality via Neo4j GDS."""
        await self.project_gds_graph()
        
        pr_query = (
            "CALL gds.pageRank.stream('analytics_graph', { relationshipWeightProperty: 'amount' }) "
            "YIELD nodeId, score "
            "RETURN gds.util.asNode(nodeId).nome AS politician_name, "
            "       gds.util.asNode(nodeId).razao_social AS company_name, "
            "       score "
            "ORDER BY score DESC LIMIT 10"
        )
        results = await self.client.run(pr_query)
        
        central_nodes = []
        for r in results:
            name = r["politician_name"] or r["company_name"] or "Unknown"
            central_nodes.append({"nome": name, "pagerank_score": round(r["score"], 4)})
            
        return {"top_centralidade": central_nodes}

    async def run_louvain(self) -> Dict[str, Any]:
        """Detecta comunidades naturais via Louvain no Neo4j GDS."""
        await self.project_gds_graph()
        
        lv_query = (
            "CALL gds.louvain.stream('analytics_graph', { relationshipWeightProperty: 'amount' }) "
            "YIELD nodeId, communityId "
            "WITH communityId, collect(gds.util.asNode(nodeId).nome) AS nomes, "
            "     collect(gds.util.asNode(nodeId).razao_social) as empresas "
            "WITH communityId, [x IN nomes WHERE x IS NOT NULL] AS limpo_nomes, "
            "     [x IN empresas WHERE x IS NOT NULL] AS limpo_empresas "
            "WHERE size(limpo_nomes) > 0 AND size(limpo_empresas) > 0 "
            "RETURN communityId, limpo_nomes[0..3] as amostra_politicos, "
            "       limpo_empresas[0..3] as amostra_empresas, "
            "       size(limpo_nomes) + size(limpo_empresas) AS tamanho "
            "ORDER BY tamanho DESC LIMIT 5"
        )
        results = await self.client.run(lv_query)
        
        comunidades = []
        for r in results:
            comunidades.append({
                "community_id": r["communityId"],
                "tamanho": r["tamanho"],
                "politicos_amostra": r["amostra_politicos"],
                "empresas_amostra": r["amostra_empresas"]
            })
            
        return {"comunidades": comunidades}
