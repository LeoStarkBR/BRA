'use client'
import React, { useState } from 'react'
import Link from 'next/link'
import { useTheme } from 'next-themes'
import { Sun, Moon, Search, Menu, X } from 'lucide-react'
import { useRouter } from 'next/navigation'

export default function Navbar() {
  const { theme, setTheme } = useTheme()
  const router = useRouter()
  const [q, setQ] = useState('')
  const [open, setOpen] = useState(false)

  function onSearch(e: React.FormEvent) {
    e.preventDefault()
    if (!q) return
    router.push(`/search?q=${encodeURIComponent(q)}`)
    setOpen(false)
  }

  return (
    <header className="bg-zinc-900 border-b border-zinc-800">
      <div className="container mx-auto flex items-center justify-between p-4">
        <div className="flex items-center gap-4">
          <Link href="/" className="text-xl font-bold flex items-center gap-2">
            <span className="text-xl mr-2">🇧🇷</span>
            <span>LegisData Brasil</span>
          </Link>
          <nav className="hidden md:flex gap-3 text-sm text-zinc-300">
            <Link href="/politicians">Parlamentares</Link>
            <Link href="/rankings">Rankings</Link>
            <Link href="/companies">Empresas</Link>
            <Link href="/compare">Comparador</Link>
            <Link href="/graph">Rede</Link>
            <Link href="/alerts">Alertas</Link>
          </nav>
        </div>

        <div className="flex items-center gap-3">
          <form onSubmit={onSearch} className="hidden sm:flex items-center bg-zinc-800 rounded-md px-2">
            <input value={q} onChange={e => setQ(e.target.value)} placeholder="Pesquisar..." className="bg-transparent outline-none px-2 py-1 text-sm text-zinc-200" />
            <button type="submit" className="p-1"><Search size={16} /></button>
          </form>

          <button aria-label="Toggle theme" onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')} className="p-2 rounded-md hover:bg-zinc-800">
            {theme === 'dark' ? <Sun size={16} /> : <Moon size={16} />}
          </button>

          <button className="md:hidden p-2 rounded-md hover:bg-zinc-800" onClick={() => setOpen(o => !o)} aria-label="Menu">
            {open ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>
      </div>

      {/* mobile menu */}
      {open && (
        <div className="md:hidden bg-zinc-900 border-t border-zinc-800">
          <div className="p-3">
            <form onSubmit={onSearch} className="flex items-center gap-2">
              <input value={q} onChange={e => setQ(e.target.value)} placeholder="Pesquisar..." className="w-full px-3 py-2 bg-zinc-800 rounded" />
              <button className="px-3 py-2 bg-blue-600 rounded text-white">Buscar</button>
            </form>
            <nav className="mt-3 flex flex-col gap-2 text-zinc-200">
              <Link href="/politicians" onClick={() => setOpen(false)}>Parlamentares</Link>
              <Link href="/rankings" onClick={() => setOpen(false)}>Rankings</Link>
              <Link href="/companies" onClick={() => setOpen(false)}>Empresas</Link>
              <Link href="/compare" onClick={() => setOpen(false)}>Comparador</Link>
              <Link href="/graph" onClick={() => setOpen(false)}>Rede</Link>
              <Link href="/alerts" onClick={() => setOpen(false)}>Alertas</Link>
            </nav>
          </div>
        </div>
      )}
    </header>
  )
}
