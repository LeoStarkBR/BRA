/** @type {import('next').NextConfig} */
const API_BASE = process.env.NEXT_PUBLIC_API_BASE || 'http://localhost:8000/api/v1'

const nextConfig = {
  reactStrictMode: true,
  async rewrites() {
    // Proxy /api/* to backend during development and when running behind nginx, keep paths aligned
    return [
      {
        source: '/api/:path*',
        destination: process.env.NEXT_PUBLIC_API_BASE ? `${process.env.NEXT_PUBLIC_API_BASE}/:path*` : 'http://localhost:8000/api/v1/:path*'
      }
    ]
  }
}
module.exports = nextConfig
