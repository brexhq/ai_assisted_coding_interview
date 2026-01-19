# Brex Interview Playground Backend (Go)

This is a Go backend implementation for the Brex interview playground, providing REST and GraphQL APIs for simple message operations.

## Features

- REST API endpoints for message operations
- GraphQL API with query and mutation support
- SQLite database with GORM ORM
- CORS support for frontend integration
- Automatic database migration and seeding

## Prerequisites

- Go 1.21 or higher
- Make (optional, for convenience commands)

## Project Structure

```
backend-go/
├── cmd/
│   └── api/
│       └── main.go          # Application entry point
├── internal/
│   ├── config/              # Configuration constants
│   ├── database/            # Database initialization and seeding
│   ├── dto/                 # Data transfer objects
│   ├── graphql/             # GraphQL schema and resolvers
│   ├── model/               # Domain models
│   ├── repository/          # Data access layer
│   ├── rest/                # REST API handlers
│   └── service/             # Business logic
├── gqlgen.yml               # GraphQL code generation config
└── go.mod                   # Go module dependencies
```

## Installation

1. **Install dependencies**:
   ```bash
   cd backend-go
   go mod download
   ```

2. **Generate GraphQL code** (if needed):
   ```bash
   go run github.com/99designs/gqlgen generate
   ```

## Running the Application

### Option 1: Using Go Run

```bash
cd backend-go
go run cmd/api/main.go
```

### Option 2: Build and Run

```bash
cd backend-go
go build -o bin/api cmd/api/main.go
./bin/api
```

### Option 3: Using Make (if Makefile is available)

```bash
make run
```

## Accessing the Application

- **REST API**: `http://localhost:8080/api/`
  - Get latest messages: `GET http://localhost:8080/api/messages/latest?limit=10`
  - Create message: `POST http://localhost:8080/api/messages`
  
- **GraphQL API**: `http://localhost:8080/graphql`
  - GraphQL Playground: `http://localhost:8080/graphql` (if enabled)

## GraphQL Examples

### Query Latest Messages

```graphql
query {
  latestMessages(limit: 10) {
    id
    content
    createdAt
  }
}
```

### Mutation Create Message

```graphql
mutation {
  createMessage {
    id
    content
    createdAt
  }
}
```

## Environment Variables

- `PORT`: Server port (default: 8080)

## Database

The application uses SQLite with the database file `dummy.db` in the project root. The database is automatically migrated and seeded on startup.

## Development

### Code Generation

To regenerate GraphQL code after schema changes:

```bash
go run github.com/99designs/gqlgen generate
```

### Testing

```bash
go test ./...
```

## Dependencies

- **Gorilla Mux**: HTTP router and URL matcher
- **GORM**: ORM for database operations
- **gqlgen**: GraphQL code generation
- **SQLite**: Database driver
