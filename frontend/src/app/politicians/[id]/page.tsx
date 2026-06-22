'use client'
import React, { useState } from 'react'
import { useParams } from 'next/navigation'
import { useQuery } from '@tanstack/react-query'
import api from '../../../lib/api'
import PoliticianAvatar from '../../../components/ui/PoliticianAvatar'
import { Calendar, DollarSign, FileText, CheckCircle, Clock, Award, Landmark, MapPin } from 'lucide-react'

export default function PoliticianDetailPage() {
  const { id } = useParams()
  const [activeTab, setActiveTab] = useState<'overview' | 'expenses' | 'attendance' | 'bills' | 'votes' | 'timeline' | 'attention'>('overview')
  const [selectedYear, setSelectedYear] = useState<string>('all')
  const yearQueryParam = selectedYear === 'all' ? '' : `&year=${selectedYear}`

  // Queries
  const { data: politician, isLoading: loadPol } = useQuery({
    queryKey: ['politician', id],
    queryFn: async () => {
      const res = await api.get(`/politicians/${id}`)
      return res.data
    }
  })

  const { data: expensesData } = useQuery({
    queryKey: ['expenses', id, selectedYear],
    queryFn: async () => {
      const res = await api.get(`/politicians/${id}/expenses?size=100${yearQueryParam}`)
      return res.data
    },
    enabled: activeTab === 'overview' || activeTab === 'expenses'
  })

  const { data: attendanceData } = useQuery({
    queryKey: ['attendance', id, selectedYear],
    queryFn: async () => {
      const res = await api.get(`/politicians/${id}/attendance?size=100${yearQueryParam}`)
      return res.data
    },
    enabled: activeTab === 'overview' || activeTab === 'attendance'
  })

  const { data: billsData } = useQuery({
    queryKey: ['bills', id, selectedYear],
    queryFn: async () => {
      const res = await api.get(`/politicians/${id}/bills?size=100${yearQueryParam}`)
      return res.data
    },
    enabled: activeTab === 'bills'
  })

  const { data: votesData } = useQuery({
    queryKey: ['votes', id, selectedYear],
    queryFn: async () => {
      const res = await api.get(`/politicians/${id}/votes?size=100${yearQueryParam}`)
      return res.data
    },
    enabled: activeTab === 'votes'
  })

  const { data: timelineData } = useQuery({
    queryKey: ['timeline', id, selectedYear],
    queryFn: async () => {
      const res = await api.get(`/politicians/${id}/timeline?size=100${yearQueryParam}`)
      return res.data
    },
    enabled: activeTab === 'timeline'
  })

  const { data: attentionData, isLoading: loadAttention } = useQuery({
    queryKey: ['attention', id, selectedYear],
    queryFn: async () => {
      const res = await api.get(`/analytics/indicators?politician_id=${id}${yearQueryParam}`)
      return res.data
    },
    enabled: activeTab === 'attention' || activeTab === 'overview'
  })

  if (loadPol) return <div className="p-8 text-center text-zinc-500">Carregando perfil...</div>
  if (!politician) return <div className="p-8 text-center text-rose-400">Político não encontrado</div>

  const formatBRL = (value: number) => {
    return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(value)
  }

  // Calculate totals for overview
  const totalExpenses = expensesData?.items?.reduce((acc: number, item: any) => acc + (item.valor || 0), 0) || 0
  const attendanceItems = attendanceData?.items || []
  const totalSessions = attendanceItems.length
  const presenceSessions = attendanceItems.filter((a: any) => a.status === 'PRESENTE').length
  const presenceRate = totalSessions > 0 ? (presenceSessions / totalSessions) * 100 : 100

  // Category breakdown for expenses
  const expensesByCategory: Record<string, number> = {}
  expensesData?.items?.forEach((e: any) => {
    expensesByCategory[e.categoria] = (expensesByCategory[e.categoria] || 0) + (e.valor || 0)
  })
  const sortedCategories = Object.entries(expensesByCategory).sort((a, b) => b[1] - a[1])

  return (
    <div className="space-y-6 pb-12">
      {/* Header Profile Card */}
      <section className="bg-zinc-900 border border-zinc-800 rounded-2xl p-6 flex flex-col md:flex-row gap-6 items-center md:items-start relative overflow-hidden">
        <div className="absolute top-0 left-0 w-2 h-full bg-blue-600" />
        <PoliticianAvatar name={politician.nome} src={politician.foto} size={96} />
        <div className="space-y-3 flex-1 text-center md:text-left">
          <div className="space-y-1">
            <h1 className="text-3xl font-extrabold text-zinc-100">{politician.nome}</h1>
            <p className="text-zinc-400 flex items-center justify-center md:justify-start gap-1">
              <span className={`px-2 py-0.5 rounded text-xs font-bold mr-2 ${politician.tipo_parlamentar === 'SENATOR' ? 'bg-indigo-500/10 text-indigo-400 border border-indigo-500/20' : 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'}`}>
                {politician.tipo_parlamentar === 'SENATOR' ? 'SENADOR' : 'DEPUTADO FEDERAL'}
              </span>
              <Landmark size={16} />
              <span>{politician.partido || 'Sem Partido'}</span>
              <span>•</span>
              <MapPin size={16} />
              <span>{politician.estado || 'BR'}</span>
            </p>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 pt-3 border-t border-zinc-800 text-left">
            <div>
              <span className="text-xs text-zinc-500 uppercase font-semibold">Patrimônio Declarado</span>
              <p className="text-sm font-bold text-zinc-200 mt-0.5">
                {politician.patrimonio != null ? formatBRL(politician.patrimonio) : 'Não Declarado'}
              </p>
            </div>
            <div>
              <span className="text-xs text-zinc-500 uppercase font-semibold">Profissão</span>
              <p className="text-sm font-medium text-zinc-200 mt-0.5 truncate">{politician.profissao || 'Não informada'}</p>
            </div>
            <div>
              <span className="text-xs text-zinc-500 uppercase font-semibold">Escolaridade</span>
              <p className="text-sm font-medium text-zinc-200 mt-0.5 truncate">{politician.escolaridade || 'Não informada'}</p>
            </div>
            <div>
              <span className="text-xs text-zinc-500 uppercase font-semibold">Data de Nascimento</span>
              <p className="text-sm font-medium text-zinc-200 mt-0.5">
                {politician.data_nascimento ? new Date(politician.data_nascimento).toLocaleDateString('pt-BR') : '-'}
              </p>
            </div>
          </div>
          <div className="absolute top-4 right-4 z-10">
            <select
              value={selectedYear}
              onChange={(e) => setSelectedYear(e.target.value)}
              className="bg-zinc-950 border border-zinc-700 text-zinc-300 text-sm rounded-lg block w-full p-2.5 focus:border-blue-500 focus:ring-blue-500 hover:border-zinc-500 transition-colors cursor-pointer"
            >
              <option value="all">Todos os Anos</option>
              <option value="2025">2025</option>
              <option value="2024">2024</option>
              <option value="2023">2023</option>
              <option value="2022">2022</option>
              <option value="2021">2021</option>
              <option value="2020">2020</option>
              <option value="2019">2019</option>
            </select>
          </div>
        </div>
      </section>

      {/* Tabs */}
      <div className="border-b border-zinc-800 flex overflow-x-auto gap-2">
        {(['overview', 'expenses', 'attendance', 'bills', 'votes', 'timeline', 'attention'] as const).map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-4 py-2 text-sm font-semibold capitalize whitespace-nowrap border-b-2 transition duration-150 ${
              activeTab === tab
                ? 'border-blue-500 text-blue-400'
                : 'border-transparent text-zinc-400 hover:text-zinc-200 hover:border-zinc-700'
            }`}
          >
            {tab === 'overview' ? 'Visão Geral' :
             tab === 'expenses' ? 'Gastos' :
             tab === 'attendance' ? 'Presença' :
             tab === 'bills' ? 'Projetos' :
             tab === 'votes' ? 'Votações' :
             tab === 'timeline' ? 'Linha do Tempo' : 'Indicadores de Atenção'}
          </button>
        ))}
      </div>

      {/* Tab Contents */}
      <div className="bg-zinc-900 border border-zinc-800 rounded-2xl p-6 min-h-[300px]">
        {activeTab === 'overview' && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {/* Quick Metrics */}
            <div className="p-4 bg-zinc-950 border border-zinc-800 rounded-xl space-y-4">
              <h3 className="text-sm font-semibold text-zinc-400 uppercase tracking-wider">Gastos no Mandato</h3>
              <div className="flex items-center gap-3">
                <div className="p-3 bg-emerald-500/10 text-emerald-400 rounded-lg">
                  <DollarSign size={24} />
                </div>
                <div>
                  <p className="text-2xl font-black text-zinc-100">{formatBRL(totalExpenses)}</p>
                  <p className="text-xs text-zinc-500">CEAP consolidado</p>
                </div>
              </div>
            </div>

            <div className="p-4 bg-zinc-950 border border-zinc-800 rounded-xl space-y-4">
              <h3 className="text-sm font-semibold text-zinc-400 uppercase tracking-wider">Presença em Plenário</h3>
              <div className="flex items-center gap-3">
                <div className="p-3 bg-amber-500/10 text-amber-400 rounded-lg">
                  <Calendar size={24} />
                </div>
                <div>
                  <p className="text-2xl font-black text-zinc-100">{presenceRate.toFixed(1)}%</p>
                  <p className="text-xs text-zinc-500">{presenceSessions} de {totalSessions} sessões</p>
                </div>
              </div>
            </div>

            <div className="p-4 bg-zinc-950 border border-zinc-800 rounded-xl space-y-4">
              <h3 className="text-sm font-semibold text-zinc-400 uppercase tracking-wider">Produção Legislativa</h3>
              <div className="flex items-center gap-3">
                <div className="p-3 bg-violet-500/10 text-violet-400 rounded-lg">
                  <FileText size={24} />
                </div>
                <div>
                  <p className="text-2xl font-black text-zinc-100">{billsData?.total ?? 0}</p>
                  <p className="text-xs text-zinc-500">Propostas e relatorias</p>
                </div>
              </div>
            </div>

            <div className="md:col-span-3 space-y-3">
              <h3 className="text-lg font-bold">Resumo Profissional e Biográfico</h3>
              <p className="text-sm text-zinc-400 leading-relaxed">
                {politician.nome} é parlamentar representante do estado de {politician.estado} pelo partido {politician.partido}.
                Declarou ao Tribunal Superior Eleitoral um patrimônio total de {politician.patrimonio != null ? formatBRL(politician.patrimonio) : 'não informado'}.
                A sua atividade profissional principal cadastrada é {politician.profissao || 'não informada'} e possui nível de instrução correspondente a {politician.escolaridade || 'não informado'}.
              </p>
              {politician.url_oficial && (
                <a
                  href={politician.url_oficial}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1.5 text-xs text-blue-400 hover:underline pt-2"
                >
                  <Landmark size={14} />
                  Visitar Página Oficial do Mandato
                </a>
              )}
            </div>
          </div>
        )}

        {activeTab === 'expenses' && (
          <div className="space-y-6">
            <div className="flex flex-col md:flex-row gap-6">
              {/* Category list */}
              <div className="flex-1 space-y-4">
                <h3 className="text-lg font-bold">Gastos por Categoria</h3>
                <div className="space-y-3">
                  {sortedCategories.length === 0 ? (
                    <div className="text-zinc-500">Nenhuma despesa registrada.</div>
                  ) : (
                    sortedCategories.map(([cat, val]) => (
                      <div key={cat} className="space-y-1">
                        <div className="flex justify-between text-sm">
                          <span className="text-zinc-300 font-medium truncate max-w-md">{cat}</span>
                          <span className="text-zinc-400 font-semibold">{formatBRL(val)}</span>
                        </div>
                        <div className="w-full bg-zinc-800 h-2 rounded-full overflow-hidden">
                          <div
                            className="bg-emerald-500 h-full rounded-full"
                            style={{ width: `${totalExpenses > 0 ? (val / totalExpenses) * 100 : 0}%` }}
                          />
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </div>

              {/* Summary widget */}
              <div className="w-full md:w-80 p-5 bg-zinc-950 border border-zinc-800 rounded-xl space-y-4 self-start">
                <h4 className="font-bold text-zinc-300 border-b border-zinc-800 pb-2">Resumo Cota Parlamentar</h4>
                <div className="space-y-3">
                  <div className="flex justify-between text-sm">
                    <span className="text-zinc-500">Total Desembolsado:</span>
                    <span className="font-semibold text-zinc-200">{formatBRL(totalExpenses)}</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-zinc-500">Quantidade de Notas:</span>
                    <span className="font-semibold text-zinc-200">{expensesData?.total ?? 0}</span>
                  </div>
                </div>
              </div>
            </div>

            {/* Expenses Table */}
            <div className="space-y-3 pt-6 border-t border-zinc-800">
              <h3 className="text-lg font-bold">Detalhamento dos Últimos Lançamentos</h3>
              <div className="overflow-x-auto bg-zinc-950 border border-zinc-800 rounded-lg">
                <table className="w-full text-left border-collapse text-sm">
                  <thead>
                    <tr className="border-b border-zinc-800 text-zinc-500 uppercase text-xs">
                      <th className="p-3">Data</th>
                      <th className="p-3">Fornecedor</th>
                      <th className="p-3">Categoria</th>
                      <th className="p-3 text-right">Valor</th>
                    </tr>
                  </thead>
                  <tbody>
                    {expensesData?.items?.length === 0 ? (
                      <tr>
                        <td colSpan={4} className="p-4 text-center text-zinc-500">Nenhuma despesa detalhada.</td>
                      </tr>
                    ) : (
                      expensesData?.items?.map((exp: any) => (
                        <tr key={exp.id} className="border-t border-zinc-800 hover:bg-zinc-900 transition">
                          <td className="p-3 text-zinc-400">
                            {exp.data ? new Date(exp.data).toLocaleDateString('pt-BR') : '-'}
                          </td>
                          <td className="p-3">
                            <span className="font-medium text-zinc-200">{exp.fornecedor}</span>
                            <span className="block text-xxs text-zinc-500">{exp.cnpj}</span>
                          </td>
                          <td className="p-3 text-zinc-400">{exp.categoria}</td>
                          <td className="p-3 text-right font-semibold text-zinc-100">
                            {formatBRL(exp.valor)}
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'attendance' && (
          <div className="space-y-6">
            <div className="flex flex-col md:flex-row gap-6 items-center">
              {/* Custom SVG Radial Progress */}
              <div className="relative w-48 h-48 flex items-center justify-center bg-zinc-950 rounded-full border border-zinc-800 p-6">
                <svg className="w-full h-full transform -rotate-90">
                  <circle
                    cx="96"
                    cy="96"
                    r="80"
                    stroke="#27272a"
                    strokeWidth="12"
                    fill="transparent"
                  />
                  <circle
                    cx="96"
                    cy="96"
                    r="80"
                    stroke="#f59e0b"
                    strokeWidth="12"
                    fill="transparent"
                    strokeDasharray={2 * Math.PI * 80}
                    strokeDashoffset={2 * Math.PI * 80 * (1 - presenceRate / 100)}
                    strokeLinecap="round"
                    className="transition-all duration-1000 ease-out"
                  />
                </svg>
                <div className="absolute text-center">
                  <span className="text-3xl font-black text-zinc-100">{presenceRate.toFixed(1)}%</span>
                  <span className="block text-xxs text-zinc-500 uppercase font-semibold">Presença</span>
                </div>
              </div>

              <div className="flex-1 space-y-4 text-center md:text-left">
                <h3 className="text-xl font-bold">Assiduidade Plenária</h3>
                <p className="text-sm text-zinc-400 leading-relaxed max-w-xl">
                  A presença nas sessões deliberativas da casa legislativa é um indicador importante de atuação parlamentar direta.
                  Das <strong>{totalSessions}</strong> sessões registradas no período, o parlamentar registrou presença em <strong>{presenceSessions}</strong> e registrou ausências justificadas ou não justificadas em <strong>{totalSessions - presenceSessions}</strong> delas.
                </p>
              </div>
            </div>

            {/* Attendance Table */}
            <div className="space-y-3 pt-6 border-t border-zinc-800">
              <h3 className="text-lg font-bold">Histórico das Últimas Presenças</h3>
              <div className="overflow-x-auto bg-zinc-950 border border-zinc-800 rounded-lg">
                <table className="w-full text-left border-collapse text-sm">
                  <thead>
                    <tr className="border-b border-zinc-800 text-zinc-500 uppercase text-xs">
                      <th className="p-3">Data</th>
                      <th className="p-3">Situação</th>
                    </tr>
                  </thead>
                  <tbody>
                    {attendanceItems.length === 0 ? (
                      <tr>
                        <td colSpan={2} className="p-4 text-center text-zinc-500">Nenhum registro de presença encontrado.</td>
                      </tr>
                    ) : (
                      attendanceItems.map((att: any) => (
                        <tr key={att.id} className="border-t border-zinc-800 hover:bg-zinc-900 transition">
                          <td className="p-3 text-zinc-400">
                            {att.data ? new Date(att.data).toLocaleDateString('pt-BR') : '-'}
                          </td>
                          <td className="p-3">
                            <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded text-xs font-semibold ${
                              att.status === 'PRESENTE' ? 'bg-emerald-500/10 text-emerald-400' :
                              att.status === 'AUSENTE_JUSTIFICADO' ? 'bg-blue-500/10 text-blue-400' :
                              'bg-rose-500/10 text-rose-400'
                            }`}>
                              {att.status === 'PRESENTE' ? <CheckCircle size={12} /> : <Clock size={12} />}
                              {att.status}
                            </span>
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'bills' && (
          <div className="space-y-4">
            <h3 className="text-lg font-bold">Propostas Legislativas Apresentadas</h3>
            <div className="space-y-3">
              {billsData?.items?.length === 0 ? (
                <div className="text-zinc-500 py-4">Nenhum projeto de lei registrado.</div>
              ) : (
                billsData?.items?.map((bill: any) => (
                  <div key={bill.id} className="p-4 bg-zinc-950 border border-zinc-800 rounded-lg hover:border-zinc-700 transition space-y-2">
                    <div className="flex justify-between items-start">
                      <span className="px-2 py-0.5 bg-blue-500/10 text-blue-400 text-xs font-bold rounded border border-blue-500/20">
                        PL {bill.numero || 'S/N'}
                      </span>
                      <span className="text-xxs text-zinc-500">
                        {bill.created_at ? new Date(bill.created_at).toLocaleDateString('pt-BR') : ''}
                      </span>
                    </div>
                    <h4 className="font-semibold text-zinc-200 text-sm">{bill.titulo || 'Projeto de Lei'}</h4>
                    <p className="text-xs text-zinc-400 leading-relaxed">{bill.ementa || 'Sem ementa cadastrada.'}</p>
                    <div className="text-xxs text-zinc-500">
                      STATUS: <span className="font-semibold text-zinc-400">{bill.status || 'Em tramitação'}</span>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        )}

        {activeTab === 'votes' && (
          <div className="space-y-4">
            <h3 className="text-lg font-bold">Histórico de Votações em Sessão</h3>
            <div className="overflow-x-auto bg-zinc-950 border border-zinc-800 rounded-lg">
              <table className="w-full text-left border-collapse text-sm">
                <thead>
                  <tr className="border-b border-zinc-800 text-zinc-500 uppercase text-xs">
                    <th className="p-3">Data</th>
                    <th className="p-3">Projeto / Proposição</th>
                    <th className="p-3">Resultado</th>
                    <th className="p-3">Voto</th>
                  </tr>
                </thead>
                <tbody>
                  {votesData?.items?.length === 0 ? (
                    <tr>
                      <td colSpan={4} className="p-4 text-center text-zinc-500">Nenhum histórico de votação encontrado.</td>
                    </tr>
                  ) : (
                    votesData?.items?.map((v: any) => (
                      <tr key={v.id} className="border-t border-zinc-800 hover:bg-zinc-900 transition">
                        <td className="p-3 text-zinc-400">
                          {v.data ? new Date(v.data).toLocaleDateString('pt-BR') : '-'}
                        </td>
                        <td className="p-3 font-medium text-zinc-200">
                          {v.projeto || `Projeto ID:${v.projeto_id}`}
                        </td>
                        <td className="p-3 text-zinc-400">
                          {v.resultado || '-'}
                        </td>
                        <td className="p-3">
                          <span className={`inline-flex items-center px-2.5 py-0.5 rounded text-xs font-semibold ${
                            v.voto === 'Sim' || v.voto === 'SIM' || v.voto === 'Favorável' ? 'bg-emerald-500/10 text-emerald-400' :
                            v.voto === 'Não' || v.voto === 'NAO' || v.voto === 'Contrário' ? 'bg-rose-500/10 text-rose-400' :
                            'bg-zinc-800 text-zinc-400'
                          }`}>
                            {v.voto || 'Ausente'}
                          </span>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {activeTab === 'timeline' && (
          <div className="space-y-6">
            <h3 className="text-lg font-bold">Cronologia do Mandato</h3>
            <div className="relative border-l border-zinc-800 pl-6 ml-3 space-y-8">
              {timelineData?.items?.length === 0 ? (
                <div className="text-zinc-500 py-4 -ml-6">Nenhum evento registrado na timeline.</div>
              ) : (
                timelineData?.items?.map((event: any, index: number) => (
                  <div key={index} className="relative">
                    <span className="absolute -left-[31px] top-1.5 w-3.5 h-3.5 rounded-full border-2 border-zinc-900 bg-blue-500 flex items-center justify-center" />
                    <div className="space-y-1">
                      <span className="text-xxs font-semibold text-zinc-500">
                        {event.date ? new Date(event.date).toLocaleDateString('pt-BR') : ''}
                      </span>
                      <h4 className="font-semibold text-sm text-zinc-200">{event.title}</h4>
                      {event.details && <p className="text-xs text-zinc-400">{event.details}</p>}
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        )}

        {activeTab === 'attention' && (
          <div className="space-y-6">
            <div className="bg-zinc-950 border border-zinc-800 rounded-xl p-6 relative overflow-hidden">
              <div className={`absolute top-0 left-0 w-2 h-full ${
                attentionData?.grau === 'Elevado' ? 'bg-rose-500' :
                attentionData?.grau === 'Moderado' ? 'bg-amber-500' : 'bg-emerald-500'
              }`} />
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-2xl font-black">Score de Atenção: {attentionData?.score_atencao}/100</h3>
                  <p className="text-zinc-400 text-sm mt-1">Grau de Anomalias Estatísticas: <strong className="text-zinc-200 uppercase">{attentionData?.grau}</strong></p>
                </div>
              </div>
              <p className="text-xs text-zinc-500 italic mt-4 max-w-2xl leading-relaxed">
                {attentionData?.aviso_legal}
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="p-5 border border-zinc-800 bg-zinc-900 rounded-xl space-y-3">
                <h4 className="font-bold text-zinc-200">Justificativas</h4>
                {attentionData?.justificativas?.length > 0 ? (
                  <ul className="space-y-2">
                    {attentionData.justificativas.map((j: string, i: number) => (
                      <li key={i} className="flex gap-2 items-start text-sm text-zinc-300">
                        <span className="text-amber-500 mt-0.5">•</span>
                        <span>{j}</span>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-sm text-zinc-500">Nenhuma justificativa levantada.</p>
                )}
              </div>

              <div className="space-y-4">
                <div className="p-4 border border-zinc-800 bg-zinc-950 rounded-xl">
                  <h4 className="text-xs text-zinc-500 uppercase font-semibold">Crescimento Atípico (Z-Score)</h4>
                  <div className="mt-2 text-sm text-zinc-300 space-y-1">
                    <div className="flex justify-between"><span>Média Histórica:</span> <strong>{formatBRL(attentionData?.metricas?.crescimento?.media_historica || 0)}/mês</strong></div>
                    <div className="flex justify-between"><span>Média Atual:</span> <strong>{formatBRL(attentionData?.metricas?.crescimento?.media_atual || 0)}/mês</strong></div>
                    <div className="flex justify-between"><span>Z-Score:</span> <strong>{attentionData?.metricas?.crescimento?.z_score}</strong></div>
                  </div>
                </div>

                <div className="p-4 border border-zinc-800 bg-zinc-950 rounded-xl">
                  <h4 className="text-xs text-zinc-500 uppercase font-semibold">Concentração do Maior Fornecedor</h4>
                  <div className="mt-2 text-sm text-zinc-300 space-y-1">
                    <div className="flex justify-between"><span>Fornecedor:</span> <strong className="truncate max-w-[200px]">{attentionData?.metricas?.concentracao?.maior_fornecedor || '-'}</strong></div>
                    <div className="flex justify-between"><span>Valor:</span> <strong>{formatBRL(attentionData?.metricas?.concentracao?.valor_fornecedor || 0)}</strong></div>
                    <div className="flex justify-between"><span>Concentração:</span> <strong>{attentionData?.metricas?.concentracao?.percentual_maior_fornecedor}% ({attentionData?.metricas?.concentracao?.classificacao})</strong></div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
