'use client'
import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import api from '../../lib/api'
import { Activity, ShieldAlert, BarChart2, GitPullRequest, Search } from 'lucide-react'

export default function AnalyticsGlobalPage() {
  const [activeTab, setActiveTab] = useState<'recurrence' | 'centrality' | 'communities'>('recurrence')

  const { data: recurrenceData, isLoading: loadRec } = useQuery({
    queryKey: ['analytics_recurrence'],
    queryFn: async () => {
      const res = await api.get('/analytics/suppliers/recurrence')
      return res.data
    },
    enabled: activeTab === 'recurrence'
  })

  const { data: centralityData, isLoading: loadCent } = useQuery({
    queryKey: ['analytics_centrality'],
    queryFn: async () => {
      const res = await api.get('/analytics/network/centrality')
      return res.data
    },
    enabled: activeTab === 'centrality'
  })

  const { data: communitiesData, isLoading: loadCom } = useQuery({
    queryKey: ['analytics_communities'],
    queryFn: async () => {
      const res = await api.get('/analytics/network/communities')
      return res.data
    },
    enabled: activeTab === 'communities'
  })

  const formatBRL = (value: number) => {
    return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(value)
  }

  return (
    <div className="space-y-6 pb-12 max-w-6xl mx-auto">
      {/* Header */}
      <section className="bg-zinc-900 border border-zinc-800 rounded-2xl p-8 relative overflow-hidden">
        <div className="absolute top-0 left-0 w-2 h-full bg-blue-600" />
        <div className="flex items-center gap-4 mb-4">
          <div className="p-3 bg-blue-500/10 text-blue-500 rounded-lg">
            <Activity size={32} />
          </div>
          <div>
            <h1 className="text-3xl font-black text-zinc-100">Indicadores de Atenção Global</h1>
            <p className="text-zinc-400 text-sm mt-1">
              Explore padrões incomuns, anomalias estatísticas e centralidade de fornecedores através de métodos puramente objetivos (Z-Score, Jaccard, PageRank, Louvain).
            </p>
          </div>
        </div>
        
        <div className="bg-amber-500/10 border border-amber-500/20 rounded-lg p-4 mt-6 flex gap-3 items-start">
          <ShieldAlert className="text-amber-500 flex-shrink-0" size={20} />
          <p className="text-xs text-amber-500/90 leading-relaxed">
            <strong>Aviso Legal:</strong> O sistema jamais infere corrupção, fraude ou ilegalidade. Toda análise é matemática e relacional. Termos como "Esquema", "Fantasma" ou "Irregularidade" não são aplicáveis aos resultados desta página. As conclusões pertencem exclusivamente ao usuário cruzando dados.
          </p>
        </div>
      </section>

      {/* Tabs */}
      <div className="flex gap-2 border-b border-zinc-800 pb-px">
        <button
          onClick={() => setActiveTab('recurrence')}
          className={`flex items-center gap-2 px-4 py-2 text-sm font-semibold border-b-2 transition ${activeTab === 'recurrence' ? 'border-blue-500 text-blue-400' : 'border-transparent text-zinc-400 hover:text-zinc-200'}`}
        >
          <BarChart2 size={16} /> Recorrência de Empresa
        </button>
        <button
          onClick={() => setActiveTab('centrality')}
          className={`flex items-center gap-2 px-4 py-2 text-sm font-semibold border-b-2 transition ${activeTab === 'centrality' ? 'border-blue-500 text-blue-400' : 'border-transparent text-zinc-400 hover:text-zinc-200'}`}
        >
          <GitPullRequest size={16} /> Centralidade de Rede
        </button>
        <button
          onClick={() => setActiveTab('communities')}
          className={`flex items-center gap-2 px-4 py-2 text-sm font-semibold border-b-2 transition ${activeTab === 'communities' ? 'border-blue-500 text-blue-400' : 'border-transparent text-zinc-400 hover:text-zinc-200'}`}
        >
          <Search size={16} /> Detecção de Comunidades
        </button>
      </div>

      {/* Content */}
      <div className="bg-zinc-950 border border-zinc-800 rounded-2xl p-6 min-h-[400px]">
        
        {/* Recurrence Tab */}
        {activeTab === 'recurrence' && (
          <div className="space-y-4">
            <h3 className="text-xl font-bold">Fornecedores com Maior Recorrência (Cross-Parlamentar)</h3>
            <p className="text-sm text-zinc-400 mb-6">Lista de empresas e CNPJs que fornecem simultaneamente para dezenas de deputados ou senadores diferentes.</p>
            
            {loadRec ? <div className="text-zinc-500 text-sm">Calculando agrupamentos...</div> : (
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse text-sm">
                  <thead>
                    <tr className="border-b border-zinc-800 text-zinc-500 uppercase text-xs">
                      <th className="p-3">Empresa</th>
                      <th className="p-3">Qtd. Parlamentares</th>
                      <th className="p-3">Faixa de Atenção</th>
                      <th className="p-3 text-right">Volume Total</th>
                    </tr>
                  </thead>
                  <tbody>
                    {recurrenceData?.map((item: any, i: number) => (
                      <tr key={i} className="border-b border-zinc-800/50 hover:bg-zinc-900 transition">
                        <td className="p-3">
                          <span className="font-semibold text-zinc-200">{item.empresa}</span>
                          <span className="block text-xs text-zinc-500 font-mono mt-0.5">{item.cnpj}</span>
                        </td>
                        <td className="p-3 font-bold text-zinc-300">{item.qtd_parlamentares}</td>
                        <td className="p-3">
                          <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-bold ${
                            item.faixa === '20+ parlamentares' ? 'bg-rose-500/10 text-rose-400' :
                            item.faixa === '5-20 parlamentares' ? 'bg-amber-500/10 text-amber-400' : 'bg-emerald-500/10 text-emerald-400'
                          }`}>
                            {item.faixa}
                          </span>
                        </td>
                        <td className="p-3 text-right text-zinc-300 font-medium">{formatBRL(item.total_recebido)}</td>
                      </tr>
                    ))}
                    {!recurrenceData?.length && (
                      <tr><td colSpan={4} className="p-4 text-center text-zinc-500">Nenhum dado encontrado.</td></tr>
                    )}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}

        {/* Centrality Tab */}
        {activeTab === 'centrality' && (
          <div className="space-y-4">
            <h3 className="text-xl font-bold">Nós de Alta Centralidade (PageRank)</h3>
            <p className="text-sm text-zinc-400 mb-6">Execução do algoritmo PageRank no Neo4j GDS. Identifica quais parlamentares ou empresas funcionam como super-nós concentradores de volume financeiro ou conexões na rede pública.</p>
            
            {loadCent ? <div className="text-zinc-500 text-sm">Processando PageRank na rede de grafos...</div> : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {centralityData?.top_centralidade?.map((node: any, i: number) => (
                  <div key={i} className="p-4 border border-zinc-800 bg-zinc-900 rounded-lg flex justify-between items-center">
                    <span className="font-semibold text-zinc-200 truncate max-w-[250px]">{node.nome}</span>
                    <span className="px-3 py-1 bg-blue-500/10 text-blue-400 rounded font-mono text-sm border border-blue-500/20">
                      Score: {node.pagerank_score}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Communities Tab */}
        {activeTab === 'communities' && (
          <div className="space-y-4">
            <h3 className="text-xl font-bold">Clusters Naturais (Louvain Modularity)</h3>
            <p className="text-sm text-zinc-400 mb-6">Execução do algoritmo de Louvain para detectar comunidades altamente conectadas e isoladas do resto da rede.</p>
            
            {loadCom ? <div className="text-zinc-500 text-sm">Detectando comunidades via Louvain...</div> : (
              <div className="space-y-4">
                {communitiesData?.comunidades?.map((com: any, i: number) => (
                  <div key={i} className="p-5 border border-zinc-800 bg-zinc-900 rounded-lg space-y-4">
                    <div className="flex justify-between items-center border-b border-zinc-800 pb-3">
                      <span className="font-bold text-zinc-200">Comunidade #{com.community_id}</span>
                      <span className="text-xs font-semibold text-zinc-500 uppercase">Tamanho: {com.tamanho} nós</span>
                    </div>
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <span className="text-xs font-bold text-zinc-500 uppercase mb-2 block">Políticos na Amostra</span>
                        <ul className="text-sm text-zinc-300 space-y-1">
                          {com.politicos_amostra.map((p: string, idx: number) => <li key={idx}>• {p}</li>)}
                        </ul>
                      </div>
                      <div>
                        <span className="text-xs font-bold text-zinc-500 uppercase mb-2 block">Empresas na Amostra</span>
                        <ul className="text-sm text-zinc-300 space-y-1">
                          {com.empresas_amostra.map((e: string, idx: number) => <li key={idx}>• {e}</li>)}
                        </ul>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

      </div>
    </div>
  )
}
