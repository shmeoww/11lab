# Stage 1: Сборка приложения
FROM golang:1.26-alpine AS builder

# Устанавливаем рабочую директорию
WORKDIR /build

# Копируем файлы зависимостей и исходный код
COPY go.mod .
COPY go-app/main.go .

# Собираем статически слинкованный бинарник
# CGO_ENABLED=0 - отключаем CGO для статической линковки
# -ldflags="-s -w" - убираем отладочную информацию для уменьшения размера
RUN CGO_ENABLED=0 GOOS=linux GOARCH=amd64 \
    go build -ldflags="-s -w" -o app main.go

# Stage 2: Финальный образ
FROM scratch

# Копируем бинарник из builder
COPY --from=builder /build/app /app

# Экспортируем порт
EXPOSE 8080

# Запускаем приложение
ENTRYPOINT ["/app"]