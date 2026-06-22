import asyncio
import httpx
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from database.models.politician import Politician
from database.models.expense import Expense
from database.models.bill import Bill
from database.models.speech import Speech
from database.models.attendance import Attendance
from database.models.vote import Vote

from backend.schemas.parliamentarian import (
    ParliamentarianProfileResponse, ProfileBase, ActivityBase,
    AttendanceBase, AttendancePlenario, AttendanceComissoes,
    CommitteesBase, PositionsBase, ExpensesBase, QuotaExpense,
    OfficeBudget, StaffBase, BenefitsBase, AmendmentsBase,
    BillsBase, SpeechesBase, VotesBase, MetricsBase
)

class ParliamentarianService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def _fetch_camara_realtime(self, politician_id: int):
        # Fetch detailed data from Camara API (e.g. gabinetes, comissoes)
        async with httpx.AsyncClient() as client:
            try:
                res = await client.get(f"https://dadosabertos.camara.leg.br/api/v2/deputados/{politician_id}")
                if res.status_code == 200:
                    return res.json().get("dados", {})
            except:
                pass
        return {}

    async def _fetch_camara_comissoes(self, politician_id: int):
        async with httpx.AsyncClient() as client:
            try:
                res = await client.get(f"https://dadosabertos.camara.leg.br/api/v2/deputados/{politician_id}/orgaos")
                if res.status_code == 200:
                    return res.json().get("dados", [])
            except:
                pass
        return []

    async def get_parliamentarian_profile(self, politician_id: int, year: int) -> ParliamentarianProfileResponse:
        # 1. Fetch DB Politician
        p = await self.session.get(Politician, politician_id)
        if not p:
            return None

        # Base properties
        profile = ProfileBase(
            id=p.id,
            foto_url=p.foto_url,
            nome=p.nome,
            partido=p.partido,
            sigla_uf=p.estado,
            ativo=p.ativo
        )

        # On-the-fly Camara details (if CAMARA)
        # Note: In a real system, similar fetches would be done for Senado
        comissoes_data = []
        if p.tipo_parlamentar == "DEPUTADO_FEDERAL":
            camara_dados = await self._fetch_camara_realtime(p.id)
            ultimo_status = camara_dados.get("ultimoStatus", {})
            gabinete = ultimo_status.get("gabinete", {})
            profile.nome_civil = camara_dados.get("nomeCivil")
            profile.escolaridade = camara_dados.get("escolaridade")
            profile.data_nascimento = camara_dados.get("dataNascimento")
            profile.gabinete = gabinete.get("nome")
            profile.anexo = gabinete.get("anexo")
            profile.andar = gabinete.get("andar")
            profile.telefone = gabinete.get("telefone")

            comissoes_data = await self._fetch_camara_comissoes(p.id)

        # 2. Fetch Expenses from DB
        stmt_exp = select(Expense).where(Expense.politician_id == politician_id, Expense.ano == year)
        expenses_records = (await self.session.execute(stmt_exp)).scalars().all()
        
        total_quota = sum(e.valor for e in expenses_records)
        gastos_por_categoria = {}
        gastos_por_fornecedor = {}
        for e in expenses_records:
            gastos_por_categoria[e.categoria] = gastos_por_categoria.get(e.categoria, 0) + e.valor
            gastos_por_fornecedor[e.fornecedor] = gastos_por_fornecedor.get(e.fornecedor, 0) + e.valor

        # 3. Fetch Bills from DB
        stmt_bills = select(Bill).where(Bill.politician_id == politician_id, Bill.ano == year)
        bills_records = (await self.session.execute(stmt_bills)).scalars().all()
        propostas_autoria = len(bills_records)

        # 4. Fetch Speeches from DB
        stmt_speeches = select(Speech).where(Speech.politician_id == politician_id)
        speeches_records = (await self.session.execute(stmt_speeches)).scalars().all()
        discursos_plenario = len(speeches_records)
        
        # 5. Fetch Attendance from DB
        stmt_att = select(Attendance).where(Attendance.politician_id == politician_id)
        att_records = (await self.session.execute(stmt_att)).scalars().all()
        presencas = sum(1 for a in att_records if a.presente)
        ausencias = sum(1 for a in att_records if not a.presente)

        # 6. Build nested objects
        activity = ActivityBase(
            propostas_autoria=propostas_autoria,
            discursos_plenario=discursos_plenario
        )

        attendance = AttendanceBase(
            plenario=AttendancePlenario(
                presencas=presencas,
                dias_ausentes=ausencias,
                percentual_presenca= (presencas / (presencas+ausencias) * 100) if (presencas+ausencias) > 0 else 0
            ),
            comissoes=AttendanceComissoes()
        )

        committees = CommitteesBase()
        for c in comissoes_data:
            titulo = c.get("titulo", "").lower()
            item = {
                "nome_comissao": c.get("nomeOrgao", ""),
                "sigla": c.get("siglaOrgao", ""),
                "cargo": c.get("titulo", ""),
                "ativa": True
            }
            if "titular" in titulo:
                committees.titular.append(item)
            elif "suplente" in titulo:
                committees.suplente.append(item)
            elif "presidente" in titulo:
                committees.presidente.append(item)
            else:
                committees.titular.append(item)

        expenses = ExpensesBase(
            quota=QuotaExpense(
                valor_total=total_quota,
                valor_utilizado=total_quota,
                quantidade_notas=len(expenses_records),
                gastos_por_categoria=gastos_por_categoria,
                gastos_por_fornecedor=gastos_por_fornecedor
            ),
            office_budget=OfficeBudget(),
            staff=StaffBase(),
            benefits=BenefitsBase(
                recebe_auxilio_moradia=True if "Auxílio-Moradia" in gastos_por_categoria else False
            )
        )

        metrics = MetricsBase(
            indice_presenca=attendance.plenario.percentual_presenca,
            indice_produtividade=propostas_autoria * 1.5,
            indice_gastos=total_quota
        )

        return ParliamentarianProfileResponse(
            profile=profile,
            activity=activity,
            attendance=attendance,
            committees=committees,
            positions=PositionsBase(ano=year),
            expenses=expenses,
            amendments=AmendmentsBase(),
            bills=BillsBase(propostas_autoria=propostas_autoria),
            speeches=[SpeechesBase(tema=s.tema, data=s.data, transcricao=s.texto) for s in speeches_records],
            metrics=metrics
        )
