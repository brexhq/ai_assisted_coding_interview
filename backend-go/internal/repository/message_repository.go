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
	if err := r.db.Order("created_at DESC").Limit(limit).Find(&messages).Error; err != nil {
		return nil, err
	}
	return messages, nil
}

func (r *MessageRepository) Create(message *model.Message) error {
	return r.db.Create(message).Error
}

func (r *MessageRepository) FindByID(id string) (*model.Message, error) {
	var message model.Message
	if err := r.db.Where("id = ?", id).First(&message).Error; err != nil {
		return nil, err
	}
	return &message, nil
}

func (r *MessageRepository) Delete(id string) error {
	return r.db.Where("id = ?", id).Delete(&model.Message{}).Error
}

func (r *MessageRepository) FindAll(author string) ([]*model.Message, error) {
	var messages []*model.Message
	query := r.db.Order("created_at DESC")
	if author != "" {
		query = query.Where("author = ?", author)
	}
	if err := query.Find(&messages).Error; err != nil {
		return nil, err
	}
	return messages, nil
}

func (r *MessageRepository) FindAllAuthors() ([]string, error) {
	var authors []string
	if err := r.db.Model(&model.Message{}).Distinct("author").Order("author ASC").Pluck("author", &authors).Error; err != nil {
		return nil, err
	}
	return authors, nil
}
