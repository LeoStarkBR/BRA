'use client'
import React from 'react'
import { useQuery } from '@tanstack/react-query'
import api from '../lib/api'
import MetricCard from '../components/ui/MetricCard'
import BrazilMap from '../components/ui/BrazilMap'
import Link from 'next/link'
import { Users, DollarSign, FileText, Calendar, ShieldAlert, GitFork, Trophy, ArrowRight, MapPin } from 'lucide-react'

export default function Home() {
// ... existing queries ...
  const { data: summary, isLoading: loadingSummary } = useQuery({
    queryKey: ['summary'],
    queryFn: async () => {
      const res = await api.get('/summary')
      return res.data
    }
  })

  const { data: alertsData, isLoading: loadingAlerts } = useQuery({
    queryKey: ['recent-alerts'],
    queryFn: async () => {
      const res = await api.get('/alerts?size=5')
      return res.data
    }
  })

  const formatBRL = (value: number) => {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: 'BRL'
    }).format(value)
  }

  const alerts = alertsData?.items || []

  return (
    <div className="space-y-8 pb-12 animate-fade-in">
      {/* Hero Section */}
      <section className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-blue-950/40 via-zinc-900 to-zinc-950 border border-zinc-800 p-8 md:p-12">
        <div className="absolute top-0 right-0 -mt-10 -mr-10 w-96 h-96 bg-blue-500/10 rounded-full blur-3xl" />
        <div className="relative z-10 max-w-2xl space-y-4">
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium bg-blue-500/10 text-blue-400 border border-blue-500/20">
            Dados Governamentais Abertos e Transparentes
          </span>
          <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight bg-gradient-to-r from-zinc-50 via-zinc-200 to-zinc-400 bg-clip-text text-transparent">
            O radar da Política Brasileira
          </h1>
          <p className="text-zinc-400 text-lg leading-relaxed">
            Plataforma neutra e objetiva que consolida os gastos, presença parlamentar, proposições de lei e redes de influência de deputados e senadores.
          </p>
          <div className="flex flex-wrap gap-3 pt-2">
            <Link
              href="/politicians"
              className="px-5 py-2.5 bg-blue-600 hover:bg-blue-500 text-white font-medium rounded-lg shadow-lg hover:shadow-blue-500/25 transition duration-200 flex items-center gap-2"
            >
              Explorar Parlamentares
              <ArrowRight size={16} />
            </Link>
            <Link
              href="/graph"
              className="px-5 py-2.5 bg-zinc-800 hover:bg-zinc-700 text-zinc-200 font-medium rounded-lg border border-zinc-700 transition duration-200"
            >
              Ver Rede de Relacionamentos
            </Link>
          </div>
        </div>
      </section>

      {/* Metrics Section */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Parlamentares"
          value={loadingSummary ? '...' : <span suppressHydrationWarning>{summary?.total_politicians ?? '0'}</span>}
          description="Deputados cadastrados"
          icon={<Users className="text-blue-400" size={20} />}
        />
        <MetricCard
          title="Total de Gastos"
          value={loadingSummary ? '...' : <span suppressHydrationWarning>{formatBRL(summary?.total_expenses ?? 0)}</span>}
          description="Cota parlamentar (CEAP)"
          icon={<DollarSign className="text-emerald-400" size={20} />}
        />
        <MetricCard
          title="Projetos de Lei"
          value={loadingSummary ? '...' : <span suppressHydrationWarning>{summary?.total_bills ?? '0'}</span>}
          description="Proposições e relatorias"
          icon={<FileText className="text-violet-400" size={20} />}
        />
        <MetricCard
          title="Presenças em Sessões"
          value={loadingSummary ? '...' : <span suppressHydrationWarning>{summary?.total_attendance ?? '0'}</span>}
          description="Sessões ordinárias e solenes"
          icon={<Calendar className="text-amber-400" size={20} />}
        />
      </section>

      {/* Map Section */}
      <section className="border border-zinc-800 bg-zinc-900 rounded-2xl p-6">
        <div className="flex items-center gap-2 border-b border-zinc-800 pb-4 mb-4">
          <MapPin className="text-emerald-500" size={20} />
          <h2 className="text-xl font-bold text-zinc-100">Distribuição Geográfica de Gastos</h2>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="md:col-span-2">
            <BrazilMap />
          </div>
          <div className="flex flex-col justify-center space-y-4">
            <div className="bg-zinc-800/50 p-4 rounded-lg">
              <h3 className="text-sm font-semibold text-zinc-400 mb-1">Concentração</h3>
              <p className="text-2xl font-bold text-zinc-100">Custo por Estado</p>
              <p className="text-sm text-zinc-500 mt-2">
                O mapa ao lado ilustra o volume total de despesas reembolsadas pelos deputados e senadores de cada unidade federativa. Cores mais escuras indicam maior volume de gastos.
              </p>
            </div>
            <div className="bg-blue-900/20 border border-blue-800/50 p-4 rounded-lg">
              <p className="text-sm text-blue-300">
                Passe o mouse sobre os estados para visualizar o montante exato utilizado em cada UF.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Main Grid: Alerts & Quick Features */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left Columns: Recent Alerts */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between border-b border-zinc-800 pb-3">
            <h2 className="text-xl font-bold flex items-center gap-2">
              <ShieldAlert className="text-rose-500" size={20} />
              Alertas e Anomalias Recentes
            </h2>
            <Link href="/alerts" className="text-sm text-blue-400 hover:underline">
              Ver todos
            </Link>
          </div>

          <div className="space-y-3">
            {loadingAlerts ? (
              <div className="text-zinc-500 py-4 text-center">Carregando alertas...</div>
            ) : alerts.length === 0 ? (
              <div className="bg-zinc-900/50 border border-zinc-800 rounded-lg p-6 text-center text-zinc-500">
                Nenhum alerta ou anomalia foi detectado recentemente no sistema.
              </div>
            ) : (
              alerts.map((alert: any) => (
                <div
                  key={alert.id}
                  className="p-4 bg-zinc-900 border border-zinc-800 rounded-lg hover:border-zinc-700 transition duration-150 flex items-start gap-3"
                >
                  <div className={`p-2 rounded ${
                    alert.tipo === 'gasto_anormal' ? 'bg-rose-500/10 text-rose-400' :
                    alert.tipo === 'ausencia_recorrente' ? 'bg-amber-500/10 text-amber-400' :
                    'bg-blue-500/10 text-blue-400'
                  }`}>
                    <ShieldAlert size={18} />
                  </div>
                  <div className="space-y-1">
                    <p className="text-sm text-zinc-200 font-medium">{alert.mensagem}</p>
                    <div className="text-xs text-zinc-500 flex gap-2">
                      <span>{alert.tipo.replace('_', ' ').toUpperCase()}</span>
                      <span>•</span>
                      <span suppressHydrationWarning>{new Date(alert.created_at).toLocaleDateString('pt-BR')}</span>
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Right Column: Quick Navigation Tiles */}
        <div className="space-y-4">
          <div className="border-b border-zinc-800 pb-3">
            <h2 className="text-xl font-bold">Ferramentas de Análise</h2>
          </div>

          <div className="grid grid-cols-1 gap-4">
            <Link
              href="/compare"
              className="group p-5 bg-zinc-900 border border-zinc-800 hover:border-blue-500/50 rounded-xl transition duration-200 flex items-center justify-between"
            >
              <div className="flex items-center gap-3">
                <div className="p-3 bg-zinc-800 group-hover:bg-blue-600/10 rounded-lg text-zinc-400 group-hover:text-blue-400 transition duration-200">
                  <GitFork size={20} />
                </div>
                <div>
                  <h3 className="font-semibold text-zinc-200">Comparador</h3>
                  <p className="text-xs text-zinc-500">Compare até 5 parlamentares side-by-side</p>
                </div>
              </div>
              <ArrowRight size={16} className="text-zinc-500 group-hover:translate-x-1 transition duration-200" />
            </Link>

            <Link
              href="/graph"
              className="group p-5 bg-zinc-900 border border-zinc-800 hover:border-purple-500/50 rounded-xl transition duration-200 flex items-center justify-between"
            >
              <div className="flex items-center gap-3">
                <div className="p-3 bg-zinc-800 group-hover:bg-purple-600/10 rounded-lg text-zinc-400 group-hover:text-purple-400 transition duration-200">
                  <GitFork size={20} />
                </div>
                <div>
                  <h3 className="font-semibold text-zinc-200">Rede de Relacionamentos</h3>
                  <p className="text-xs text-zinc-500">Navegue no grafo de fornecedores e sócios</p>
                </div>
              </div>
              <ArrowRight size={16} className="text-zinc-500 group-hover:translate-x-1 transition duration-200" />
            </Link>

            <Link
              href="/rankings"
              className="group p-5 bg-zinc-900 border border-zinc-800 hover:border-amber-500/50 rounded-xl transition duration-200 flex items-center justify-between"
            >
              <div className="flex items-center gap-3">
                <div className="p-3 bg-zinc-800 group-hover:bg-amber-600/10 rounded-lg text-zinc-400 group-hover:text-amber-400 transition duration-200">
                  <Trophy size={20} />
                </div>
                <div>
                  <h3 className="font-semibold text-zinc-200">Rankings de Performance</h3>
                  <p className="text-xs text-zinc-500">Maiores gastos, presenças e projetos</p>
                </div>
              </div>
              <ArrowRight size={16} className="text-zinc-500 group-hover:translate-x-1 transition duration-200" />
            </Link>
          </div>
        </div>
      </div>
    </div>
  )
}
