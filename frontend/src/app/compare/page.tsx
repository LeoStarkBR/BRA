'use client'
import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import api from '../../lib/api'
import Link from 'next/link'
import { X, Users, DollarSign, FileText, CheckCircle, Trash2, ArrowRight } from 'lucide-react'

type CompareItem = {
  politician_id: number
  nome: string
  partido?: string | null
  gastos: number
  presenca: number
  projetos: number
  votacoes: number
  patrimonio: number
}

export default function ComparePage() {
  const [selectedIds, setSelectedIds] = useState<number[]>([])
  const [searchQuery, setSearchQuery] = useState('')

  // Query to find politicians for autocomplete
  const { data: searchResults } = useQuery({
    queryKey: ['search-politicians-compare', searchQuery],
    queryFn: async () => {
      if (!searchQuery) return []
      const res = await api.get(`/search?q=${encodeURIComponent(searchQuery)}`)
      // filter only politicians
      return (res.data?.items || []).filter((item: any) => item.type === 'politician')
    },
    enabled: searchQuery.length > 1
  })

  // Query to fetch compared data
  const { data: compareData, isLoading } = useQuery({
    queryKey: ['compare-data', selectedIds],
    queryFn: async () => {
      if (selectedIds.length === 0) return { items: [] }
      const qs = selectedIds.map(id => `ids=${id}`).join('&')
      const res = await api.get(`/compare?${qs}`)
      return res.data
    },
    enabled: selectedIds.length > 0
  })

  const formatBRL = (value: number) => {
    return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL', maximumFractionDigits: 0 }).format(value)
  }

  const handleAdd = (id: number) => {
    if (selectedIds.includes(id)) return
    if (selectedIds.length >= 5) {
      alert('Máximo de 5 políticos permitidos simultaneamente.')
      return
    }
    setSelectedIds([...selectedIds, id])
    setSearchQuery('')
  }

  const handleRemove = (id: number) => {
    setSelectedIds(selectedIds.filter(x => x !== id))
  }

  const items: CompareItem[] = compareData?.items || []

  // Max values for chart scaling
  const maxExpenses = Math.max(...items.map(i => i.gastos), 1)
  const maxBills = Math.max(...items.map(i => i.projetos), 1)
  const maxAssets = Math.max(...items.map(i => i.patrimonio), 1)
  const maxPresence = Math.max(...items.map(i => i.presenca), 1)

  return (
    <div className="space-y-8 pb-12">
      {/* Search & Intro */}
      <section className="space-y-4">
        <div className="space-y-1">
          <h1 className="text-3xl font-extrabold text-zinc-100">Comparador de Parlamentares</h1>
          <p className="text-zinc-400 text-sm">Adicione até 5 deputados ou senadores para cruzar e analisar gastos, patrimônio, presença e leis apresentadas.</p>
        </div>

        <div className="relative max-w-md">
          <input
            type="text"
            placeholder="Pesquisar político para comparar..."
            value={searchQuery}
            onChange={e => setSearchQuery(e.target.value)}
            className="w-full px-4 py-2.5 bg-zinc-900 border border-zinc-800 rounded-lg text-zinc-200 outline-none focus:border-zinc-700"
          />
          {searchQuery.length > 1 && searchResults && (
            <div className="absolute left-0 right-0 mt-1 bg-zinc-900 border border-zinc-800 rounded-lg shadow-xl z-20 max-h-60 overflow-y-auto">
              {searchResults.length === 0 ? (
                <div className="p-3 text-sm text-zinc-500">Nenhum parlamentar encontrado.</div>
              ) : (
                searchResults.map((p: any) => (
                  <button
                    key={p.id}
                    onClick={() => handleAdd(p.id)}
                    className="w-full text-left p-3 hover:bg-zinc-800 border-b border-zinc-800/50 flex justify-between items-center text-sm"
                  >
                    <div>
                      <span className="font-semibold text-zinc-200">{p.title}</span>
                      <span className="block text-xxs text-zinc-500">{p.subtitle}</span>
                    </div>
                    <span className="text-xxs px-2 py-0.5 bg-blue-500/10 text-blue-400 border border-blue-500/20 rounded">
                      Adicionar
                    </span>
                  </button>
                ))
              )}
            </div>
          )}
        </div>
      </section>

      {/* Selected tags */}
      {items.length > 0 && (
        <div className="flex flex-wrap gap-2">
          {items.map(item => (
            <span
              key={item.politician_id}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-semibold bg-zinc-900 text-zinc-300 border border-zinc-800"
            >
              <span>{item.nome} {item.partido ? `(${item.partido})` : ''}</span>
              <button
                onClick={() => handleRemove(item.politician_id)}
                className="text-zinc-500 hover:text-zinc-300 transition"
              >
                <X size={14} />
              </button>
            </span>
          ))}
          <button
            onClick={() => setSelectedIds([])}
            className="text-xs text-rose-400 hover:underline inline-flex items-center gap-1 ml-2"
          >
            <Trash2 size={12} /> Limpar Comparação
          </button>
        </div>
      )}

      {/* Main Grid */}
      {selectedIds.length === 0 ? (
        <div className="bg-zinc-900/50 border border-zinc-800 rounded-2xl p-12 text-center text-zinc-500 space-y-3">
          <Users size={48} className="mx-auto text-zinc-700" />
          <p className="font-medium text-zinc-400">Nenhum parlamentar selecionado</p>
          <p className="text-xs max-w-sm mx-auto">Use a caixa de pesquisa acima para encontrar e adicionar parlamentares à comparação.</p>
        </div>
      ) : isLoading ? (
        <div className="text-center py-12 text-zinc-500">Buscando dados comparativos...</div>
      ) : (
        <div className="space-y-8">
          {/* Grid Cards side-by-side */}
          <div className={`grid grid-cols-1 md:grid-cols-${Math.min(items.length, 5)} gap-4`}>
            {items.map(item => (
              <div key={item.politician_id} className="bg-zinc-900 border border-zinc-800 rounded-xl p-5 relative overflow-hidden space-y-4">
                <div className="absolute top-0 left-0 w-full h-1.5 bg-gradient-to-r from-blue-500 to-indigo-600" />
                
                <div>
                  <h3 className="text-lg font-black text-zinc-100 truncate">{item.nome}</h3>
                  <span className="text-xs text-zinc-500 uppercase font-semibold">{item.partido || 'Sem Partido'}</span>
                </div>

                <div className="space-y-3 pt-3 border-t border-zinc-800 text-sm">
                  <div className="flex justify-between">
                    <span className="text-zinc-500">Gastos CEAP:</span>
                    <span className="font-bold text-zinc-200" suppressHydrationWarning>{formatBRL(item.gastos)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-zinc-500">Presença (Contador):</span>
                    <span className="font-semibold text-zinc-200">{item.presenca} sessões</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-zinc-500">Propostas de Lei:</span>
                    <span className="font-semibold text-zinc-200">{item.projetos}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-zinc-500">Patrimônio Declarado:</span>
                    <span className="font-semibold text-zinc-200" suppressHydrationWarning>{item.patrimonio > 0 ? formatBRL(item.patrimonio) : '-'}</span>
                  </div>
                </div>

                <div className="pt-2">
                  <Link
                    href={`/politicians/${item.politician_id}`}
                    className="text-xs text-blue-400 hover:underline inline-flex items-center gap-1"
                  >
                    Ver Perfil Completo <ArrowRight size={12} />
                  </Link>
                </div>
              </div>
            ))}
          </div>

          {/* Bar Charts Comparative Section */}
          <section className="bg-zinc-900 border border-zinc-800 rounded-2xl p-6 space-y-6">
            <h2 className="text-xl font-bold border-b border-zinc-800 pb-3">Comparativo Visual</h2>

            <div className="space-y-6">
              {/* Expenses Chart */}
              <div className="space-y-2">
                <h4 className="text-sm font-bold text-zinc-400 flex items-center gap-1.5">
                  <DollarSign size={16} className="text-emerald-400" /> Comparativo de Despesas
                </h4>
                <div className="space-y-2.5">
                  {items.map(item => (
                    <div key={item.politician_id} className="space-y-1">
                      <div className="flex justify-between text-xs text-zinc-400">
                        <span>{item.nome}</span>
                        <span className="font-semibold text-zinc-200" suppressHydrationWarning>{formatBRL(item.gastos)}</span>
                      </div>
                      <div className="w-full bg-zinc-950 h-3 rounded border border-zinc-800 overflow-hidden">
                        <div
                          className="bg-emerald-500 h-full rounded"
                          style={{ width: `${(item.gastos / maxExpenses) * 100}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Bills Chart */}
              <div className="space-y-2">
                <h4 className="text-sm font-bold text-zinc-400 flex items-center gap-1.5">
                  <FileText size={16} className="text-violet-400" /> Comparativo de Projetos Apresentados
                </h4>
                <div className="space-y-2.5">
                  {items.map(item => (
                    <div key={item.politician_id} className="space-y-1">
                      <div className="flex justify-between text-xs text-zinc-400">
                        <span>{item.nome}</span>
                        <span className="font-semibold text-zinc-200">{item.projetos} projetos</span>
                      </div>
                      <div className="w-full bg-zinc-950 h-3 rounded border border-zinc-800 overflow-hidden">
                        <div
                          className="bg-violet-500 h-full rounded"
                          style={{ width: `${(item.projetos / maxBills) * 100}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Assets Chart */}
              <div className="space-y-2">
                <h4 className="text-sm font-bold text-zinc-400 flex items-center gap-1.5">
                  <CheckCircle size={16} className="text-blue-400" /> Patrimônio Eleitoral Declarado
                </h4>
                <div className="space-y-2.5">
                  {items.map(item => (
                    <div key={item.politician_id} className="space-y-1">
                      <div className="flex justify-between text-xs text-zinc-400">
                        <span>{item.nome}</span>
                        <span className="font-semibold text-zinc-200" suppressHydrationWarning>{formatBRL(item.patrimonio)}</span>
                      </div>
                      <div className="w-full bg-zinc-950 h-3 rounded border border-zinc-800 overflow-hidden">
                        <div
                          className="bg-blue-500 h-full rounded"
                          style={{ width: `${(item.patrimonio / maxAssets) * 100}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </section>
        </div>
      )}
    </div>
  )
}
