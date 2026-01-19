package repository

import (
	"brex/interview/internal/model"

	"gorm.io/gorm"
)

type AuthorRepository struct {
	db *gorm.DB
}

func NewAuthorRepository(db *gorm.DB) *AuthorRepository {
	return &AuthorRepository{db: db}
}

func (r *AuthorRepository) FindByName(name string) (*model.Author, error) {
	var author model.Author
	if err := r.db.Where("name = ?", name).First(&author).Error; err != nil {
		return nil, err
	}
	return &author, nil
}

func (r *AuthorRepository) FindOrCreate(name string) (*model.Author, error) {
	var author model.Author
	err := r.db.Where("name = ?", name).First(&author).Error
	if err == nil {
		return &author, nil
	}
	if err != gorm.ErrRecordNotFound {
		return nil, err
	}
	// Create new author
	author = model.Author{
		Name: name,
	}
	if err := r.db.Create(&author).Error; err != nil {
		return nil, err
	}
	return &author, nil
}

func (r *AuthorRepository) FindAll() ([]*model.Author, error) {
	var authors []*model.Author
	if err := r.db.Order("name ASC").Find(&authors).Error; err != nil {
		return nil, err
	}
	return authors, nil
}

func (r *AuthorRepository) FindByID(id string) (*model.Author, error) {
	var author model.Author
	if err := r.db.Where("id = ?", id).First(&author).Error; err != nil {
		return nil, err
	}
	return &author, nil
}
