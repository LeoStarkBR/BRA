"""Graph service to ingest and query Neo4j graph from relational data."""
from typing import Optional, List, Dict, Any
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from backend.core.neo4j import get_neo4j
from database.models.politician import Politician
from database.models.expense import Expense
from database.models.bill import Bill


class GraphService:
    def __init__(self, neo4j_client=None):
        self.client = neo4j_client or get_neo4j()

    async def health(self) -> dict:
        try:
            rows = await self.client.run('RETURN 1 AS ok')
            return {'status': 'ok' if rows else 'unavailable'}
        except Exception:
            return {'status': 'unavailable'}

    async def upsert_politician(self, politician: dict) -> bool:
        """Upsert politician node."""
        tipo = politician.get('tipo_parlamentar', 'FEDERAL_DEPUTY')
        # Validate label to prevent Cypher injection
        if tipo not in ('FEDERAL_DEPUTY', 'SENATOR'):
            tipo = 'FEDERAL_DEPUTY'
            
        q = (
            f"MERGE (p:POLITICIAN:{tipo} {{id: $id}}) "
            "SET p.nome = $nome, p.partido = $partido, p.estado = $estado, "
            "    p.gastos_totais = $gastos_totais, p.quantidade_fornecedores = $quantidade_fornecedores, "
            "    p.indice_concentracao = $indice_concentracao, p.tipo_parlamentar = $tipo_parlamentar "
            "RETURN p"
        )
        params = {
            'id': politician.get('id'), 'nome': politician.get('nome'), 'partido': politician.get('partido'), 
            'estado': politician.get('estado'), 'gastos_totais': politician.get('gastos_totais', 0.0),
            'quantidade_fornecedores': politician.get('quantidade_fornecedores', 0),
            'indice_concentracao': politician.get('indice_concentracao', 0.0),
            'tipo_parlamentar': tipo
        }
        try:
            await self.client.run(q, params)
            return True
        except Exception as e:
            return False

    async def add_vote(self, politician_id: int, bill_id: int, vote_status: str) -> bool:
        q = (
            "MATCH (p:POLITICIAN {id: $pol_id}), (b:BILL {id: $bill_id}) "
            "MERGE (p)-[r:VOTED]->(b) "
            "SET r.voto = $voto "
        )
        try:
            await self.client.run(q, {'pol_id': politician_id, 'bill_id': bill_id, 'voto': vote_status})
            return True
        except Exception:
            return False

    async def add_attendance(self, politician_id: int, session_id: int, status: str) -> bool:
        q = (
            "MATCH (p:POLITICIAN {id: $pol_id}), (s:SESSION {id: $session_id}) "
            "MERGE (p)-[r:PRESENT_AT]->(s) "
            "SET r.status = $status "
        )
        try:
            await self.client.run(q, {'pol_id': politician_id, 'session_id': session_id, 'status': status})
            return True
        except Exception:
            return False

    async def add_speech(self, politician_id: int, speech_id: int) -> bool:
        q = (
            "MATCH (p:POLITICIAN {id: $pol_id}), (s:SPEECH {id: $speech_id}) "
            "MERGE (p)-[:MADE_SPEECH]->(s) "
        )
        try:
            await self.client.run(q, {'pol_id': politician_id, 'speech_id': speech_id})
            return True
        except Exception:
            return False

    async def add_amendment(self, politician_id: int, amendment_id: int) -> bool:
        q = (
            "MATCH (p:POLITICIAN {id: $pol_id}), (a:AMENDMENT {id: $amendment_id}) "
            "MERGE (p)-[:PROPOSED_AMENDMENT]->(a) "
        )
        try:
            await self.client.run(q, {'pol_id': politician_id, 'amendment_id': amendment_id})
            return True
        except Exception:
            return False

    async def upsert_company(self, company: dict) -> bool:
        q = (
            "MERGE (c:COMPANY {cnpj: $cnpj}) "
            "SET c.razao_social = $razao_social, c.nome_fantasia = $nome_fantasia, "
            "    c.natureza_juridica = $natureza_juridica, c.atividade_principal = $atividade_principal, "
            "    c.cnae = $cnae, c.capital_social = $capital_social, c.data_abertura = $data_abertura, "
            "    c.cidade = $cidade, c.estado = $estado, c.quantidade_parlamentares = $quantidade_parlamentares, "
            "    c.total_recebido = $total_recebido "
            "RETURN c"
        )
        params = {
            'cnpj': company.get('cnpj'), 'razao_social': company.get('razao_social') or company.get('nome'),
            'nome_fantasia': company.get('nome_fantasia'), 'natureza_juridica': company.get('natureza_juridica'),
            'atividade_principal': company.get('atividade_principal'), 'cnae': company.get('cnae'),
            'capital_social': company.get('capital_social', 0.0), 'data_abertura': company.get('data_abertura'),
            'cidade': company.get('cidade'), 'estado': company.get('estado'),
            'quantidade_parlamentares': company.get('quantidade_parlamentares', 0),
            'total_recebido': company.get('total_recebido', 0.0)
        }
        try:
            await self.client.run(q, params)
            return True
        except Exception:
            return False

    async def upsert_person(self, person: dict) -> bool:
        q = (
            "MERGE (p:PERSON {cpf_hash: $cpf_hash}) "
            "SET p.nome = $nome, p.tipo = $tipo "
            "RETURN p"
        )
        params = {'cpf_hash': person.get('cpf_hash'), 'nome': person.get('nome'), 'tipo': person.get('tipo', 'SOCIO')}
        try:
            await self.client.run(q, params)
            return True
        except Exception:
            return False

    async def add_spent_at(self, politician_id: int, cnpj: str, amount: float) -> bool:
        q = (
            "MATCH (p:POLITICIAN {id: $pol_id}), (c:COMPANY {cnpj: $cnpj}) "
            "MERGE (p)-[r:SPENT_AT]->(c) "
            "ON CREATE SET r.valor_total = $amount, r.quantidade_transacoes = 1 "
            "ON MATCH SET r.valor_total = r.valor_total + $amount, r.quantidade_transacoes = r.quantidade_transacoes + 1 "
            "RETURN r"
        )
        try:
            await self.client.run(q, {'pol_id': politician_id, 'cnpj': cnpj, 'amount': amount})
            return True
        except Exception:
            return False

    async def add_partner(self, cpf_hash: str, cnpj: str) -> bool:
        q = (
            "MATCH (p:PERSON {cpf_hash: $cpf_hash}), (c:COMPANY {cnpj: $cnpj}) "
            "MERGE (c)-[:HAS_PARTNER]->(p) "
            "MERGE (p)-[:PARTNER_OF]->(c) "
        )
        try:
            await self.client.run(q, {'cpf_hash': cpf_hash, 'cnpj': cnpj})
            return True
        except Exception:
            return False

    async def upsert_bill(self, bill: dict) -> bool:
        q = (
            "MERGE (b:BILL {id: $id}) "
            "SET b.numero = $numero, b.ano = $ano, b.tipo = $tipo, "
            "    b.casa_origem = $casa_origem, b.ementa = $ementa "
            "RETURN b"
        )
        params = {
            'id': bill.get('id'), 'numero': bill.get('numero'), 'ano': bill.get('ano'),
            'tipo': bill.get('tipo'), 'casa_origem': bill.get('casa_origem', 'CAMARA'),
            'ementa': bill.get('ementa')
        }
        try:
            await self.client.run(q, params)
            return True
        except Exception:
            return False

    async def upsert_session(self, session: dict) -> bool:
        q = (
            "MERGE (s:SESSION {id: $id}) "
            "SET s.tipo = $tipo, s.casa = $casa "
            "RETURN s"
        )
        try:
            await self.client.run(q, {'id': session.get('id'), 'tipo': session.get('tipo'), 'casa': session.get('casa')})
            return True
        except Exception:
            return False

    async def upsert_speech(self, speech: dict) -> bool:
        q = (
            "MERGE (s:SPEECH {id: $id}) "
            "SET s.tema = $tema, s.casa = $casa "
            "RETURN s"
        )
        try:
            await self.client.run(q, {'id': speech.get('id'), 'tema': speech.get('tema'), 'casa': speech.get('casa')})
            return True
        except Exception:
            return False

    async def upsert_amendment(self, amendment: dict) -> bool:
        q = (
            "MERGE (a:AMENDMENT {id: $id}) "
            "SET a.tipo = $tipo, a.ano = $ano, a.valor = $valor, a.estado = $estado "
            "RETURN a"
        )
        params = {
            'id': amendment.get('id'), 'tipo': amendment.get('tipo'), 'ano': amendment.get('ano'),
            'valor': amendment.get('valor', 0.0), 'estado': amendment.get('estado')
        }
        try:
            await self.client.run(q, params)
            return True
        except Exception:
            return False

    async def create_shared_supplier_edges(self) -> bool:
        """Create USES_SAME_SUPPLIER_AS between politicians sharing the same company."""
        q = (
            "MATCH (p1:POLITICIAN)-[r1:SPENT_AT]->(c:COMPANY)<-[r2:SPENT_AT]-(p2:POLITICIAN) "
            "WHERE p1.id < p2.id "
            "WITH p1, p2, count(c) as empresas_compartilhadas, sum(r1.valor_total + r2.valor_total) as valor_em_comum, "
            "sum(r1.quantidade_transacoes + r2.quantidade_transacoes) as quantidade_transacoes_em_comum "
            "MERGE (p1)-[r:USES_SAME_SUPPLIER_AS]->(p2) "
            "SET r.empresas_compartilhadas = empresas_compartilhadas, r.valor_em_comum = valor_em_comum, "
            "    r.quantidade_transacoes_em_comum = quantidade_transacoes_em_comum "
            "RETURN count(r)"
        )
        try:
            await self.client.run(q)
            return True
        except Exception:
            return False

    async def create_economic_group_edges(self) -> bool:
        """Create MESMO_GRUPO_ECONOMICO edges based on the first 8 digits of CNPJ."""
        q = (
            "MATCH (c1:COMPANY), (c2:COMPANY) "
            "WHERE c1.cnpj <> c2.cnpj AND substring(c1.cnpj, 0, 8) = substring(c2.cnpj, 0, 8) "
            "AND c1.cnpj < c2.cnpj "
            "MERGE (c1)-[r:MESMO_GRUPO_ECONOMICO]->(c2) "
            "RETURN count(r)"
        )
        try:
            await self.client.run(q)
            return True
        except Exception:
            return False

    async def get_graph(
        self, session: AsyncSession, politician_id: Optional[int] = None, 
        party: Optional[str] = None, state: Optional[str] = None, 
        category: Optional[str] = None, minimum_value: Optional[float] = None,
        depth: int = 2, limit: int = 50
    ) -> Dict[str, Any]:
        """Retrieve graph nodes and edges for Cytoscape.js visualization.
        
        Attempts to read from Neo4j first. Falls back to relational database queries if Neo4j is offline.
        """
        neo4j_health = await self.health()
        if neo4j_health.get('status') == 'ok':
            try:
                return await self._get_graph_neo4j(
                    politician_id=politician_id, party=party, state=state,
                    category=category, minimum_value=minimum_value,
                    depth=depth, limit=limit
                )
            except Exception:
                # Fallback to relational DB on query failure
                pass
        
        return await self._get_graph_relational(session, politician_id, limit)

    async def _get_graph_neo4j(
        self, politician_id: Optional[int], party: Optional[str] = None, state: Optional[str] = None,
        category: Optional[str] = None, minimum_value: Optional[float] = None,
        depth: int = 2, limit: int = 50
    ) -> Dict[str, Any]:
        nodes = []
        edges = []
        added_nodes = set()
        added_edges = set()

        def parse_node(node):
            n_id = str(node.id)
            if n_id not in added_nodes:
                labels = list(node.labels)
                label_type = labels[0] if labels else "UNKNOWN"
                name = node.get("nome") or node.get("label") or f"Node:{n_id}"
                nodes.append({
                    "data": {
                        "id": n_id,
                        "label": name,
                        "type": label_type,
                        "properties": dict(node)
                    }
                })
                added_nodes.add(n_id)

        if politician_id:
            # Query centered on a specific politician
            cypher = (
                "MATCH path = (p:POLITICIAN {id: $pol_id})-[r*1..2]-(n) "
                "RETURN path LIMIT $limit"
            )
            results = await self.client.run(cypher, {"pol_id": politician_id, "limit": limit})
            for record in results:
                path = record.get("path")
                if path:
                    for n in path.nodes:
                        parse_node(n)
                    for rel in path.relationships:
                        rel_id = str(rel.id)
                        if rel_id not in added_edges:
                            edges.append({
                                "data": {
                                    "id": rel_id,
                                    "source": str(rel.start_node.id),
                                    "target": str(rel.end_node.id),
                                    "label": rel.type,
                                    "properties": dict(rel)
                                }
                            })
                            added_edges.add(rel_id)
        else:
            # Cypher query to find companies connected to MULTIPLE politicians
            cypher = (
                "MATCH (p:POLITICIAN)-[r:USA_EMPRESA]->(c:COMPANY) "
                "WITH c, count(DISTINCT p) as p_count "
                "WHERE p_count > 1 "
                "ORDER BY p_count DESC "
                "LIMIT $limit "
                "MATCH path = (p:POLITICIAN)-[r2:USA_EMPRESA|USA_FORNECEDOR_EM_COMUM|MESMO_GRUPO_ECONOMICO]-(c) "
                "RETURN path"
            )
            results = await self.client.run(cypher, {"limit": limit})
            for record in results:
                path = record.get("path")
                if path:
                    for n in path.nodes:
                        parse_node(n)
                    for rel in path.relationships:
                        rel_id = str(rel.id)
                        if rel_id not in added_edges:
                            edges.append({
                                "data": {
                                    "id": rel_id,
                                    "source": str(rel.start_node.id),
                                    "target": str(rel.end_node.id),
                                    "label": rel.type,
                                    "properties": dict(rel)
                                }
                            })
                            added_edges.add(rel_id)

        return {"nodes": nodes, "edges": edges}

    async def _get_graph_relational(self, session: AsyncSession, politician_id: Optional[int], limit: int) -> Dict[str, Any]:
        nodes = []
        edges = []
        added_nodes = set()
        added_edges = set()

        def add_node(node_id: str, label: str, node_type: str, props: Optional[Dict[str, Any]] = None):
            if node_id not in added_nodes:
                nodes.append({
                    "data": {
                        "id": node_id,
                        "label": label,
                        "type": node_type,
                        "properties": props or {}
                    }
                })
                added_nodes.add(node_id)

        def add_edge(edge_id: str, source: str, target: str, label: str, props: Optional[Dict[str, Any]] = None):
            if edge_id not in added_edges:
                edges.append({
                    "data": {
                        "id": edge_id,
                        "source": source,
                        "target": target,
                        "label": label,
                        "properties": props or {}
                    }
                })
                added_edges.add(edge_id)

        if politician_id:
            # Center on single politician
            stmt = select(Politician).where(Politician.id == politician_id)
            res = await session.execute(stmt)
            pol = res.scalar_one_or_none()
            if not pol:
                return {"nodes": [], "edges": []}
            
            pol_node_id = f"politician-{pol.id}"
            add_node(pol_node_id, pol.nome, "POLITICIAN", {"party": pol.partido, "state": pol.estado})
            
            # Party relationship
            if pol.partido:
                party_id = f"party-{pol.partido}"
                add_node(party_id, pol.partido, "PARTY")
                add_edge(f"edge-{pol_node_id}-belongs-{party_id}", pol_node_id, party_id, "BELONGS_TO")

            # State relationship
            if pol.estado:
                state_id = f"state-{pol.estado}"
                add_node(state_id, pol.estado, "STATE")
                add_edge(f"edge-{pol_node_id}-represents-{state_id}", pol_node_id, state_id, "BELONGS_TO")

            # Expenses / Supplier relationships
            exp_stmt = (
                select(Expense.fornecedor, Expense.cnpj, func.sum(Expense.valor).label("total"))
                .where(Expense.politician_id == politician_id)
                .group_by(Expense.fornecedor, Expense.cnpj)
                .order_by(func.sum(Expense.valor).desc())
                .limit(15)
            )
            exp_res = await session.execute(exp_stmt)
            for row in exp_res.all():
                fornecedor, cnpj, total = row
                comp_key = cnpj or fornecedor
                if comp_key:
                    comp_node_id = f"company-{comp_key}"
                    add_node(comp_node_id, fornecedor, "COMPANY", {"cnpj": cnpj})
                    add_edge(
                        f"edge-{pol_node_id}-spent-{comp_node_id}",
                        pol_node_id,
                        comp_node_id,
                        "SPENT_AT",
                        {"amount": float(total)}
                    )

            # Bills relationships
            bill_stmt = select(Bill).where(Bill.politician_id == politician_id).limit(10)
            bill_res = await session.execute(bill_stmt)
            for b in bill_res.scalars().all():
                bill_node_id = f"bill-{b.id}"
                add_node(bill_node_id, f"PL {b.numero}" if b.numero else f"PL-{b.id}", "BILL", {"ementa": b.ementa})
                add_edge(f"edge-{pol_node_id}-authored-{bill_node_id}", pol_node_id, bill_node_id, "AUTHORED")

        else:
            # Query top 10 politicians by default to build a connected network
            pol_stmt = select(Politician).limit(15)
            pol_res = await session.execute(pol_stmt)
            pols = pol_res.scalars().all()
            
            for pol in pols:
                pol_node_id = f"politician-{pol.id}"
                add_node(pol_node_id, pol.nome, "POLITICIAN", {"party": pol.partido, "state": pol.estado})
                
                if pol.partido:
                    party_id = f"party-{pol.partido}"
                    add_node(party_id, pol.partido, "PARTY")
                    add_edge(f"edge-{pol_node_id}-belongs-{party_id}", pol_node_id, party_id, "BELONGS_TO")

                if pol.estado:
                    state_id = f"state-{pol.estado}"
                    add_node(state_id, pol.estado, "STATE")
                    add_edge(f"edge-{pol_node_id}-represents-{state_id}", pol_node_id, state_id, "BELONGS_TO")

                # Fetch top 2 expenses to avoid cluttering but show overlap
                exp_stmt = (
                    select(Expense.fornecedor, Expense.cnpj, func.sum(Expense.valor).label("total"))
                    .where(Expense.politician_id == pol.id)
                    .group_by(Expense.fornecedor, Expense.cnpj)
                    .order_by(func.sum(Expense.valor).desc())
                    .limit(3)
                )
                exp_res = await session.execute(exp_stmt)
                for row in exp_res.all():
                    fornecedor, cnpj, total = row
                    comp_key = cnpj or fornecedor
                    if comp_key:
                        comp_node_id = f"company-{comp_key}"
                        add_node(comp_node_id, fornecedor, "COMPANY", {"cnpj": cnpj})
                        add_edge(
                            f"edge-{pol_node_id}-spent-{comp_node_id}",
                            pol_node_id,
                            comp_node_id,
                            "SPENT_AT",
                            {"amount": float(total)}
                        )
                        
        return {"nodes": nodes, "edges": edges}
