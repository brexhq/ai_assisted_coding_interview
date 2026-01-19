package rest

import (
	"brex/interview/internal/dto"
	"brex/interview/internal/service"
	"encoding/json"
	"net/http"
	"strconv"

	"github.com/gorilla/mux"
)

type MessageHandler struct {
	service *service.MessageService
}

func NewMessageHandler(service *service.MessageService) *MessageHandler {
	return &MessageHandler{service: service}
}

func (h *MessageHandler) GetLatestMessages(w http.ResponseWriter, r *http.Request) {
	limitStr := r.URL.Query().Get("limit")
	if limitStr == "" {
		limitStr = "10"
	}

	limit, err := strconv.Atoi(limitStr)
	if err != nil {
		limit = 10
	}

	messages, err := h.service.GetLatestMessages(limit)
	if err != nil {
		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(http.StatusInternalServerError)
		json.NewEncoder(w).Encode(map[string]string{"error": err.Error()})
		return
	}

	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusOK)
	json.NewEncoder(w).Encode(dto.ToMessageDTOs(messages))
}

type CreateMessageRequest struct {
	Authors []string `json:"authors"`
}

func (h *MessageHandler) CreateMessage(w http.ResponseWriter, r *http.Request) {
	var req CreateMessageRequest
	if r.Body != nil {
		json.NewDecoder(r.Body).Decode(&req)
	}

	message, err := h.service.CreateMessage(req.Authors)
	if err != nil {
		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(http.StatusInternalServerError)
		json.NewEncoder(w).Encode(map[string]string{"error": err.Error()})
		return
	}

	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusOK)
	json.NewEncoder(w).Encode(dto.ToMessageDTO(message))
}

func SetupRoutes(r *mux.Router, messageService *service.MessageService) {
	handler := NewMessageHandler(messageService)

	api := r.PathPrefix("/api").Subrouter()
	messages := api.PathPrefix("/messages").Subrouter()

	messages.HandleFunc("/latest", handler.GetLatestMessages).Methods("GET", "OPTIONS")
	messages.HandleFunc("", handler.CreateMessage).Methods("POST", "OPTIONS")
}
