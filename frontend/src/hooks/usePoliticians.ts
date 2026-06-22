import { useQuery } from '@tanstack/react-query'
import api from '../lib/api'

type Filters = {
  q?: string
  partido?: string
  estado?: string
  orderBy?: string
}

export function usePoliticians(page = 1, size = 20, filters: Filters = {}) {
  const { q, partido, estado, orderBy } = filters
  const queryKey = ['politicians', page, size, q ?? null, partido ?? null, estado ?? null, orderBy ?? null]
  
  return useQuery({
    queryKey,
    queryFn: async () => {
      const params: Record<string, any> = { page, size }
      if (q) params.nome = q
      if (partido) params.partido = partido
      if (estado) params.estado = estado
      if (orderBy) params.order_by = orderBy
      const query = new URLSearchParams(params).toString()
      const res = await api.get(`/politicians?${query}`)
      return res.data
    },
    placeholderData: (previousData) => previousData,
  })
}
