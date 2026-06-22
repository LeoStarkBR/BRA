import axios from 'axios'

// Use environment variable in frontend; prefer NEXT_PUBLIC_API_BASE, otherwise use relative /api (proxied)
const baseURL = (typeof process !== 'undefined' && process.env.NEXT_PUBLIC_API_BASE) ? process.env.NEXT_PUBLIC_API_BASE : '/api'

const api = axios.create({ baseURL, timeout: 10000 })

api.interceptors.response.use(
  res => res,
  err => {
    return Promise.reject(err)
  }
)

export default api
