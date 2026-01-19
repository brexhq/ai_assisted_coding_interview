# Resumo do Projeto - Brex AI Assisted Interview Playground

## Visão Geral

Este é um playground de entrevista técnica da Brex, um sistema simples de mensagens que serve como ponto de partida para coding interviews. O projeto é um monorepo contendo frontend e múltiplas opções de backend (Kotlin, Python e Go).

### Objetivo
Demonstrar uma aplicação full-stack simples com:
- Sistema de mensagens básico (CRUD)
- APIs REST e GraphQL
- Interface web moderna
- Múltiplas implementações de backend para comparação

---

## 🎨 Frontend (Next.js + T3 Stack)

### Tecnologias
- **Next.js 15** com App Router
- **React 19** com TypeScript
- **Apollo Client** para GraphQL
- **Tailwind CSS** para estilização
- **GraphQL Code Generator** para type-safety

### Funcionalidades

#### 1. Dashboard de Mensagens (`HelloWorldDashboard`)
- **Visualização de mensagens**: Lista as 10 mensagens mais recentes
- **Criação de mensagens**: Botão para criar nova mensagem "Hello World"
- **Feedback visual**: Mensagens de sucesso/erro após operações
- **Loading states**: Indicadores de carregamento durante requisições
- **Auto-refresh**: Atualiza a lista após criar nova mensagem

#### 2. Integração GraphQL
- **Query**: `GET_LATEST_MESSAGES` - Busca mensagens mais recentes
- **Mutation**: `CREATE_MESSAGE` - Cria nova mensagem
- **Type-safe**: Tipos TypeScript gerados automaticamente do schema GraphQL

### Entry Points

#### Ponto de Entrada Principal
- **Arquivo**: `src/app/page.tsx`
- **Rota**: `/` (raiz)
- **Componente**: Renderiza `HelloWorldDashboard`

#### Estrutura de Arquivos
```
frontend/
├── src/
│   ├── app/
│   │   ├── page.tsx              # Página principal (entry point)
│   │   ├── layout.tsx            # Layout base da aplicação
│   │   └── providers.tsx         # Providers (Apollo Client)
│   ├── components/
│   │   └── HelloWorldDashboard.tsx  # Componente principal
│   ├── graphql/
│   │   └── queries.ts            # Queries e Mutations GraphQL
│   ├── lib/
│   │   └── apollo-client.ts     # Configuração do Apollo Client
│   └── generated/
│       └── graphql.ts            # Tipos TypeScript gerados
```

### Como Rodar o Frontend

#### 1. Instalar Dependências
```bash
cd frontend
npm install
```

#### 2. Configurar Variáveis de Ambiente
O frontend se conecta ao backend em `http://localhost:8080` por padrão.

#### 3. Gerar Tipos GraphQL (Opcional, mas recomendado)
**Importante**: O backend deve estar rodando antes de executar este comando.
```bash
npm run codegen
```
Este comando:
- Conecta ao backend GraphQL
- Baixa o schema
- Gera tipos TypeScript em `src/generated/graphql.ts`

#### 4. Iniciar Servidor de Desenvolvimento
```bash
npm run dev
```

#### 5. Acessar a Aplicação
- **URL**: `http://localhost:3000`
- O frontend automaticamente se conecta ao backend em `http://localhost:8080`

### Scripts Disponíveis
- `npm run dev` - Inicia servidor de desenvolvimento (porta 3000)
- `npm run build` - Build para produção
- `npm run start` - Inicia servidor de produção
- `npm run codegen` - Gera tipos TypeScript do GraphQL schema
- `npm run lint` - Executa linter
- `npm run typecheck` - Verifica tipos TypeScript

---

## ⚙️ Backend Go

### Tecnologias
- **Gorilla Mux** - HTTP router e URL matcher
- **GORM** - ORM para operações de banco de dados
- **gqlgen** - Gerador de código GraphQL
- **SQLite** - Banco de dados (arquivo `dummy.db`)

### Arquitetura

O backend segue uma arquitetura em camadas (Clean Architecture):

```
backend-go/
├── cmd/api/main.go              # Entry point da aplicação
├── internal/
│   ├── config/                  # Constantes de configuração
│   ├── database/                # Inicialização e seed do banco
│   ├── model/                   # Modelos de domínio (Message)
│   ├── dto/                     # Data Transfer Objects
│   ├── repository/              # Camada de acesso a dados
│   ├── service/                 # Lógica de negócio
│   ├── rest/                    # Handlers REST API
│   ├── graphql/                 # Schema e resolvers GraphQL
│   └── middleware/              # Middlewares (CORS)
```

### Funcionalidades

#### 1. REST API

##### Endpoints Disponíveis

**GET `/api/messages/latest`**
- **Descrição**: Retorna as mensagens mais recentes
- **Query Parameters**:
  - `limit` (opcional): Número de mensagens a retornar (padrão: 10)
- **Resposta**: Array de mensagens em JSON
- **Exemplo**:
  ```bash
  curl http://localhost:8080/api/messages/latest?limit=5
  ```

**POST `/api/messages`**
- **Descrição**: Cria uma nova mensagem "Hello World"
- **Body**: Nenhum (cria mensagem padrão)
- **Resposta**: Mensagem criada em JSON
- **Exemplo**:
  ```bash
  curl -X POST http://localhost:8080/api/messages
  ```

#### 2. GraphQL API

##### Endpoint
- **URL**: `POST http://localhost:8080/graphql`
- **Content-Type**: `application/json`

##### Queries Disponíveis

**`latestMessages`**
```graphql
query {
  latestMessages(limit: 10) {
    id
    content
    createdAt
  }
}
```

##### Mutations Disponíveis

**`createMessage`**
```graphql
mutation {
  createMessage {
    id
    content
    createdAt
  }
}
```

#### 3. Middleware CORS

- **Localização**: `internal/middleware/cors.go`
- **Funcionalidade**: Middleware customizado para habilitar CORS
- **Configuração**:
  - Permite origem: `http://localhost:3000`
  - Suporta credenciais
  - Métodos permitidos: GET, POST, PUT, DELETE, OPTIONS
  - Headers permitidos: Todos (`*`)
  - Trata requisições preflight (OPTIONS)

#### 4. Banco de Dados

- **Tipo**: SQLite
- **Arquivo**: `dummy.db` (criado automaticamente na raiz do projeto)
- **Migração**: Automática na inicialização
- **Seed**: Cria uma mensagem inicial "Hello World" automaticamente

### Entry Points

#### Ponto de Entrada Principal
- **Arquivo**: `cmd/api/main.go`
- **Função**: `main()`

#### Fluxo de Inicialização

1. **Inicialização do Banco de Dados**
   ```go
   db, err := database.Initialize()
   ```
   - Conecta ao SQLite
   - Executa migrations automáticas
   - Cria tabela `messages` se não existir

2. **Seed do Banco**
   ```go
   database.Seed(db)
   ```
   - Cria mensagem inicial "Hello World" se o banco estiver vazio

3. **Inicialização de Serviços**
   ```go
   messageService := service.NewMessageService(db)
   ```

4. **Configuração do Router Gorilla Mux**
   - CORS middleware aplicado (permite `http://localhost:3000`)
   - Rotas REST registradas com subrouters
   - Handler GraphQL registrado
   - Servidor HTTP padrão do Go (`http.ListenAndServe`)

5. **Inicialização do Servidor**
   - Porta padrão: `8080`
   - Porta customizável via variável de ambiente `PORT`

### Como Rodar o Backend Go

#### Pré-requisitos
- Go 1.21 ou superior
- Proxy do Go configurado (se necessário, use `GOPROXY=https://go-proxy-public.golang.org,direct`)

#### 1. Instalar Dependências
```bash
cd backend-go
go mod download
```

#### 2. Gerar Código GraphQL (Primeira vez ou após mudanças no schema)
```bash
GOPROXY=https://go-proxy-public.golang.org,direct go run github.com/99designs/gqlgen@v0.17.86 generate
```

#### 3. Executar a Aplicação

**Opção 1: Executar diretamente**
```bash
GOPROXY=https://go-proxy-public.golang.org,direct go run cmd/api/main.go
```

**Opção 2: Build e executar**
```bash
GOPROXY=https://go-proxy-public.golang.org,direct go build -o bin/api cmd/api/main.go
./bin/api
```

**Opção 3: Com porta customizada**
```bash
PORT=3001 GOPROXY=https://go-proxy-public.golang.org,direct go run cmd/api/main.go
```

#### 4. Verificar se está rodando
- **REST API**: `http://localhost:8080/api/messages/latest`
- **GraphQL**: `http://localhost:8080/graphql` (POST requests)

### Variáveis de Ambiente

- `PORT`: Porta do servidor (padrão: `8080`)

### Estrutura de Dados

#### Modelo Message
```go
type Message struct {
    ID        uuid.UUID  // UUID único
    Content   string     // Conteúdo da mensagem (padrão: "Hello World")
    CreatedAt time.Time  // Timestamp de criação
}
```

#### DTO MessageDTO
```go
type MessageDTO struct {
    ID        string  // UUID como string
    Content   string  // Conteúdo
    CreatedAt string  // ISO 8601 format
}
```

---

## 🔄 Como Rodar Frontend + Backend Go Juntos

### Passo a Passo Completo

#### 1. Terminal 1 - Backend
```bash
cd backend-go
GOPROXY=https://go-proxy-public.golang.org,direct go run cmd/api/main.go
```
**Aguardar**: Ver mensagem "Server starting on port 8080"

#### 2. Terminal 2 - Frontend
```bash
cd frontend
npm install  # Se ainda não instalou
npm run codegen  # Gerar tipos GraphQL (backend deve estar rodando)
npm run dev
```

#### 3. Acessar
- **Frontend**: `http://localhost:3000`
- **Backend REST**: `http://localhost:8080/api/messages/latest`
- **Backend GraphQL**: `http://localhost:8080/graphql`

### Verificação Rápida

#### Testar Backend REST
```bash
curl http://localhost:8080/api/messages/latest
```

#### Testar Backend GraphQL
```bash
curl -X POST http://localhost:8080/graphql \
  -H "Content-Type: application/json" \
  -d '{"query":"{ latestMessages(limit: 5) { id content createdAt } }"}'
```

#### Testar Frontend
1. Abrir `http://localhost:3000`
2. Clicar em "Create Hello World Message"
3. Verificar se a mensagem aparece na lista

---

## 📊 Fluxo de Dados Completo

### Criar Mensagem (Frontend → Backend)

1. **Usuário clica** no botão "Create Hello World Message"
2. **Frontend** executa mutation GraphQL `CREATE_MESSAGE`
3. **Apollo Client** envia request para `http://localhost:8080/graphql`
4. **Backend GraphQL Handler** recebe a mutation
5. **Resolver** `CreateMessage` chama `messageService.CreateMessage()`
6. **Service** cria nova mensagem via `repository.Create()`
7. **Repository** salva no banco SQLite via GORM
8. **Resposta** retorna ao frontend com a mensagem criada
9. **Frontend** atualiza a lista automaticamente via `refetchMessages()`

### Listar Mensagens (Frontend → Backend)

1. **Frontend** carrega e executa query `GET_LATEST_MESSAGES`
2. **Apollo Client** envia request para `http://localhost:8080/graphql`
3. **Backend GraphQL Handler** recebe a query
4. **Resolver** `LatestMessages` chama `messageService.GetLatestMessages(limit)`
5. **Service** busca mensagens via `repository.FindLatestMessages()`
6. **Repository** consulta SQLite ordenando por `created_at DESC`
7. **Resposta** retorna array de mensagens ao frontend
8. **Frontend** renderiza a lista na interface

---

## 🧪 Testes

### Backend Go
```bash
cd backend-go
GOPROXY=https://go-proxy-public.golang.org,direct go test ./...
```

### Frontend
```bash
cd frontend
npm run typecheck  # Verificar tipos
npm run lint      # Verificar código
```

---

## 🔧 Troubleshooting

### Backend não inicia
- Verificar se a porta 8080 está livre
- Verificar se o proxy do Go está configurado corretamente
- Verificar se todas as dependências foram baixadas (`go mod download`)

### Frontend não conecta ao backend
- Verificar se o backend está rodando na porta 8080
- Verificar CORS no backend (deve permitir `http://localhost:3000`)
- Verificar console do navegador para erros

### GraphQL Codegen falha
- Backend deve estar rodando antes de executar `npm run codegen`
- Verificar se o endpoint GraphQL está acessível

---

## 📝 Notas Importantes

1. **Banco de Dados**: O SQLite cria o arquivo `dummy.db` automaticamente na primeira execução
2. **Seed Automático**: Uma mensagem inicial é criada automaticamente se o banco estiver vazio
3. **CORS**: Middleware customizado configurado para permitir apenas `http://localhost:3000`
4. **Framework HTTP**: Usa Gorilla Mux como router HTTP (não Gin)
5. **Portas**: Backend usa 8080, Frontend usa 3000
6. **GraphQL**: O código GraphQL é gerado automaticamente pelo gqlgen - não editar arquivos `generated.go` manualmente
