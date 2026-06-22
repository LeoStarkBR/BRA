'use client'
import React from 'react'
import dynamic from 'next/dynamic'
const PoliticiansList = dynamic(() => import('../../components/politicians/PoliticiansList'), { ssr: false })

export default function PoliticiansPage() {
  return (
    <main className="p-6">
      <h2 className="text-2xl font-semibold mb-4">Parlamentares</h2>
      <PoliticiansList />
    </main>
  )
}
