Frontend scaffold for Política Transparente Brasil

Start (development):
1. cd frontend
2. npm install (or pnpm/install your package manager)
3. NEXT_PUBLIC_API_BASE=http://localhost:8000/api/v1 npm run dev

By default the frontend will proxy /api to the backend when NEXT_PUBLIC_API_BASE is not set (useful for local development with next dev).

Production (build + serve behind nginx):
1. Build container: docker build -t ptb-frontend -f Dockerfile .
2. Run Next.js app container (example): docker run -d --name frontend ptb-frontend
3. Run your FastAPI backend (name it 'backend' on same network) and run an nginx reverse proxy using docker image that mounts docker/nginx/nginx.conf.

Example nginx config is provided at docker/nginx/nginx.conf and proxies /api to the backend and / to the frontend. Alternatively run a single nginx container as reverse proxy.

Notes:
- For production with SSR App Router, next start (Node) is required. The provided Dockerfile builds and runs next start.
- You can also configure a process manager (pm2) or create a dedicated container orchestration.
