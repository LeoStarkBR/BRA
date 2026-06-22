Project structure (frontend/src)

- app/             Next.js App Router pages and layouts
- components/      UI components (ui/), domain components (politicians/)
- hooks/           React hooks and React Query hooks
- lib/             API clients and utilities
- providers/       React Query, Theme providers
- store/           Zustand stores
- styles/          Tailwind globals and styles

Conventions:
- Use Server Components for data-heavy pages; client components for interactivity
- Keep components small and reusable
- Use types in src/types for shared interfaces
