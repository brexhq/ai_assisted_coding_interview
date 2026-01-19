package main

import (
	"fmt"
	"log"

	"brex/interview/internal/config"
	"brex/interview/internal/database"
	"brex/interview/internal/model"
)

func main() {
	// Initialize database
	db, err := database.Initialize()
	if err != nil {
		log.Fatalf("Failed to initialize database: %v", err)
	}

	// Query all messages
	var messages []model.Message
	if err := db.Order("created_at DESC").Find(&messages).Error; err != nil {
		log.Fatalf("Failed to query messages: %v", err)
	}

	// Print results
	fmt.Printf("\n=== Mensagens no banco de dados (%s) ===\n\n", config.DatabasePath)
	if len(messages) == 0 {
		fmt.Println("Nenhuma mensagem encontrada.")
	} else {
		for i, msg := range messages {
			fmt.Printf("Mensagem %d:\n", i+1)
			fmt.Printf("  ID:        %s\n", msg.ID)
			fmt.Printf("  Content:   %s\n", msg.Content)
			fmt.Printf("  CreatedAt: %s\n", msg.CreatedAt.Format("2006-01-02 15:04:05"))
			fmt.Println()
		}
	}
	fmt.Printf("Total: %d mensagem(ns)\n\n", len(messages))
}
