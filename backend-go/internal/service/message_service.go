package service

import (
	"brex/interview/internal/model"
	"brex/interview/internal/repository"
	"time"

	"gorm.io/gorm"
)

type MessageService struct {
	repo       *repository.MessageRepository
	authorRepo *repository.AuthorRepository
}

func NewMessageService(db *gorm.DB) *MessageService {
	return &MessageService{
		repo:       repository.NewMessageRepository(db),
		authorRepo: repository.NewAuthorRepository(db),
	}
}

func (s *MessageService) GetLatestMessages(limit int) ([]*model.Message, error) {
	if limit <= 0 {
		limit = 10
	}
	return s.repo.FindLatestMessages(limit)
}

func (s *MessageService) CreateMessage(authorNames []string) (*model.Message, error) {
	if len(authorNames) == 0 {
		authorNames = []string{"Anonymous"}
	}

	// Find or create authors
	var authors []*model.Author
	for _, name := range authorNames {
		if name == "" {
			continue
		}
		author, err := s.authorRepo.FindOrCreate(name)
		if err != nil {
			return nil, err
		}
		authors = append(authors, author)
	}

	if len(authors) == 0 {
		author, err := s.authorRepo.FindOrCreate("Anonymous")
		if err != nil {
			return nil, err
		}
		authors = append(authors, author)
	}

	message := &model.Message{
		Content:   "Hello World",
		Authors:   authors,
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

func (s *MessageService) GetMessages(authorName string) ([]*model.Message, error) {
	return s.repo.FindAll(authorName)
}

func (s *MessageService) GetAuthors() ([]*model.Author, error) {
	return s.authorRepo.FindAll()
}
