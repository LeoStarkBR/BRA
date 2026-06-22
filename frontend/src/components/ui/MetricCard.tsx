import React from 'react'

type Props = {
  title: string
  value: string | number | React.ReactNode
  description?: string
  icon?: React.ReactNode
}

export default function MetricCard({ title, value, description, icon }: Props) {
  return (
    <div className="p-5 bg-zinc-900 border border-zinc-800 rounded-xl shadow-md hover:border-zinc-700 transition duration-200 flex justify-between items-start">
      <div className="space-y-2">
        <div className="text-xs font-semibold uppercase tracking-wider text-zinc-500">{title}</div>
        <div className="text-2xl font-bold tracking-tight text-zinc-100">{value}</div>
        {description && <div className="text-xs text-zinc-400">{description}</div>}
      </div>
      {icon && <div className="p-2.5 bg-zinc-950 rounded-lg border border-zinc-800">{icon}</div>}
    </div>
  )
}
