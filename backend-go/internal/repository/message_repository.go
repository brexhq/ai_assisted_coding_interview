package repository

import (
	"brex/interview/internal/model"

	"gorm.io/gorm"
)

type MessageRepository struct {
	db *gorm.DB
}

func NewMessageRepository(db *gorm.DB) *MessageRepository {
	return &MessageRepository{db: db}
}

func (r *MessageRepository) FindLatestMessages(limit int) ([]*model.Message, error) {
	var messages []*model.Message
	if err := r.db.Preload("Author").Order("created_at DESC").Limit(limit).Find(&messages).Error; err != nil {
		return nil, err
	}
	return messages, nil
}

func (r *MessageRepository) Create(message *model.Message) error {
	return r.db.Create(message).Error
}

func (r *MessageRepository) FindByID(id string) (*model.Message, error) {
	var message model.Message
	if err := r.db.Preload("Author").Where("id = ?", id).First(&message).Error; err != nil {
		return nil, err
	}
	return &message, nil
}

func (r *MessageRepository) Delete(id string) error {
	return r.db.Where("id = ?", id).Delete(&model.Message{}).Error
}

func (r *MessageRepository) FindAll(authorName string) ([]*model.Message, error) {
	var messages []*model.Message
	query := r.db.Preload("Author").Order("created_at DESC")
	if authorName != "" {
		query = query.Joins("JOIN authors ON authors.id = messages.author_id").Where("authors.name = ?", authorName)
	}
	if err := query.Find(&messages).Error; err != nil {
		return nil, err
	}
	return messages, nil
}
