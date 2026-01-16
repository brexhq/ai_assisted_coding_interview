package graphql

import (
	"brex/interview/internal/service"
	"net/http"

	"github.com/99designs/gqlgen/graphql/handler"
	"github.com/99designs/gqlgen/graphql/playground"
)

func NewHandler(messageService *service.MessageService) http.Handler {
	resolver := NewResolver(messageService)
	executableSchema := NewExecutableSchema(Config{Resolvers: resolver})
	return handler.NewDefaultServer(executableSchema)
}

func PlaygroundHandler() http.Handler {
	return playground.Handler("GraphQL", "/graphql")
}
