package dto

import (
	"brex/interview/internal/model"
)

type AuthorDTO struct {
	ID   string `json:"id"`
	Name string `json:"name"`
	Age  *int   `json:"age"`
}

func ToAuthorDTO(a *model.Author) *AuthorDTO {
	if a == nil {
		return nil
	}
	return &AuthorDTO{
		ID:   a.ID.String(),
		Name: a.Name,
		Age:  a.Age,
	}
}

func ToAuthorDTOs(authors []*model.Author) []*AuthorDTO {
	dtos := make([]*AuthorDTO, len(authors))
	for i, a := range authors {
		dtos[i] = ToAuthorDTO(a)
	}
	return dtos
}
