'use client'
import React, { useMemo, useState } from 'react'
import { ComposableMap, Geographies, Geography } from 'react-simple-maps'
import { scaleQuantile } from 'd3-scale'
import { useQuery } from '@tanstack/react-query'
import { Tooltip } from 'react-tooltip'
import api from '../../lib/api'

// O GeoJSON baixado
const geoUrl = '/brazil-states.json'

export default function BrazilMap() {
  const [tooltipContent, setTooltipContent] = useState('')

  const { data: stateData, isLoading } = useQuery({
    queryKey: ['summary-states'],
    queryFn: async () => {
      const res = await api.get('/summary/states')
      return res.data
    }
  })

  // Criar a escala de cores baseada nos valores que vieram da API
  const colorScale = useMemo(() => {
    if (!stateData) return () => '#27272a' // bg-zinc-800
    const values = Object.values(stateData) as number[]
    if (values.length === 0) return () => '#27272a'
    
    return scaleQuantile<string>()
      .domain(values)
      .range([
        '#1e3a8a', // blue-900
        '#1e40af', // blue-800
        '#1d4ed8', // blue-700
        '#2563eb', // blue-600
        '#3b82f6', // blue-500
        '#60a5fa', // blue-400
      ])
  }, [stateData])

  const formatBRL = (value: number) => {
    return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(value)
  }

  if (isLoading) {
    return <div className="h-96 flex items-center justify-center text-zinc-500">Carregando mapa...</div>
  }

  return (
    <div className="relative w-full h-[400px] bg-zinc-900/50 rounded-lg border border-zinc-800 flex items-center justify-center">
      <Tooltip id="my-tooltip" className="z-50 !bg-zinc-800 !text-zinc-100 !text-sm !font-semibold !px-3 !py-2 !rounded-md" />
      <ComposableMap
        projection="geoMercator"
        projectionConfig={{
          scale: 600,
          center: [-54, -15] // Centered on Brazil
        }}
        className="w-full h-full"
      >
        <Geographies geography={geoUrl}>
          {({ geographies }) =>
            geographies.map((geo) => {
              const stateCode = geo.properties.sigla // From click_that_hood dataset
              const stateName = geo.properties.name
              const value = stateData ? stateData[stateCode] : 0
              return (
                <Geography
                  key={geo.rsmKey}
                  geography={geo}
                  fill={value ? colorScale(value) : '#27272a'}
                  stroke="#18181b" // zinc-950
                  strokeWidth={0.5}
                  onMouseEnter={() => {
                    setTooltipContent(`${stateName}: ${formatBRL(value || 0)}`)
                  }}
                  onMouseLeave={() => {
                    setTooltipContent('')
                  }}
                  data-tooltip-id="my-tooltip"
                  data-tooltip-content={tooltipContent}
                  style={{
                    default: { outline: 'none' },
                    hover: { fill: '#38bdf8', outline: 'none', cursor: 'pointer' },
                    pressed: { outline: 'none' },
                  }}
                />
              )
            })
          }
        </Geographies>
      </ComposableMap>
    </div>
  )
}
