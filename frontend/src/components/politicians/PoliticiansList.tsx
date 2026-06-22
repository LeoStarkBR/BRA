'use client'
import React, { useState, useEffect } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import PoliticianAvatar from '../ui/PoliticianAvatar'
import { usePoliticians } from '../../hooks/usePoliticians'

type Politician = {
  id: number
  nome: string
  partido?: string | null
  estado?: string | null
  patrimonio?: number | null
}

function useDebounce<T>(value: T, delay = 400) {
  const [debounced, setDebounced] = useState(value)
  useEffect(() => {
    const t = setTimeout(() => setDebounced(value), delay)
    return () => clearTimeout(t)
  }, [value, delay])
  return debounced
}

export default function PoliticiansList() {
  const router = useRouter()
  const searchParams = useSearchParams()

  const initialPage = Number(searchParams?.get('page') ?? 1)
  const initialQ = searchParams?.get('nome') ?? ''
  const initialPartido = searchParams?.get('partido') ?? ''
  const initialEstado = searchParams?.get('estado') ?? ''
  const initialOrder = searchParams?.get('order_by') ?? 'nome'

  const [page, setPage] = useState(initialPage)
  const size = 20

  const [q, setQ] = useState(initialQ)
  const [partido, setPartido] = useState(initialPartido)
  const [estado, setEstado] = useState(initialEstado)
  const [orderBy, setOrderBy] = useState(initialOrder)

  const debouncedQ = useDebounce(q, 450)

  // keep page in sync when filters change
  useEffect(() => { setPage(1) }, [debouncedQ, partido, estado, orderBy])

  // update URL (replace) when filters or page change
  useEffect(() => {
    const params = new URLSearchParams()
    if (debouncedQ) params.set('nome', String(debouncedQ))
    if (partido) params.set('partido', partido)
    if (estado) params.set('estado', estado)
    if (orderBy) params.set('order_by', orderBy)
    if (page && page > 1) params.set('page', String(page))
    const qs = params.toString()
    const url = qs ? `/politicians?${qs}` : '/politicians'
    router.replace(url)
  }, [debouncedQ, partido, estado, orderBy, page, router])

  const { data, isLoading, isError } = usePoliticians(page, size, { q: debouncedQ || undefined, partido: partido || undefined, estado: estado || undefined, orderBy: orderBy || undefined })

  if (isLoading) return <div className="p-4">Carregando...</div>
  if (isError) return <div className="p-4 text-red-400">Erro ao carregar parlamentares</div>

  const items = data?.items || []
  const total = data?.total ?? 0
  const totalPages = Math.max(1, Math.ceil(total / size))

  return (
    <div>
      <div className="mb-4 flex flex-col md:flex-row gap-2 md:items-end md:justify-between">
        <div className="flex gap-2 w-full md:w-auto">
          <input value={q} onChange={e => setQ(e.target.value)} placeholder="Nome" className="px-3 py-2 bg-zinc-800 rounded w-full md:w-64" />
          <input value={partido} onChange={e => setPartido(e.target.value)} placeholder="Partido" className="px-3 py-2 bg-zinc-800 rounded w-32" />
          <input value={estado} onChange={e => setEstado(e.target.value)} placeholder="Estado" className="px-3 py-2 bg-zinc-800 rounded w-20" />
        </div>
        <div className="flex items-center gap-2">
          <label className="text-sm text-zinc-400">Ordenar:</label>
          <select value={orderBy} onChange={e => setOrderBy(e.target.value)} className="px-2 py-1 bg-zinc-800 rounded">
            <option value="nome">Nome</option>
            <option value="gastos">Maior gasto</option>
            <option value="patrimonio">Maior patrimônio</option>
            <option value="projetos">Mais projetos</option>
          </select>
        </div>
      </div>

      <div className="overflow-x-auto bg-zinc-900 rounded-md">
        <table className="w-full table-auto">
          <thead className="text-left text-sm text-zinc-400">
            <tr>
              <th className="p-3">Nome</th>
              <th className="p-3">Partido</th>
              <th className="p-3">Estado</th>
              <th className="p-3">Patrimônio</th>
            </tr>
          </thead>
          <tbody>
            {items.map((p: Politician) => (
              <tr key={p.id} onClick={() => router.push(`/politicians/${p.id}`)} className="border-t border-zinc-800 hover:bg-zinc-800 cursor-pointer">
                <td className="p-3 flex items-center gap-3">
                  <PoliticianAvatar name={p.nome} />
                  <div>
                    <div className="font-medium">{p.nome}</div>
                    <div className="text-xs text-zinc-400">{p.partido || ''} • {p.estado || ''}</div>
                  </div>
                </td>
                <td className="p-3">{p.partido || '-'}</td>
                <td className="p-3">{p.estado || '-'}</td>
                <td className="p-3">{p.patrimonio != null ? `R$ ${p.patrimonio}` : '-'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="flex items-center justify-between mt-4">
        <div className="text-sm text-zinc-400">Total: {total}</div>
        <div className="flex gap-2">
          <button onClick={() => setPage(old => Math.max(1, old - 1))} disabled={page<=1} className="px-3 py-1 bg-zinc-800 rounded disabled:opacity-50">Anterior</button>
          <div className="px-3 py-1 bg-zinc-700 rounded">{page} / {totalPages}</div>
          <button onClick={() => setPage(old => Math.min(totalPages, old + 1))} disabled={page>=totalPages} className="px-3 py-1 bg-zinc-800 rounded disabled:opacity-50">Próxima</button>
        </div>
      </div>
    </div>
  )
}
