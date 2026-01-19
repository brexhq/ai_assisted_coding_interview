package model

import (
	"time"

	"github.com/google/uuid"
	"gorm.io/gorm"
)

type Message struct {
	ID        uuid.UUID `gorm:"type:text;primary_key" json:"id"`
	Content   string    `gorm:"type:varchar(255);not null;default:'Hello World'" json:"content"`
	AuthorID  uuid.UUID `gorm:"type:text;not null" json:"authorId"`
	Author    *Author   `gorm:"foreignKey:AuthorID" json:"author"`
	CreatedAt time.Time `gorm:"not null;default:CURRENT_TIMESTAMP" json:"createdAt"`
}

func (m *Message) BeforeCreate(tx *gorm.DB) error {
	if m.ID == uuid.Nil {
		m.ID = uuid.New()
	}
	if m.CreatedAt.IsZero() {
		m.CreatedAt = time.Now()
	}
	return nil
}
