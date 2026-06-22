'use client'
import React, { Suspense } from 'react'
import { useSearchParams } from 'next/navigation'
import { useQuery } from '@tanstack/react-query'
import api from '../../lib/api'
import Link from 'next/link'
import { Users, Landmark, FileText, Search, ArrowRight } from 'lucide-react'

type SearchItem = {
  type: 'politician' | 'company' | 'bill'
  id: number
  title: string
  subtitle?: string | null
}

function SearchContent() {
  const searchParams = useSearchParams()
  const q = searchParams?.get('q') ?? ''

  const { data, isLoading } = useQuery({
    queryKey: ['search-results', q],
    queryFn: async () => {
      if (!q) return { items: [] }
      const res = await api.get(`/search?q=${encodeURIComponent(q)}`)
      return res.data
    },
    enabled: q.length > 0
  })

  const items: SearchItem[] = data?.items || []

  // Group by type
  const politicians = items.filter(x => x.type === 'politician')
  const companies = items.filter(x => x.type === 'company')
  const bills = items.filter(x => x.type === 'bill')

  const renderSection = (title: string, list: SearchItem[], icon: React.ReactNode, getLink: (item: SearchItem) => string) => {
    if (list.length === 0) return null
    return (
      <div className="space-y-3">
        <h2 className="text-base font-bold text-zinc-400 flex items-center gap-2 border-b border-zinc-800 pb-2">
          {icon}
          {title} ({list.length})
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {list.map(item => (
            <Link
              key={item.id}
              href={getLink(item)}
              className="p-4 bg-zinc-900 border border-zinc-800 hover:border-zinc-700 rounded-lg flex items-center justify-between group transition"
            >
              <div className="space-y-1 min-w-0">
                <h3 className="font-semibold text-zinc-200 truncate pr-4 text-sm">{item.title}</h3>
                {item.subtitle && <p className="text-xxs text-zinc-500 font-mono truncate">{item.subtitle}</p>}
              </div>
              <ArrowRight size={14} className="text-zinc-650 group-hover:translate-x-1 group-hover:text-zinc-300 transition" />
            </Link>
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6 pb-12">
      {/* Search Header */}
      <section className="space-y-2">
        <h1 className="text-3xl font-extrabold text-zinc-100 flex items-center gap-2.5">
          <Search className="text-blue-500" size={26} />
          Resultados da Busca
        </h1>
        {q ? (
          <p className="text-zinc-400 text-sm">
            Exibindo correspondências para a pesquisa: <strong className="text-zinc-200">"{q}"</strong>
          </p>
        ) : (
          <p className="text-zinc-400 text-sm">Digite uma consulta para pesquisar no banco de dados.</p>
        )}
      </section>

      {/* Results Container */}
      {!q ? (
        <div className="bg-zinc-900/40 border border-zinc-800 rounded-2xl p-12 text-center text-zinc-650">
          Nenhuma pesquisa realizada. Use a barra de pesquisa no menu superior.
        </div>
      ) : isLoading ? (
        <div className="text-center py-12 text-zinc-500">Buscando correspondências...</div>
      ) : items.length === 0 ? (
        <div className="bg-zinc-900/40 border border-zinc-800 rounded-2xl p-12 text-center text-zinc-500 space-y-2">
          <p className="font-semibold">Nenhum resultado encontrado</p>
          <p className="text-xs">Não encontramos correspondências para a sua consulta nas tabelas de parlamentares, fornecedores ou leis.</p>
        </div>
      ) : (
        <div className="space-y-8">
          {renderSection(
            "Parlamentares",
            politicians,
            <Users size={16} className="text-blue-400" />,
            (item) => `/politicians/${item.id}`
          )}

          {renderSection(
            "Empresas / Fornecedores",
            companies,
            <Landmark size={16} className="text-emerald-400" />,
            (item) => `/companies?q=${encodeURIComponent(item.title)}`
          )}

          {renderSection(
            "Proposições / Projetos",
            bills,
            <FileText size={16} className="text-violet-400" />,
            (item) => `/politicians` // bills are tied to politicians, link to general page or profile
          )}
        </div>
      )}
    </div>
  )
}

export default function SearchPage() {
  return (
    <Suspense fallback={<div className="p-8 text-center text-zinc-500">Carregando busca...</div>}>
      <SearchContent />
    </Suspense>
  )
}
