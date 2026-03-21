# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Monorepo with a Next.js frontend and two interchangeable backend implementations (Kotlin/Spring Boot and Python/FastAPI). All components communicate via a shared GraphQL API serving a simple message system. Only one backend runs at a time on port 8080.

## Common Commands

### Frontend (from `frontend/`)
```bash
npm install              # install dependencies
npm run dev              # start dev server (port 3000)
npm run build            # production build
npm run lint             # ESLint check
npm run lint:fix         # ESLint autofix
npm run format:check     # Prettier check
npm run format:write     # Prettier autofix
npm run typecheck        # TypeScript type checking
npm run codegen          # generate GraphQL types (backend must be running)
```

### Kotlin Backend (from `backend-kotlin/`)
```bash
./gradlew build                   # build
./gradlew bootRun --console=plain # run (port 8080)
./gradlew test                    # run tests
./gradlew ktlintCheck             # lint check
./gradlew ktlintFormat            # lint autofix
```

### Python Backend (from `backend-python/`)
```bash
poetry install                                          # install dependencies
poetry run uvicorn src.app.main:app --reload --port 8080 # run (port 8080)
poetry run pytest                                        # run tests
poetry run black .                                       # format
poetry run isort .                                       # sort imports
poetry run mypy .                                        # type check
```

## Architecture

```
Frontend (Next.js, port 3000)
    │ GraphQL (Apollo Client)
    ▼
Backend (port 8080) ── either Kotlin or Python
    │
    ▼
Database (H2 in-memory for Kotlin, SQLite for Python)
```

**GraphQL schema** (identical on both backends):
- Query: `latestMessages(limit: Int): [Message]`
- Mutation: `createMessage: Message`
- Message type: `{ id: UUID, content: String, createdAt: DateTime }`

Both backends also expose REST endpoints under `/api/messages/`.

### Frontend
- **Next.js 15 App Router** with React 19 and TypeScript 5.8 (strict mode)
- **Apollo Client** configured in `src/lib/apollo-client.ts`, wrapped via `src/app/providers.tsx`
- **GraphQL Code Generator** outputs to `src/generated/graphql.ts` — regenerate with `npm run codegen` when schema changes (backend must be running)
- **Tailwind CSS v4** via PostCSS
- **Path alias**: `~/*` maps to `src/*`
- **Env validation**: Zod schemas in `src/env.js` using `@t3-oss/env-nextjs`

### Kotlin Backend
- **Spring Boot 3.4** with Kotlin 1.9, Java 17
- Layered: Controller → Service → Repository → Model
- Separate GraphQL (`graphql/`) and REST (`rest/`) controllers
- DTO pattern with converters in `converter/ModelConverters.kt`
- Schema defined in `src/main/resources/graphql/schema.graphqls`
- H2 database auto-initialized via `schema/01-messages.sql` + `data.sql`
- GraphiQL at `http://localhost:8080/graphiql`

### Python Backend
- **FastAPI 0.110** with Strawberry GraphQL 0.278
- SQLAlchemy 2.0 ORM with Pydantic 2.6 schemas
- Database seeded on startup via `database/seed.py`
- GraphQL playground at `http://localhost:8080/graphql`
