package model

import (
	"github.com/google/uuid"
	"gorm.io/gorm"
)

type Author struct {
	ID   uuid.UUID `gorm:"type:text;primary_key" json:"id"`
	Name string    `gorm:"type:varchar(255);not null" json:"name"`
	Age  *int      `gorm:"type:integer" json:"age"`
}

func (a *Author) BeforeCreate(tx *gorm.DB) error {
	if a.ID == uuid.Nil {
		a.ID = uuid.New()
	}
	return nil
}
