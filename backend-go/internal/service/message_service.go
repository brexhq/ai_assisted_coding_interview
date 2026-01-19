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

func (s *MessageService) CreateMessage(author string) (*model.Message, error) {
	if author == "" {
		author = "Anonymous"
	}
	message := &model.Message{
		Content:   "Hello World",
		Author:    author,
		CreatedAt: time.Now(),
	}
	if err := s.repo.Create(message); err != nil {
		return nil, err
	}
	return message, nil
}

func (s *MessageService) DeleteMessage(id string) error {
	return s.repo.Delete(id)
}

func (s *MessageService) GetMessages(author string) ([]*model.Message, error) {
	return s.repo.FindAll(author)
}

func (s *MessageService) GetAuthors() ([]string, error) {
	return s.repo.FindAllAuthors()
}
