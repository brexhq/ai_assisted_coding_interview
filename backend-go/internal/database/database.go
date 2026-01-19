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

	// Auto migrate - Author must be created before Message due to foreign key
	if err := db.AutoMigrate(&model.Author{}, &model.Message{}); err != nil {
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

	// Create initial author
	author := model.Author{
		Name: "Anonymous",
	}
	if err := db.Create(&author).Error; err != nil {
		return err
	}

	// Create initial message with author
	message := model.Message{
		Content: "Hello World",
		Authors: []*model.Author{&author},
	}
	if err := db.Create(&message).Error; err != nil {
		return err
	}

	return nil
}
