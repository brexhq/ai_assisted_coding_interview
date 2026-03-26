# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Monorepo with a Next.js frontend and a Python/FastAPI backend. All components communicate via a shared GraphQL API serving a simple message system.

## Common Commands

### Frontend (from `frontend/`)
```bash
npm install              # install dependencies
npm run dev              # start dev server (port 3000, uses Turbopack)
npm run build            # production build
npm run check            # lint + typecheck combined
npm run lint             # ESLint check
npm run lint:fix         # ESLint autofix
npm run format:check     # Prettier check
npm run format:write     # Prettier autofix
npm run typecheck        # TypeScript type checking
npm run codegen          # generate GraphQL types (backend must be running)
```

### Python Backend (from `backend-python/`)
```bash
poetry install                                           # install dependencies
poetry run uvicorn src.app.main:app --reload --port 8080  # run (port 8080)
poetry run pytest                                         # run all tests
poetry run pytest tests/test_foo.py::test_bar             # run a single test
poetry run black .                                        # format
poetry run isort .                                        # sort imports
poetry run mypy .                                         # type check
```

## Architecture

```
Frontend (Next.js, port 3000)
    │ GraphQL (Apollo Client)
    ▼
Backend (FastAPI, port 8080)
    │
    ▼
Database (SQLite — dummy.db, reset on every server start)
```

**GraphQL schema**:
- Query: `latestMessages(limit: Int): [Message]`
- Mutation: `createMessage: Message`
- Message type: `{ id: UUID, content: String, createdAt: DateTime }`

The backend also exposes REST endpoints under `/api/messages/`.

### Frontend
- **Next.js 15 App Router** with React 19 and TypeScript 5.8 (strict mode, `noUncheckedIndexedAccess` enabled)
- **Apollo Client** configured in `src/lib/apollo-client.ts`, wrapped via `src/app/providers.tsx`; caching is disabled (`fetchPolicy: "no-cache"`)
- **GraphQL Code Generator** outputs to `src/generated/graphql.ts` — regenerate with `npm run codegen` when schema changes (backend must be running)
- GraphQL queries/mutations defined in `src/graphql/queries.ts`
- **Tailwind CSS v4** via PostCSS
- **Path alias**: `~/*` maps to `src/*`
- **Env validation**: Zod schemas in `src/env.js` using `@t3-oss/env-nextjs`

### Python Backend
- **FastAPI 0.110** with Strawberry GraphQL 0.278
- SQLAlchemy 2.0 ORM with Pydantic 2.6 schemas
- Database recreated and seeded on every startup via `database/seed.py` — no persistence between restarts
- GraphQL playground at `http://localhost:8080/graphql`

## Code Style

### Frontend
- Use `type` imports (`import { type Foo }`) — enforced by ESLint `consistent-type-imports` rule
- Prettier with `prettier-plugin-tailwindcss` for class sorting
- Prefix unused function args with `_`

### Python Backend
- Black formatter (line length 100)
- isort with Black-compatible profile (line length 100)
