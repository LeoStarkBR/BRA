'use client'
import React, { useState, useEffect, useRef } from 'react'
import { useQuery } from '@tanstack/react-query'
import api from '../../lib/api'
import { GitFork, Search, Landmark, MapPin, ZoomIn, ZoomOut, RotateCcw } from 'lucide-react'

// Safe dynamic import is done by placing the rendering logic in a component that runs only in browser
export default function GraphPage() {
  const [selectedPolId, setSelectedPolId] = useState<number | null>(null)
  const [searchQuery, setSearchQuery] = useState('')
  const [activeNode, setActiveNode] = useState<any>(null)
  
  const containerRef = useRef<HTMLDivElement>(null)
  const cyRef = useRef<any>(null)

  // Query graph data
  const { data: graphData, isLoading: loadGraph } = useQuery({
    queryKey: ['graph-data', selectedPolId],
    queryFn: async () => {
      const url = selectedPolId ? `/graph?politician_id=${selectedPolId}` : '/graph'
      const res = await api.get(url)
      return res.data
    }
  })

  // Query politicians search for autocomplete
  const { data: searchResults } = useQuery({
    queryKey: ['search-politicians-graph', searchQuery],
    queryFn: async () => {
      if (!searchQuery) return []
      const res = await api.get(`/search?q=${encodeURIComponent(searchQuery)}`)
      return (res.data?.items || []).filter((item: any) => item.type === 'politician')
    },
    enabled: searchQuery.length > 1
  })

  // Render cytoscape
  useEffect(() => {
    if (typeof window === 'undefined' || !containerRef.current || !graphData) return

    // Import cytoscape dynamically inside useEffect to ensure browser environment
    Promise.all([
      import('cytoscape'),
      import('cytoscape-fcose')
    ]).then(([cytoscapeModule, fcoseModule]) => {
      const cytoscape = cytoscapeModule.default
      const fcose = fcoseModule.default
      cytoscape.use(fcose)

      // Map elements to cytoscape format
      const cyNodes = (graphData.nodes || []).map((n: any) => ({
        group: 'nodes',
        data: {
          id: n.data.id,
          label: n.data.label,
          type: n.data.type,
          ...n.data.properties
        }
      }))

      const cyEdges = (graphData.edges || []).map((e: any) => ({
        group: 'edges',
        data: {
          id: e.data.id,
          source: e.data.source,
          target: e.data.target,
          label: e.data.label,
          ...e.data.properties
        }
      }))

      const elements = [...cyNodes, ...cyEdges]

      // Initialize cytoscape instance
      const cy = cytoscape({
        container: containerRef.current,
        elements: elements,
        style: [
          {
            selector: 'node',
            style: {
              'label': 'data(label)',
              'text-valign': 'bottom',
              'text-margin-y': 6,
              'color': '#cbd5e1', // slate-300
              'font-size': '11px',
              'background-color': '#475569',
              'text-wrap': 'ellipsis',
              'text-max-width': '80px',
              'width': '24px',
              'height': '24px',
              'transition-property': 'background-color, border-color, border-width',
              'transition-duration': 0.15
            }
          },
          {
            selector: 'node[type="POLITICIAN"]',
            style: {
              'background-color': '#3b82f6', // blue-500
              'width': '34px',
              'height': '34px',
              'border-width': '2px',
              'border-color': '#1d4ed8'
            }
          },
          {
            selector: 'node[type="COMPANY"]',
            style: {
              'background-color': '#10b981', // emerald-500
              'width': '28px',
              'height': '28px',
              'border-width': '1.5px',
              'border-color': '#047857'
            }
          },
          {
            selector: 'node[type="PARTY"]',
            style: {
              'background-color': '#f97316', // orange-500
              'shape': 'rectangle',
              'width': '20px',
              'height': '20px'
            }
          },
          {
            selector: 'node[type="STATE"]',
            style: {
              'background-color': '#8b5cf6', // violet-500
              'width': '20px',
              'height': '20px'
            }
          },
          {
            selector: 'node[type="BILL"]',
            style: {
              'background-color': '#ec4899', // pink-500
              'shape': 'hexagon',
              'width': '22px',
              'height': '22px'
            }
          },
          {
            selector: 'edge',
            style: {
              'width': 1.5,
              'line-color': '#3f3f46',
              'target-arrow-color': '#3f3f46',
              'target-arrow-shape': 'triangle',
              'curve-style': 'bezier',
              'font-size': '8px',
              'color': '#a1a1aa'
            }
          },
          {
            selector: 'edge[label="USA_EMPRESA"]',
            style: {
              'line-color': '#10b981',
              'width': 'mapData(amount, 0, 50000, 1.5, 6)',
              'opacity': 0.85
            }
          },
          {
            selector: 'edge[label="USA_FORNECEDOR_EM_COMUM"]',
            style: {
              'line-color': '#f59e0b',
              'line-style': 'dashed',
              'width': 'mapData(weight, 0, 10, 1.5, 6)',
              'opacity': 0.85
            }
          },
          {
            selector: 'edge[label="MESMO_GRUPO_ECONOMICO"]',
            style: {
              'line-color': '#ec4899',
              'line-style': 'dotted',
              'width': 3,
              'opacity': 0.85
            }
          },
          {
            selector: 'edge[label="AUTHORED"]',
            style: {
              'line-color': '#ec4899'
            }
          },
          // Selected/Highlighted styles
          {
            selector: 'node:selected',
            style: {
              'border-width': '4px',
              'border-color': '#f59e0b', // amber-500
              'background-color': '#f59e0b'
            }
          }
        ],
        layout: {
          name: 'concentric',
          concentric: (node: any) => {
            const type = node.data('type')
            if (type === 'POLITICIAN') return 100
            if (type === 'PARTY' || type === 'STATE') return 50
            return 10 // COMPANY, BILL etc
          },
          levelWidth: () => 10,
          padding: 50,
          minNodeSpacing: 60,
          animate: true,
          animationDuration: 500
        }
      })

      // Click node handler
      cy.on('tap', 'node', (evt) => {
        const node = evt.target
        setActiveNode({
          id: node.id(),
          label: node.data('label'),
          type: node.data('type'),
          party: node.data('party'),
          state: node.data('state'),
          cnpj: node.data('cnpj'),
          ementa: node.data('ementa'),
          amount: node.data('amount')
        })
      })

      // Reset selection when tapping background
      cy.on('tap', (evt) => {
        if (evt.target === cy) {
          setActiveNode(null)
        }
      })

      cyRef.current = cy
    })

    return () => {
      if (cyRef.current) {
        cyRef.current.destroy()
        cyRef.current = null
      }
    }
  }, [graphData])

  const formatBRL = (value: number) => {
    return new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(value)
  }

  const handleSelectPolitician = (id: number) => {
    setSelectedPolId(id)
    setSearchQuery('')
  }

  const handleReset = () => {
    setSelectedPolId(null)
    setActiveNode(null)
  }

  return (
    <div className="space-y-6 pb-12">
      {/* Intro and Search */}
      <section className="flex flex-col md:flex-row gap-4 items-start md:items-end justify-between">
        <div className="space-y-1">
          <h1 className="text-3xl font-extrabold text-zinc-100">Rede de Relacionamentos</h1>
          <p className="text-zinc-400 text-sm">Visualização de grafos de conexões entre parlamentares, fornecedores, partidos e proposições de lei.</p>
        </div>

        {/* Filter / Search input */}
        <div className="flex gap-2 w-full md:w-auto relative">
          <div className="relative w-full md:w-64">
            <input
              type="text"
              placeholder="Pesquisar parlamentar..."
              value={searchQuery}
              onChange={e => setSearchQuery(e.target.value)}
              className="w-full px-3 py-2 pl-9 bg-zinc-900 border border-zinc-800 rounded-lg text-sm text-zinc-200 outline-none focus:border-zinc-700"
            />
            <Search className="absolute left-3 top-2.5 text-zinc-500" size={16} />
            {searchQuery.length > 1 && searchResults && (
              <div className="absolute left-0 right-0 mt-1 bg-zinc-900 border border-zinc-800 rounded-lg shadow-xl z-20 max-h-48 overflow-y-auto">
                {searchResults.map((p: any) => (
                  <button
                    key={p.id}
                    onClick={() => handleSelectPolitician(p.id)}
                    className="w-full text-left p-2.5 hover:bg-zinc-800 border-b border-zinc-800/50 flex justify-between items-center text-xs"
                  >
                    <div>
                      <span className="font-semibold text-zinc-200">{p.title}</span>
                      <span className="block text-xxs text-zinc-500">{p.subtitle}</span>
                    </div>
                  </button>
                ))}
              </div>
            )}
          </div>
          {selectedPolId !== null && (
            <button
              onClick={handleReset}
              className="px-3 py-2 bg-zinc-850 hover:bg-zinc-800 border border-zinc-800 text-zinc-300 text-xs font-semibold rounded-lg flex items-center gap-1.5"
            >
              <RotateCcw size={14} /> Mostrar Tudo
            </button>
          )}
        </div>
      </section>

      {/* Main Sandbox Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Left Side: Legend & Selection Details */}
        <div className="space-y-4">
          {/* Legend Card */}
          <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-4 space-y-3">
            <h3 className="text-xs font-semibold text-zinc-500 uppercase tracking-wider">Legenda do Grafo</h3>
            <div className="grid grid-cols-2 gap-2 text-xs text-zinc-300">
              <div className="flex items-center gap-2">
                <span className="w-3.5 h-3.5 bg-blue-500 rounded-full" />
                <span>Parlamentar</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-3.5 h-3.5 bg-emerald-500 rounded-full" />
                <span>Fornecedor</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-4 h-1 border-b-2 border-dashed border-amber-500" />
                <span>Usa Fornecedor em Comum</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-4 h-1 border-b-2 border-dotted border-pink-500" />
                <span>Mesmo Grupo Econômico</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-3.5 h-3.5 bg-orange-500 rounded" />
                <span>Partido</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-3.5 h-3.5 bg-violet-500 rounded-full" />
                <span>Estado</span>
              </div>
              <div className="flex items-center gap-2 col-span-2">
                <span className="w-3.5 h-3.5 bg-pink-500 rounded" style={{ clipPath: 'polygon(50% 0%, 100% 38%, 82% 100%, 18% 100%, 0% 38%)' }} />
                <span>Proposição de Lei</span>
              </div>
            </div>
          </div>

          {/* Details Card */}
          <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-4 min-h-[160px] flex flex-col justify-between">
            {activeNode ? (
              <div className="space-y-3">
                <span className={`inline-flex px-2 py-0.5 text-xxs font-bold uppercase rounded border ${
                  activeNode.type === 'POLITICIAN' ? 'bg-blue-500/10 text-blue-400 border-blue-500/20' :
                  activeNode.type === 'COMPANY' ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20' :
                  'bg-zinc-800 text-zinc-400 border-zinc-700'
                }`}>
                  {activeNode.type}
                </span>
                
                <h4 className="font-extrabold text-base text-zinc-200 leading-snug">{activeNode.label}</h4>

                {activeNode.type === 'POLITICIAN' && (
                  <div className="text-xs text-zinc-400 space-y-1.5 pt-2 border-t border-zinc-800/50">
                    <p className="flex justify-between">
                      <span className="text-zinc-500">Partido:</span>
                      <span className="font-semibold text-zinc-300">{activeNode.party || '-'}</span>
                    </p>
                    <p className="flex justify-between">
                      <span className="text-zinc-500">Estado:</span>
                      <span className="font-semibold text-zinc-300">{activeNode.state || '-'}</span>
                    </p>
                  </div>
                )}

                {activeNode.type === 'COMPANY' && (
                  <div className="text-xs text-zinc-400 space-y-1.5 pt-2 border-t border-zinc-800/50">
                    <p className="flex justify-between">
                      <span className="text-zinc-500">CNPJ:</span>
                      <span className="font-mono text-zinc-300">{activeNode.cnpj || '-'}</span>
                    </p>
                  </div>
                )}

                {activeNode.type === 'BILL' && (
                  <div className="text-xs text-zinc-400 space-y-1.5 pt-2 border-t border-zinc-800/50">
                    <p className="text-zinc-500">Ementa:</p>
                    <p className="text-zinc-300 italic text-[11px] leading-relaxed line-clamp-4">{activeNode.ementa || '-'}</p>
                  </div>
                )}

                {activeNode.type === 'POLITICIAN' && (
                  <div className="pt-3">
                    {/* Extract ID if format is politician-ID */}
                    {activeNode.id.includes('politician-') ? (
                      <a
                        href={`/politicians/${activeNode.id.replace('politician-', '')}`}
                        className="w-full text-center py-1.5 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-lg block transition"
                      >
                        Ver Perfil Completo
                      </a>
                    ) : (
                      // Handle direct ID if number
                      !isNaN(Number(activeNode.id)) && (
                        <a
                          href={`/politicians/${activeNode.id}`}
                          className="w-full text-center py-1.5 bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold rounded-lg block transition"
                        >
                          Ver Perfil Completo
                        </a>
                      )
                    )}
                  </div>
                )}
              </div>
            ) : (
              <div className="text-center py-8 text-zinc-600 my-auto">
                <GitFork className="mx-auto text-zinc-800 mb-2" size={32} />
                <p className="text-xs">Selecione um nó do grafo para visualizar os detalhes de relacionamento.</p>
              </div>
            )}
          </div>
        </div>

        {/* Right Side: Graph Canvas */}
        <div className="lg:col-span-3 bg-zinc-900 border border-zinc-800 rounded-xl relative overflow-hidden h-[600px]">
          {loadGraph && (
            <div className="absolute inset-0 bg-zinc-950/40 backdrop-blur-sm flex items-center justify-center z-10 text-zinc-400">
              Desenhando grafo de conexões...
            </div>
          )}
          {/* Cytoscape target div */}
          <div ref={containerRef} className="w-full h-full" />

          {/* Canvas Floating Controls */}
          <div className="absolute bottom-4 right-4 flex gap-1.5 z-10 bg-zinc-950/80 border border-zinc-850 p-1.5 rounded-lg shadow-lg">
            <button
              onClick={() => cyRef.current?.zoom(cyRef.current.zoom() * 1.2)}
              className="p-2 bg-zinc-900 hover:bg-zinc-800 rounded text-zinc-300"
              title="Aumentar Zoom"
            >
              <ZoomIn size={14} />
            </button>
            <button
              onClick={() => cyRef.current?.zoom(cyRef.current.zoom() * 0.8)}
              className="p-2 bg-zinc-900 hover:bg-zinc-800 rounded text-zinc-300"
              title="Diminuir Zoom"
            >
              <ZoomOut size={14} />
            </button>
            <button
              onClick={() => cyRef.current?.fit()}
              className="p-2 bg-zinc-900 hover:bg-zinc-800 rounded text-zinc-300"
              title="Enquadrar Grafo"
            >
              <RotateCcw size={14} />
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
