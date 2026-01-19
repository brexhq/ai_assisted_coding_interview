package graphql

import (
	"brex/interview/internal/service"
)

// This file will be regenerated automatically when running `go generate ./...`
// It is not intended to be edited manually.

type Resolver struct {
	messageService *service.MessageService
}

func NewResolver(messageService *service.MessageService) *Resolver {
	return &Resolver{
		messageService: messageService,
	}
}
