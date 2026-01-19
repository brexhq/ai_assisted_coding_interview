package dto

import (
	"brex/interview/internal/model"
	"time"
)

type MessageDTO struct {
	ID        string     `json:"id"`
	Content   string     `json:"content"`
	Author    *AuthorDTO `json:"author"`
	CreatedAt string     `json:"createdAt"`
}

func ToMessageDTO(m *model.Message) *MessageDTO {
	return &MessageDTO{
		ID:        m.ID.String(),
		Content:   m.Content,
		Author:    ToAuthorDTO(m.Author),
		CreatedAt: m.CreatedAt.Format(time.RFC3339),
	}
}

func ToMessageDTOs(messages []*model.Message) []*MessageDTO {
	dtos := make([]*MessageDTO, len(messages))
	for i, m := range messages {
		dtos[i] = ToMessageDTO(m)
	}
	return dtos
}
