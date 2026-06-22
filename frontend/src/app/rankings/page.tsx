'use client'
import React from 'react'
import { useQuery } from '@tanstack/react-query'
import api from '../../lib/api'
import Link from 'next/link'
import { Trophy, DollarSign, Calendar, FileText, CheckCircle } from 'lucide-react'

export default function RankingsPage() {
  const { data, isLoading } = useQuery({
    queryKey: ['rankings'],
    queryFn: async () => {
      const res = await api.get('/rankings?limit=10')
      return res.data
    }
  })

  const formatBRL = (value: number) => {
    return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL', maximumFractionDigits: 0 }).format(value)
  }

  if (isLoading) return <div className="p-8 text-center text-zinc-500">Carregando rankings...</div>

  const maioresGastos = data?.maiores_gastos || []
  const maisPresentes = data?.mais_presentes || []
  const maisProjetos = data?.mais_projetos || []
  const maiorPatrimonio = data?.maior_patrimonio || []

  const renderRankList = (
    title: string,
    items: any[],
    icon: React.ReactNode,
    valueKey: string,
    valueFormatter: (val: any) => string
  ) => {
    return (
      <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-5 space-y-4">
        <div className="flex items-center gap-2 border-b border-zinc-800 pb-3">
          <div className="p-2 bg-zinc-950 rounded-lg border border-zinc-850">
            {icon}
          </div>
          <h3 className="font-bold text-zinc-200 text-sm leading-tight">{title}</h3>
        </div>

        <div className="space-y-2">
          {items.length === 0 ? (
            <div className="text-zinc-650 text-xs text-center py-6">Sem dados disponíveis.</div>
          ) : (
            items.map((item, idx) => {
              const rank = idx + 1
              return (
                <div
                  key={item.politician_id}
                  className="flex items-center justify-between p-2 rounded hover:bg-zinc-800/40 transition text-xs"
                >
                  <div className="flex items-center gap-3 min-w-0">
                    <span className={`w-5 h-5 rounded-full flex items-center justify-center font-bold text-xxs ${
                      rank === 1 ? 'bg-amber-500/25 text-amber-400 border border-amber-500/30' :
                      rank === 2 ? 'bg-zinc-300/20 text-zinc-300 border border-zinc-400/30' :
                      rank === 3 ? 'bg-amber-700/25 text-amber-600 border border-amber-700/30' :
                      'text-zinc-500'
                    }`}>
                      {rank}
                    </span>
                    <div className="min-w-0">
                      <Link
                        href={`/politicians/${item.politician_id}`}
                        className="font-semibold text-zinc-200 hover:text-blue-400 hover:underline truncate block"
                      >
                        {item.nome}
                      </Link>
                      <span className="text-[10px] text-zinc-500 uppercase">{item.partido || 'Sem Partido'}</span>
                    </div>
                  </div>
                  <span className="font-bold text-zinc-300 whitespace-nowrap" suppressHydrationWarning>
                    {valueFormatter(item[valueKey])}
                  </span>
                </div>
              )
            })
          )}
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6 pb-12">
      {/* Page Title */}
      <section className="space-y-1">
        <h1 className="text-3xl font-extrabold text-zinc-100 flex items-center gap-2.5">
          <Trophy className="text-amber-500" size={28} />
          Rankings de Atuação
        </h1>
        <p className="text-zinc-400 text-sm">Classificação objetiva baseada em dados reais de gastos, assiduidade e produção legislativa.</p>
      </section>

      {/* Grid containing the 4 rankings */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {renderRankList(
          "Maiores Gastos (Cota)",
          maioresGastos,
          <DollarSign className="text-emerald-400" size={16} />,
          "valor",
          (v) => formatBRL(v)
        )}
        
        {renderRankList(
          "Assiduidade (Presença)",
          maisPresentes,
          <Calendar className="text-amber-400" size={16} />,
          "presenca",
          (v) => `${v} sessões`
        )}

        {renderRankList(
          "Produção de Projetos",
          maisProjetos,
          <FileText className="text-violet-400" size={16} />,
          "projetos",
          (v) => `${v} leis`
        )}

        {renderRankList(
          "Maior Patrimônio Declarado",
          maiorPatrimonio,
          <CheckCircle className="text-blue-400" size={16} />,
          "patrimonio",
          (v) => formatBRL(v)
        )}
      </div>
    </div>
  )
}
