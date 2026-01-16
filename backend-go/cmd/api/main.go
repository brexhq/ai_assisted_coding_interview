package main

import (
	"log"
	"net/http"
	"os"

	"brex/interview/internal/database"
	"brex/interview/internal/graphql"
	"brex/interview/internal/middleware"
	"brex/interview/internal/rest"
	"brex/interview/internal/service"

	"github.com/gorilla/mux"
)

func main() {
	// Initialize database
	db, err := database.Initialize()
	if err != nil {
		log.Fatalf("Failed to initialize database: %v", err)
	}

	// Seed database
	if err := database.Seed(db); err != nil {
		log.Fatalf("Failed to seed database: %v", err)
	}

	// Initialize services
	messageService := service.NewMessageService(db)

	// Setup Gorilla Mux router
	r := mux.NewRouter()

	// Apply CORS middleware
	r.Use(middleware.CORS)

	// Setup REST routes
	rest.SetupRoutes(r, messageService)

	// Setup GraphQL
	graphqlHandler := graphql.NewHandler(messageService)
	r.Handle("/graphql", graphqlHandler).Methods("POST", "OPTIONS")

	// Get port from environment or use default
	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}

	log.Printf("Server starting on port %s", port)
	if err := http.ListenAndServe(":"+port, r); err != nil {
		log.Fatalf("Failed to start server: %v", err)
	}
}
