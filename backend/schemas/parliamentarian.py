from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from datetime import date, datetime

class ProfileBase(BaseModel):
    id: int
    foto_url: Optional[str] = None
    nome: str
    nome_civil: Optional[str] = None
    partido: Optional[str] = None
    sigla_uf: Optional[str] = None
    email: Optional[str] = None
    telefone: Optional[str] = None
    gabinete: Optional[str] = None
    anexo: Optional[str] = None
    andar: Optional[str] = None
    data_nascimento: Optional[date] = None
    idade: Optional[int] = None
    naturalidade: Optional[str] = None
    estado_naturalidade: Optional[str] = None
    sexo: Optional[str] = None
    escolaridade: Optional[str] = None
    profissao: Optional[str] = None
    site_oficial: Optional[str] = None
    redes_sociais: List[dict] = []
    biografia_completa: Optional[str] = None
    mandatos: List[dict] = []
    legislaturas: List[int] = []
    ativo: bool = True

class ActivityBase(BaseModel):
    propostas_autoria: int = 0
    propostas_relatadas: int = 0
    votacoes_nominais: int = 0
    discursos_plenario: int = 0
    videos_discursos: int = 0
    audios_discursos: int = 0
    participacoes_comissoes: int = 0
    relatorias: int = 0
    liderancas: int = 0
    cargos_ocupados: int = 0
    frentes_parlamentares: int = 0

class AttendancePlenario(BaseModel):
    presencas: int = 0
    ausencias_justificadas: int = 0
    ausencias_nao_justificadas: int = 0
    percentual_presenca: float = 0.0
    dias_presentes: int = 0
    dias_ausentes: int = 0

class AttendanceComissoes(BaseModel):
    presencas_comissoes: int = 0
    ausencias_justificadas_comissoes: int = 0
    ausencias_nao_justificadas_comissoes: int = 0
    percentual_presenca_comissoes: float = 0.0

class AttendanceBase(BaseModel):
    plenario: AttendancePlenario
    comissoes: AttendanceComissoes

class CommitteeItem(BaseModel):
    nome_comissao: str
    sigla: str
    cargo: str
    inicio: Optional[date] = None
    fim: Optional[date] = None
    ativa: bool

class CommitteesBase(BaseModel):
    titular: List[CommitteeItem] = []
    suplente: List[CommitteeItem] = []
    presidente: List[CommitteeItem] = []
    vice_presidente: List[CommitteeItem] = []
    secretario: List[CommitteeItem] = []

class PositionsBase(BaseModel):
    lideranca: List[dict] = []
    presidencia: List[dict] = []
    vice_presidencia: List[dict] = []
    secretaria: List[dict] = []
    mesa_diretora: List[dict] = []
    frentes_parlamentares: List[dict] = []
    ano: int

class QuotaExpense(BaseModel):
    valor_utilizado: float = 0.0
    valor_disponivel: float = 0.0
    percentual_utilizado: float = 0.0
    gasto_mensal: Dict[str, float] = {}
    gastos_por_categoria: Dict[str, float] = {}
    gastos_por_fornecedor: Dict[str, float] = {}
    quantidade_notas: int = 0
    valor_total: float = 0.0
    ranking_entre_parlamentares: Optional[int] = None
    evolucao_historica: Dict[str, float] = {}

class OfficeBudget(BaseModel):
    valor_utilizado: float = 0.0
    valor_disponivel: float = 0.0
    gasto_mensal: Dict[str, float] = {}
    evolucao_historica: Dict[str, float] = {}
    quantidade_servidores: int = 0
    servidores_ativos: int = 0
    servidores_inativos: int = 0

class StaffBase(BaseModel):
    quantidade_total: int = 0
    quantidade_ativos: int = 0
    salario_mensal_bruto: float = 0.0
    folha_anual: float = 0.0

class BenefitsBase(BaseModel):
    faz_uso_imovel_funcional: bool = False
    data_inicio_imovel: Optional[date] = None
    recebe_auxilio_moradia: bool = False
    valor_auxilio_moradia: float = 0.0
    possui_passaporte_diplomatico: bool = False
    quantidade_viagens_oficiais: int = 0

class ExpensesBase(BaseModel):
    quota: QuotaExpense
    office_budget: OfficeBudget
    staff: StaffBase
    benefits: BenefitsBase

class AmendmentsBase(BaseModel):
    quantidade: int = 0
    valor_total: float = 0.0
    emendas_aprovadas: int = 0
    emendas_executadas: int = 0
    municipios_beneficiados: List[str] = []
    estados_beneficiados: List[str] = []
    detalhamento_emendas: List[dict] = []

class BillsBase(BaseModel):
    propostas_autoria: int = 0
    propostas_relatadas: int = 0
    lista_projetos: List[dict] = []
    status: Dict[str, int] = {}
    tema: Dict[str, int] = {}
    ano: Dict[str, int] = {}
    coautores: List[dict] = []

class SpeechesBase(BaseModel):
    data: Optional[date] = None
    tema: Optional[str] = None
    transcricao: Optional[str] = None
    video_url: Optional[str] = None
    audio_url: Optional[str] = None
    duracao: Optional[int] = None
    sessao: Optional[str] = None

class VotesBase(BaseModel):
    projeto: Optional[str] = None
    voto: Optional[str] = None
    resultado: Optional[str] = None
    data: Optional[date] = None
    tema: Optional[str] = None
    tipo: Optional[str] = None

class MetricsBase(BaseModel):
    indice_presenca: float = 0.0
    indice_produtividade: float = 0.0
    indice_gastos: float = 0.0
    indice_emendas: float = 0.0
    indice_discursos: float = 0.0
    indice_participacao_comissoes: float = 0.0

class ParliamentarianProfileResponse(BaseModel):
    profile: ProfileBase
    activity: ActivityBase
    attendance: AttendanceBase
    committees: CommitteesBase
    positions: PositionsBase
    expenses: ExpensesBase
    amendments: AmendmentsBase
    bills: BillsBase
    votes: List[VotesBase] = []
    speeches: List[SpeechesBase] = []
    metrics: MetricsBase
