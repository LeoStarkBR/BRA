/* eslint-disable @next/next/no-img-element */
import React from 'react'
import Providers from '../providers/Providers'
import '../styles/globals.css'
import Navbar from '../components/ui/Navbar'

export const metadata = {
  title: 'LegisData Brasil',
  description: 'Transparência e análise de dados públicos',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="pt-BR" suppressHydrationWarning>
      <body>
        <Providers>
          <div className="min-h-screen bg-zinc-950 text-zinc-100">
            <Navbar />
            <main className="container mx-auto p-6">{children}</main>
          </div>
        </Providers>
      </body>
    </html>
  )
}
