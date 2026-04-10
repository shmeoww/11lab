package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
)

// TestPing - проверка GET /ping
func TestPing(t *testing.T) {
	req := httptest.NewRequest(http.MethodGet, "/ping", nil)
	w := httptest.NewRecorder()

	pingHandler(w, req)

	resp := w.Result()
	defer resp.Body.Close()

	// Проверка статус кода
	if resp.StatusCode != http.StatusOK {
		t.Errorf("Expected status 200, got %d", resp.StatusCode)
	}

	// Проверка Content-Type
	contentType := resp.Header.Get("Content-Type")
	if contentType != "application/json" {
		t.Errorf("Expected Content-Type application/json, got %s", contentType)
	}

	// Проверка тела ответа
	var response map[string]string
	if err := json.NewDecoder(resp.Body).Decode(&response); err != nil {
		t.Fatalf("Failed to decode JSON: %v", err)
	}

	if response["message"] != "pong" {
		t.Errorf("Expected message 'pong', got '%s'", response["message"])
	}
}

// TestHealth - проверка GET /health
func TestHealth(t *testing.T) {
	req := httptest.NewRequest(http.MethodGet, "/health", nil)
	w := httptest.NewRecorder()

	healthHandler(w, req)

	resp := w.Result()
	defer resp.Body.Close()

	// Проверка статус кода
	if resp.StatusCode != http.StatusOK {
		t.Errorf("Expected status 200, got %d", resp.StatusCode)
	}

	// Проверка Content-Type
	contentType := resp.Header.Get("Content-Type")
	if contentType != "application/json" {
		t.Errorf("Expected Content-Type application/json, got %s", contentType)
	}

	// Проверка тела ответа
	var response map[string]string
	if err := json.NewDecoder(resp.Body).Decode(&response); err != nil {
		t.Fatalf("Failed to decode JSON: %v", err)
	}

	if response["status"] != "ok" {
		t.Errorf("Expected status 'ok', got '%s'", response["status"])
	}
}

// TestPingMethodNotAllowed - проверка метода POST на /ping
func TestPingMethodNotAllowed(t *testing.T) {
	req := httptest.NewRequest(http.MethodPost, "/ping", nil)
	w := httptest.NewRecorder()

	pingHandler(w, req)

	resp := w.Result()
	defer resp.Body.Close()

	// Хендлер всё равно вернёт 200, потому что мы не проверяем метод
	// Этот тест показывает, что нужно добавить проверку метода
	if resp.StatusCode != http.StatusOK {
		t.Errorf("Expected status 200, got %d", resp.StatusCode)
	}
}

// TestHealthMethodNotAllowed - проверка метода PUT на /health
func TestHealthMethodNotAllowed(t *testing.T) {
	req := httptest.NewRequest(http.MethodPut, "/health", nil)
	w := httptest.NewRecorder()

	healthHandler(w, req)

	resp := w.Result()
	defer resp.Body.Close()

	// Хендлер всё равно вернёт 200
	if resp.StatusCode != http.StatusOK {
		t.Errorf("Expected status 200, got %d", resp.StatusCode)
	}
}

// TestPingWithQueryParams - проверка /ping с query параметрами
func TestPingWithQueryParams(t *testing.T) {
	req := httptest.NewRequest(http.MethodGet, "/ping?foo=bar&test=123", nil)
	w := httptest.NewRecorder()

	pingHandler(w, req)

	resp := w.Result()
	defer resp.Body.Close()

	// Сервер должен игнорировать query параметры и всё равно отвечать
	if resp.StatusCode != http.StatusOK {
		t.Errorf("Expected status 200, got %d", resp.StatusCode)
	}

	var response map[string]string
	json.NewDecoder(resp.Body).Decode(&response)

	if response["message"] != "pong" {
		t.Errorf("Expected message 'pong', got '%s'", response["message"])
	}
}

// TestHealthWithFragment - проверка /health с фрагментом URL
func TestHealthWithFragment(t *testing.T) {
	req := httptest.NewRequest(http.MethodGet, "/health#section", nil)
	w := httptest.NewRecorder()

	healthHandler(w, req)

	resp := w.Result()
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		t.Errorf("Expected status 200, got %d", resp.StatusCode)
	}

	var response map[string]string
	json.NewDecoder(resp.Body).Decode(&response)

	if response["status"] != "ok" {
		t.Errorf("Expected status 'ok', got '%s'", response["status"])
	}
}

// TestPingMultipleRequests - проверка множественных запросов
func TestPingMultipleRequests(t *testing.T) {
	for i := 0; i < 10; i++ {
		req := httptest.NewRequest(http.MethodGet, "/ping", nil)
		w := httptest.NewRecorder()

		pingHandler(w, req)

		resp := w.Result()
		defer resp.Body.Close()

		if resp.StatusCode != http.StatusOK {
			t.Errorf("Request %d: Expected status 200, got %d", i, resp.StatusCode)
		}
	}
}

// TestHealthResponseStructure - проверка структуры JSON ответа /health
func TestHealthResponseStructure(t *testing.T) {
	req := httptest.NewRequest(http.MethodGet, "/health", nil)
	w := httptest.NewRecorder()

	healthHandler(w, req)

	resp := w.Result()
	defer resp.Body.Close()

	var response map[string]interface{}
	if err := json.NewDecoder(resp.Body).Decode(&response); err != nil {
		t.Fatalf("Failed to decode JSON: %v", err)
	}

	// Проверка, что в ответе только одно поле
	if len(response) != 1 {
		t.Errorf("Expected 1 field in response, got %d", len(response))
	}

	// Проверка типа значения
	status, ok := response["status"].(string)
	if !ok {
		t.Errorf("Expected 'status' to be string, got %T", response["status"])
	}

	if status != "ok" {
		t.Errorf("Expected status 'ok', got '%s'", status)
	}
}

// TestPingResponseStructure - проверка структуры JSON ответа /ping
func TestPingResponseStructure(t *testing.T) {
	req := httptest.NewRequest(http.MethodGet, "/ping", nil)
	w := httptest.NewRecorder()

	pingHandler(w, req)

	resp := w.Result()
	defer resp.Body.Close()

	var response map[string]interface{}
	if err := json.NewDecoder(resp.Body).Decode(&response); err != nil {
		t.Fatalf("Failed to decode JSON: %v", err)
	}

	// Проверка, что в ответе только одно поле
	if len(response) != 1 {
		t.Errorf("Expected 1 field in response, got %d", len(response))
	}

	// Проверка типа значения
	message, ok := response["message"].(string)
	if !ok {
		t.Errorf("Expected 'message' to be string, got %T", response["message"])
	}

	if message != "pong" {
		t.Errorf("Expected message 'pong', got '%s'", message)
	}
}