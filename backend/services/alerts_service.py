"""Service for alert detection and querying."""
from typing import List, Tuple, Optional
from datetime import datetime
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from database.models.politician import Politician
from database.models.expense import Expense
from database.models.attendance import Attendance
from database.models.bill import Bill
from database.models.alert import Alert


class AlertsService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_alerts(self, page: int = 1, size: int = 20, politician_id: Optional[int] = None) -> Tuple[List[Alert], int]:
        """List alerts with pagination and optional politician filter."""
        offset = (page - 1) * size
        stmt = select(Alert)
        if politician_id is not None:
            stmt = stmt.where(Alert.politician_id == politician_id)
        
        # count total
        count_stmt = select(func.count(Alert.id))
        if politician_id is not None:
            count_stmt = count_stmt.where(Alert.politician_id == politician_id)
            
        total = (await self.session.execute(count_stmt)).scalar_one() or 0
        
        # fetch page
        stmt = stmt.order_by(desc(Alert.created_at)).offset(offset).limit(size)
        res = await self.session.execute(stmt)
        items = list(res.scalars().all())
        
        return items, total

    async def generate_alerts(self) -> int:
        """Run anomaly detection and insert alerts. Returns count of alerts created."""
        created_count = 0

        # Fetch all politicians
        pols_stmt = select(Politician)
        pols_res = await self.session.execute(pols_stmt)
        politicians = pols_res.scalars().all()

        for pol in politicians:
            # 1. Recurrent absence detection (Presence < 75%)
            att_total_stmt = select(func.count(Attendance.id)).where(Attendance.politician_id == pol.id)
            att_absent_stmt = select(func.count(Attendance.id)).where(
                (Attendance.politician_id == pol.id) & 
                (Attendance.situacao.in_(["Ausência", "Ausência Justificada", "Ausência sem justificativa"]))
            )
            total_att = (await self.session.execute(att_total_stmt)).scalar_one() or 0
            absent_att = (await self.session.execute(att_absent_stmt)).scalar_one() or 0
            
            if total_att > 5:  # ensure enough sample size
                presence_rate = ((total_att - absent_att) / total_att) * 100.0
                if presence_rate < 75.0:
                    msg = f"Presença parlamentar de {pol.nome} está em {presence_rate:.1f}%, abaixo do limite de 75%."
                    # Avoid duplicate alert for same politician and type
                    exists_stmt = select(Alert).where((Alert.politician_id == pol.id) & (Alert.tipo == "ausencia_recorrente"))
                    exists = (await self.session.execute(exists_stmt)).scalar_one_or_none()
                    if not exists:
                        alert = Alert(
                            politician_id=pol.id,
                            tipo="ausencia_recorrente",
                            mensagem=msg,
                            data=datetime.utcnow()
                        )
                        self.session.add(alert)
                        created_count += 1

            # 2. Abnormal expenses detection (outlier expenses > average * 3)
            # Fetch average expense for this politician
            avg_exp_stmt = select(func.avg(Expense.valor)).where(Expense.politician_id == pol.id)
            avg_val = (await self.session.execute(avg_exp_stmt)).scalar_one() or 0.0
            
            if avg_val > 0:
                outliers_stmt = select(Expense).where(
                    (Expense.politician_id == pol.id) & 
                    (Expense.valor > avg_val * 4) & 
                    (Expense.valor > 5000.0) # minimal threshold for high relevance
                )
                outliers_res = await self.session.execute(outliers_stmt)
                outliers = outliers_res.scalars().all()
                for exp in outliers:
                    msg = f"Gasto atípico detectado para {pol.nome}: R$ {exp.valor:.2f} com '{exp.fornecedor or 'fornecedor não identificado'}' (Média do parlamentar: R$ {avg_val:.2f})."
                    # check duplicate
                    exists_stmt = select(Alert).where(
                        (Alert.politician_id == pol.id) & 
                        (Alert.tipo == "gasto_anormal") & 
                        (Alert.mensagem == msg)
                    )
                    exists = (await self.session.execute(exists_stmt)).scalar_one_or_none()
                    if not exists:
                        alert = Alert(
                            politician_id=pol.id,
                            tipo="gasto_anormal",
                            mensagem=msg,
                            data=exp.data_documento or datetime.utcnow()
                        )
                        self.session.add(alert)
                        created_count += 1

            # 3. New project alert (if authoring high number of bills recently)
            bill_cnt_stmt = select(func.count(Bill.id)).where(Bill.politician_id == pol.id)
            bill_cnt = (await self.session.execute(bill_cnt_stmt)).scalar_one() or 0
            if bill_cnt > 0:
                exists_stmt = select(Alert).where((Alert.politician_id == pol.id) & (Alert.tipo == "novo_projeto"))
                exists = (await self.session.execute(exists_stmt)).scalar_one_or_none()
                if not exists:
                    msg = f"{pol.nome} apresentou {bill_cnt} novo(s) projeto(s) de lei durante esta legislatura."
                    alert = Alert(
                        politician_id=pol.id,
                        tipo="novo_projeto",
                        mensagem=msg,
                        data=datetime.utcnow()
                    )
                    self.session.add(alert)
                    created_count += 1

        if created_count > 0:
            await self.session.commit()

        return created_count
