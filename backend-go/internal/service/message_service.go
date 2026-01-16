package service

import (
	"brex/interview/internal/model"
	"brex/interview/internal/repository"
	"time"

	"gorm.io/gorm"
)

type MessageService struct {
	repo *repository.MessageRepository
}

func NewMessageService(db *gorm.DB) *MessageService {
	return &MessageService{
		repo: repository.NewMessageRepository(db),
	}
}

func (s *MessageService) GetLatestMessages(limit int) ([]*model.Message, error) {
	if limit <= 0 {
		limit = 10
	}
	return s.repo.FindLatestMessages(limit)
}

func (s *MessageService) CreateMessage() (*model.Message, error) {
	message := &model.Message{
		Content:   "Hello World",
		CreatedAt: time.Now(),
	}
	if err := s.repo.Create(message); err != nil {
		return nil, err
	}
	return message, nil
}
