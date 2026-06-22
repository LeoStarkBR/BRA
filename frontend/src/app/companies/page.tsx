'use client'
import React, { useState, useEffect } from 'react'
import { useQuery } from '@tanstack/react-query'
import api from '../../lib/api'
import { Landmark, Search, ChevronLeft, ChevronRight } from 'lucide-react'

type Company = {
  id: number
  nome: string
  cnpj?: string | null
  cidade?: string | null
  estado?: string | null
  atividade_principal?: string | null
  total_recebido?: number | null
}

function useDebounce<T>(value: T, delay = 450) {
  const [debounced, setDebounced] = useState(value)
  useEffect(() => {
    const t = setTimeout(() => setDebounced(value), delay)
    return () => clearTimeout(t)
  }, [value, delay])
  return debounced
}

export default function CompaniesPage() {
  const [q, setQ] = useState('')
  const [page, setPage] = useState(1)
  const size = 15

  const debouncedQ = useDebounce(q)

  // reset page when search query changes
  useEffect(() => {
    setPage(1)
  }, [debouncedQ])

  const { data, isLoading } = useQuery({
    queryKey: ['companies', page, debouncedQ],
    queryFn: async () => {
      const params: Record<string, any> = { page, size, order_by: 'total_recebido_desc' }
      if (debouncedQ) params.q = debouncedQ
      const query = new URLSearchParams(params).toString()
      const res = await api.get(`/companies?${query}`)
      return res.data
    }
  })

  const items: Company[] = data?.items || []
  const total = data?.total || 0
  const totalPages = Math.max(1, Math.ceil(total / size))

  const formatCNPJ = (cnpjStr?: string | null) => {
    if (!cnpjStr) return '-'
    const cleaned = cnpjStr.replace(/\D/g, '')
    if (cleaned.length === 14) {
      return cleaned.replace(/^(\d{2})(\d{3})(\d{3})(\d{4})(\d{2})$/, "$1.$2.$3/$4-$5")
    }
    return cnpjStr
  }

  const formatBRL = (value?: number | null) => {
    if (!value) return 'R$ 0,00'
    return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL', maximumFractionDigits: 2 }).format(value)
  }

  return (
    <div className="space-y-6 pb-12">
      {/* Page Title */}
      <section className="flex flex-col md:flex-row gap-4 items-start md:items-end justify-between">
        <div className="space-y-1">
          <h1 className="text-3xl font-extrabold text-zinc-100 flex items-center gap-2">
            <Landmark className="text-emerald-450" size={26} />
            Empresas Fornecedoras
          </h1>
          <p className="text-zinc-400 text-sm">Empresas e prestadores de serviços contratados via verba indenizatória pelos parlamentares.</p>
        </div>

        {/* Search */}
        <div className="relative w-full md:w-80">
          <input
            type="text"
            placeholder="Pesquisar por nome ou CNPJ..."
            value={q}
            onChange={e => setQ(e.target.value)}
            className="w-full px-3 py-2 pl-9 bg-zinc-900 border border-zinc-800 rounded-lg text-sm text-zinc-200 outline-none focus:border-zinc-700"
          />
          <Search className="absolute left-3 top-2.5 text-zinc-500" size={16} />
        </div>
      </section>

      {/* Table */}
      <div className="bg-zinc-900 border border-zinc-800 rounded-2xl overflow-hidden shadow-lg">
        {isLoading ? (
          <div className="text-center py-16 text-zinc-500">Carregando fornecedores...</div>
        ) : items.length === 0 ? (
          <div className="text-center py-16 text-zinc-500">Nenhum fornecedor registrado.</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-sm">
              <thead>
                <tr className="border-b border-zinc-800 text-zinc-500 uppercase text-xs">
                  <th className="p-4">Razão Social / Nome</th>
                  <th className="p-4">CNPJ</th>
                  <th className="p-4">Total Recebido</th>
                  <th className="p-4">Cidade / UF</th>
                  <th className="p-4">Atividade Principal</th>
                </tr>
              </thead>
              <tbody>
                {items.map(comp => (
                  <tr key={comp.id} className="border-t border-zinc-800/60 hover:bg-zinc-850/30 transition">
                    <td className="p-4 font-semibold text-zinc-250">{comp.nome}</td>
                    <td className="p-4 font-mono text-zinc-405 text-xs">{formatCNPJ(comp.cnpj)}</td>
                    <td className="p-4 font-bold text-emerald-400 text-sm whitespace-nowrap">{formatBRL(comp.total_recebido)}</td>
                    <td className="p-4 text-zinc-400">
                      {comp.cidade ? `${comp.cidade} - ${comp.estado || ''}` : comp.estado || '-'}
                    </td>
                    <td className="p-4 text-zinc-400 text-xs italic">{comp.atividade_principal || '-'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* Pagination controls */}
        {!isLoading && totalPages > 1 && (
          <div className="p-4 border-t border-zinc-800 bg-zinc-900/50 flex items-center justify-between text-xs">
            <span className="text-zinc-500">Total: {total} fornecedores</span>
            <div className="flex gap-2">
              <button
                onClick={() => setPage(p => Math.max(1, p - 1))}
                disabled={page <= 1}
                className="p-2 bg-zinc-850 hover:bg-zinc-800 rounded disabled:opacity-50 text-zinc-300"
              >
                <ChevronLeft size={16} />
              </button>
              <div className="px-3 py-2 bg-zinc-800 rounded text-zinc-300 font-semibold">
                {page} / {totalPages}
              </div>
              <button
                onClick={() => setPage(p => Math.min(totalPages, p + 1))}
                disabled={page >= totalPages}
                className="p-2 bg-zinc-850 hover:bg-zinc-800 rounded disabled:opacity-50 text-zinc-300"
              >
                <ChevronRight size={16} />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
