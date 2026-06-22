'use client'
import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import api from '../../lib/api'
import Link from 'next/link'
import { ShieldAlert, ChevronLeft, ChevronRight, ArrowRight } from 'lucide-react'

type Alert = {
  id: number
  politician_id?: number | null
  tipo: string
  mensagem: string
  created_at: string
}

export default function AlertsPage() {
  const [page, setPage] = useState(1)
  const size = 15

  const { data, isLoading } = useQuery({
    queryKey: ['all-alerts', page],
    queryFn: async () => {
      const res = await api.get(`/alerts?page=${page}&size=${size}`)
      return res.data
    }
  })

  const items: Alert[] = data?.items || []
  const total = data?.total || 0
  const totalPages = Math.max(1, Math.ceil(total / size))

  return (
    <div className="space-y-6 pb-12 animate-fade-in">
      {/* Page Header */}
      <section className="flex flex-col md:flex-row gap-4 items-start md:items-end justify-between border-b border-zinc-800 pb-4">
        <div className="space-y-1">
          <h1 className="text-3xl font-extrabold text-zinc-100 flex items-center gap-2.5">
            <ShieldAlert className="text-rose-500" size={26} />
            Alertas e Anomalias do Sistema
          </h1>
          <p className="text-zinc-400 text-sm">Monitoramento automatizado de desvios estatísticos de gastos, assiduidade e eventos extraordinários.</p>
        </div>
      </section>

      {/* Main List */}
      <div className="space-y-3">
        {isLoading ? (
          <div className="text-center py-12 text-zinc-500">Buscando alertas de anomalias...</div>
        ) : items.length === 0 ? (
          <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-12 text-center text-zinc-500">
            Nenhum alerta ou anomalia foi catalogado no sistema.
          </div>
        ) : (
          items.map(alert => (
            <div
              key={alert.id}
              className="p-5 bg-zinc-900 border border-zinc-800 rounded-xl hover:border-zinc-700 transition duration-150 flex flex-col md:flex-row justify-between items-start md:items-center gap-4"
            >
              <div className="flex items-start gap-4">
                <div className={`p-2.5 rounded-lg border ${
                  alert.tipo === 'gasto_anormal' ? 'bg-rose-500/10 text-rose-400 border-rose-500/20' :
                  alert.tipo === 'ausencia_recorrente' ? 'bg-amber-500/10 text-amber-400 border-amber-500/20' :
                  'bg-blue-500/10 text-blue-400 border-blue-500/20'
                }`}>
                  <ShieldAlert size={20} />
                </div>
                <div className="space-y-1">
                  <p className="text-sm text-zinc-200 font-semibold leading-relaxed">{alert.mensagem}</p>
                  <div className="text-[10px] text-zinc-500 flex gap-2 font-mono">
                    <span className="uppercase">{alert.tipo.replace('_', ' ')}</span>
                    <span>•</span>
                    <span suppressHydrationWarning>{new Date(alert.created_at).toLocaleString('pt-BR')}</span>
                  </div>
                </div>
              </div>

              {alert.politician_id && (
                <Link
                  href={`/politicians/${alert.politician_id}`}
                  className="px-3 py-1.5 bg-zinc-950 hover:bg-zinc-800 border border-zinc-800 text-zinc-300 text-xs font-bold rounded-lg transition duration-150 inline-flex items-center gap-1 shrink-0 self-end md:self-auto"
                >
                  Ver Perfil <ArrowRight size={12} />
                </Link>
              )}
            </div>
          ))
        )}
      </div>

      {/* Pagination */}
      {!isLoading && totalPages > 1 && (
        <div className="flex items-center justify-between mt-6 bg-zinc-950 p-4 rounded-xl border border-zinc-850 text-xs">
          <span className="text-zinc-500">Total: {total} alertas</span>
          <div className="flex gap-2">
            <button
              onClick={() => setPage(p => Math.max(1, p - 1))}
              disabled={page <= 1}
              className="p-2 bg-zinc-900 hover:bg-zinc-800 rounded disabled:opacity-50 text-zinc-300"
            >
              <ChevronLeft size={16} />
            </button>
            <div className="px-3 py-2 bg-zinc-900 rounded text-zinc-300 font-semibold border border-zinc-800">
              {page} / {totalPages}
            </div>
            <button
              onClick={() => setPage(p => Math.min(totalPages, p + 1))}
              disabled={page >= totalPages}
              className="p-2 bg-zinc-900 hover:bg-zinc-800 rounded disabled:opacity-50 text-zinc-300"
            >
              <ChevronRight size={16} />
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
