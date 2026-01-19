package database

import (
	"brex/interview/internal/config"
	"brex/interview/internal/model"

	"gorm.io/driver/sqlite"
	"gorm.io/gorm"
)

func Initialize() (*gorm.DB, error) {
	db, err := gorm.Open(sqlite.Open(config.DatabasePath), &gorm.Config{})
	if err != nil {
		return nil, err
	}

	// Auto migrate
	if err := db.AutoMigrate(&model.Message{}); err != nil {
		return nil, err
	}

	return db, nil
}

func Seed(db *gorm.DB) error {
	// Check if messages already exist
	var count int64
	db.Model(&model.Message{}).Count(&count)
	if count > 0 {
		return nil // Already seeded
	}

	// Create initial message
	message := model.Message{
		Content: "Hello World",
	}
	if err := db.Create(&message).Error; err != nil {
		return err
	}

	return nil
}
