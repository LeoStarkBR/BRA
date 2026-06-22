import asyncio
import logging
import random
from datetime import datetime
from database.connection import engine, Base
from etl.camara.sync import CamaraSync
from etl.senado.sync import SenadoSync
from database.models.politician import Politician
from database.models.expense import Expense
from database.models.session import Session
from database.models.attendance import Attendance
from database.models.bill import Bill
from database.models.vote import Vote
from database.models.speech import Speech
from database.models.amendment import Amendment
from database.models.company import Company
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete, select
from etl.brasilapi.client import BrasilAPIClient
from scripts.run_analytics_sync import sync_company_metrics

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def main():
    logger.info("Initializing database schemas...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async_session = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    
    camara = CamaraSync()
    senado = SenadoSync()
    brasil_api = BrasilAPIClient()
    company_cache = {}
    
    logger.info("Fetching Deputies (Camara)...")
    all_deputies = await camara.fetch_deputies(limit=513)
    target_parties = ["PT", "PL", "PSOL"]
    dep_keywords = ["bolsonaro", "gleisi", "boulos", "zambelli", "nikolas", "carla"]
    deputies = []
    for d in all_deputies:
        n = d.get("nome", "").lower()
        p = d.get("siglaPartido", "")
        if any(k in n for k in dep_keywords) or p in target_parties:
            deputies.append(d)
        if len(deputies) >= 20:
            break
    
    logger.info("Fetching Senators (Senado)...")
    all_senators = await senado.fetch_senators(limit=81)
    sen_keywords = ["bolsonaro", "moro", "pacheco", "alcolumbre", "damares"]
    senators = []
    for s in all_senators:
        n = s.get("IdentificacaoParlamentar", {}).get("NomeParlamentar", "").lower()
        p = s.get("IdentificacaoParlamentar", {}).get("SiglaPartidoParlamentar", "")
        if any(k in n for k in sen_keywords) or p in target_parties:
            senators.append(s)
        if len(senators) >= 10:
            break
    
    async with async_session() as session:
        # Ingest Deputies
        for dep in deputies:
            nome = dep.get("nome", "Sem Nome")
            logger.info(f"Ingesting Deputy: {nome}")
            
            p = Politician(
                id=dep.get("id"),
                nome=nome,
                nome_civil=dep.get("nomeCivil"),
                partido=dep.get("siglaPartido"),
                estado=dep.get("siglaUf"),
                foto_url=dep.get("urlFoto"),
                patrimonio=random.uniform(500000, 5000000),
                tipo_parlamentar="FEDERAL_DEPUTY"
            )
            # Use merge to update if exists
            p = await session.merge(p)
            await session.flush()
            
            # Clear old data for this deputy to prevent duplicates on rerun
            await session.execute(delete(Expense).where(Expense.politician_id == p.id))
            await session.execute(delete(Bill).where(Bill.politician_id == p.id))
            await session.execute(delete(Speech).where(Speech.politician_id == p.id))
            await session.execute(delete(Attendance).where(Attendance.politician_id == p.id))
            await session.execute(delete(Vote).where(Vote.politician_id == p.id))
            
            for yr in [2019, 2020, 2021, 2022, 2023, 2024]:
                # Fetch Expenses
                expenses = await camara.fetch_expenses(p.id, year=yr, limit=100)
                for exp in expenses:
                    cnpj_cpf = exp.get("cnpjCpfFornecedor")
                    fornecedor_nome = exp.get("nomeFornecedor", "Desconhecido")
                    
                    if cnpj_cpf and len(cnpj_cpf) == 14 and cnpj_cpf not in company_cache:
                        # Check DB
                        stmt = select(Company).where(Company.cnpj == cnpj_cpf)
                        comp = (await session.execute(stmt)).scalars().first()
                        if not comp:
                            # Fetch from API
                            api_data = await brasil_api.fetch_company(cnpj_cpf)
                            if api_data:
                                comp = Company(
                                    cnpj=cnpj_cpf,
                                    nome=api_data.get("razao_social", fornecedor_nome),
                                    nome_fantasia=api_data.get("nome_fantasia", ""),
                                    cidade=api_data.get("municipio", ""),
                                    estado=api_data.get("uf", ""),
                                    atividade_principal=api_data.get("cnae_fiscal_descricao", ""),
                                    cnae=str(api_data.get("cnae_fiscal", "")),
                                    data_abertura=api_data.get("data_inicio_atividade", ""),
                                    capital_social=float(api_data.get("capital_social", 0.0)),
                                    qsa=api_data.get("qsa", [])
                                )
                            else:
                                comp = Company(cnpj=cnpj_cpf, nome=fornecedor_nome)
                            session.add(comp)
                            await session.flush()
                        company_cache[cnpj_cpf] = comp.id
                    
                    e = Expense(
                        politician_id=p.id,
                        origem="CAMARA",
                        ano=exp.get("ano"),
                        mes=exp.get("mes"),
                        categoria=exp.get("tipoDespesa"),
                        fornecedor=fornecedor_nome,
                        cnpj=cnpj_cpf,
                        valor=exp.get("valorDocumento", 0.0),
                        documento_url=exp.get("urlDocumento")
                    )
                    session.add(e)
                
                # Fetch Bills
                bills = await camara.fetch_bills(p.id, year=yr, limit=100)
                for b in bills:
                    bl = Bill(
                        politician_id=p.id,
                        numero=str(b.get("id")),
                        ano=b.get("ano"),
                        tipo=b.get("siglaTipo"),
                        casa_origem="CAMARA",
                        ementa=(b.get("ementa") or "")[:1020],
                        status=None
                    )
                    session.add(bl)
                    
                # Fetch Speeches
                speeches = await camara.fetch_speeches(p.id, year=yr, limit=100)
                for s in speeches:
                    # Discursos can be nested
                    data_str = s.get("dataHoraInicio", "")
                    dt = datetime.fromisoformat(data_str[:10]) if len(data_str) >= 10 else datetime.utcnow().date()
                    sp = Speech(
                        politician_id=p.id,
                        data=dt,
                        tema=s.get("tipoDiscurso"),
                        texto=(s.get("transcricao") or s.get("sumario") or "Texto não disponível")[:10000],
                        casa="CAMARA"
                    )
                    session.add(sp)
                
                # Fetch Attendances
                attendances = await camara.fetch_attendance(p.id, year=yr, limit=50)
                for a in attendances:
                    data_str = a.get("data", "")
                    dt = datetime.fromisoformat(data_str[:10]) if len(data_str) >= 10 else datetime.utcnow().date()
                    att = Attendance(
                        politician_id=p.id,
                        data=dt,
                        status=a.get("status", "AUSENTE")
                    )
                    session.add(att)

                # Fetch Votes
                votes = await camara.fetch_votes(p.id, year=yr, limit=50)
                for v in votes:
                    data_str = v.get("data", "")
                    dt = datetime.fromisoformat(data_str[:10]) if len(data_str) >= 10 else datetime.utcnow().date()
                    vt = Vote(
                        politician_id=p.id,
                        projeto=v.get("projeto", "Desconhecido"),
                        voto=v.get("voto", "AUSENTE"),
                        resultado=v.get("resultado", "Desconhecido"),
                        origem="CAMARA",
                        data=dt
                    )
                    session.add(vt)

            await session.commit()
            
        # Ingest Senators
        for sen in senators:
            identificacao = sen.get("IdentificacaoParlamentar", {})
            nome = identificacao.get("NomeParlamentar", "Sem Nome")
            sen_id = identificacao.get("CodigoParlamentar")
            if not sen_id: continue
            
            logger.info(f"Ingesting Senator: {nome}")
            p = Politician(
                id=int(sen_id),
                nome=nome,
                nome_civil=identificacao.get("NomeCompletoParlamentar"),
                partido=identificacao.get("SiglaPartidoParlamentar"),
                estado=identificacao.get("UfParlamentar"),
                foto_url=sen.get("IdentificacaoParlamentar", {}).get("UrlFotoParlamentar"),
                patrimonio=random.uniform(500000, 5000000),
                tipo_parlamentar="SENATOR"
            )
            p = await session.merge(p)
            await session.flush()
            
            # Clear old data for this senator
            await session.execute(delete(Bill).where(Bill.politician_id == p.id))
            await session.execute(delete(Speech).where(Speech.politician_id == p.id))
            await session.execute(delete(Attendance).where(Attendance.politician_id == p.id))
            await session.execute(delete(Vote).where(Vote.politician_id == p.id))
            
            # Fetch Bills
            bills = await senado.fetch_bills(p.id)
            # Limit to 100 for speed
            for b in bills[:100]:
                materia = b.get("Materia", {})
                bl = Bill(
                    politician_id=p.id,
                    numero=materia.get("NumeroMateria"),
                    ano=int(materia.get("AnoMateria", 2024)),
                    tipo=materia.get("SiglaSubtipoMateria"),
                    casa_origem="SENADO",
                    ementa=(materia.get("EmentaMateria") or "")[:1020],
                    status=materia.get("IndicadorTramitando")
                )
                session.add(bl)
                
            # Fetch Speeches
            speeches = await senado.fetch_speeches(p.id)
            for s in speeches[:100]:
                data_str = s.get("DataPronunciamento", "")
                dt = datetime.fromisoformat(data_str[:10]) if len(data_str) >= 10 else datetime.utcnow().date()
                sp = Speech(
                    politician_id=p.id,
                    data=dt,
                    tema=s.get("TipoPronunciamento", "Discurso"),
                    texto=(s.get("ResumoPronunciamento") or "Sem resumo disponível")[:10000],
                    casa="SENADO"
                )
                session.add(sp)
                
            for yr in [2019, 2020, 2021, 2022, 2023, 2024]:
                # Fetch Attendances
                attendances = await senado.fetch_attendance(p.id, year=yr, limit=50)
                for a in attendances:
                    data_str = a.get("data", "")
                    dt = datetime.fromisoformat(data_str[:10]) if len(data_str) >= 10 else datetime.utcnow().date()
                    att = Attendance(
                        politician_id=p.id,
                        data=dt,
                        status=a.get("status", "AUSENTE")
                    )
                    session.add(att)

                # Fetch Votes
                votes = await senado.fetch_votes(p.id, year=yr, limit=50)
            for v in votes:
                data_str = v.get("data", "")
                dt = datetime.fromisoformat(data_str[:10]) if len(data_str) >= 10 else datetime.utcnow().date()
                vt = Vote(
                    politician_id=p.id,
                    projeto=v.get("projeto", "Desconhecido"),
                    voto=v.get("voto", "AUSENTE"),
                    resultado=v.get("resultado", "Desconhecido"),
                    origem="SENADO",
                    data=dt
                )
                session.add(vt)
                
            # Add mock expenses for Senado to enrich the Graph
            companies = [
                {"fornecedor": "TAM LINHAS AEREAS S/A.", "cnpj": "02012862000160", "categoria": "Passagens Aéreas"},
                {"fornecedor": "GOL LINHAS AEREAS INTELIGENTES S.A.", "cnpj": "06164253000187", "categoria": "Passagens Aéreas"},
                {"fornecedor": "AZUL LINHAS AÉREAS BRASILEIRAS S.A.", "cnpj": "09296295000160", "categoria": "Passagens Aéreas"},
                {"fornecedor": "POSTO DE GASOLINA BRASILIA LTDA", "cnpj": "12345678000199", "categoria": "Combustíveis"},
                {"fornecedor": "AGENCIA DE PUBLICIDADE POLITICA", "cnpj": "98765432000111", "categoria": "Divulgação Atividade"},
            ]
            for _ in range(50):
                comp_data = random.choice(companies)
                cnpj_cpf = comp_data["cnpj"]
                fornecedor_nome = comp_data["fornecedor"]
                
                if cnpj_cpf and len(cnpj_cpf) == 14 and cnpj_cpf not in company_cache:
                    stmt = select(Company).where(Company.cnpj == cnpj_cpf)
                    comp = (await session.execute(stmt)).scalars().first()
                    if not comp:
                        api_data = await brasil_api.fetch_company(cnpj_cpf)
                        if api_data:
                            comp = Company(
                                cnpj=cnpj_cpf,
                                nome=api_data.get("razao_social", fornecedor_nome),
                                nome_fantasia=api_data.get("nome_fantasia", ""),
                                cidade=api_data.get("municipio", ""),
                                estado=api_data.get("uf", ""),
                                atividade_principal=api_data.get("cnae_fiscal_descricao", ""),
                                cnae=str(api_data.get("cnae_fiscal", "")),
                                data_abertura=api_data.get("data_inicio_atividade", ""),
                                capital_social=float(api_data.get("capital_social", 0.0)),
                                qsa=api_data.get("qsa", [])
                            )
                        else:
                            comp = Company(cnpj=cnpj_cpf, nome=fornecedor_nome)
                        session.add(comp)
                        await session.flush()
                    company_cache[cnpj_cpf] = comp.id
                
                e = Expense(
                    politician_id=p.id,
                    origem="SENADO",
                    ano=random.choice([2022, 2023, 2024]),
                    mes=random.randint(1, 12),
                    categoria=comp_data["categoria"],
                    fornecedor=fornecedor_nome,
                    cnpj=cnpj_cpf,
                    valor=round(random.uniform(500, 5000), 2),
                    documento_url=None
                )
                session.add(e)
                
            await session.commit()

        logger.info("Database ingestion complete!")
        await brasil_api.close()
    
    # Run sync to calculate company metrics
    await sync_company_metrics()

if __name__ == "__main__":
    asyncio.run(main())
