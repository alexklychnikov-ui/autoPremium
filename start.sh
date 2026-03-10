#!/bin/bash

# Скрипт запуска инфраструктуры

set -e

echo "=== Запуск Docker Compose инфраструктуры ==="

# Проверка наличия Docker
if ! command -v docker &> /dev/null; then
    echo "Docker не установлен!"
    echo "Запустите сначала: ./install-docker.sh"
    exit 1
fi

# Проверка наличия docker compose
if ! docker compose version &> /dev/null; then
    echo "Docker Compose не установлен!"
    echo "Запустите сначала: ./install-docker.sh"
    exit 1
fi

# Проверка наличия .env файла
if [ ! -f .env ]; then
    echo "Создание .env файла из примера..."
    cp .env.example .env
    echo "ВНИМАНИЕ: Измените пароли в .env файле перед использованием в production!"
fi

# Загрузка переменных из .env
set -a
source .env
set +a

# Настройка авторизации Registry из .env
if [ ! -f registry/auth/htpasswd ]; then
    echo "Настройка авторизации Docker Registry из .env..."
    
    if [ -z "$REGISTRY_USER" ] || [ -z "$REGISTRY_PASSWORD" ]; then
        echo "ОШИБКА: REGISTRY_USER и REGISTRY_PASSWORD должны быть указаны в .env файле!"
        exit 1
    fi
    
    # Создаем директорию для auth если её нет
    mkdir -p registry/auth
    
    # Проверяем наличие htpasswd
    if ! command -v htpasswd &> /dev/null; then
        echo "Установка apache2-utils для htpasswd..."
        apt-get update && apt-get install -y apache2-utils
    fi
    
    # Создаем файл htpasswd
    htpasswd -Bbc registry/auth/htpasswd "$REGISTRY_USER" "$REGISTRY_PASSWORD"
    echo "Авторизация Registry настроена для пользователя: $REGISTRY_USER"
else
    echo "Файл registry/auth/htpasswd уже существует, пропускаем настройку."
fi

# Запуск контейнеров
echo "Запуск контейнеров..."
docker compose up -d

# Ожидание готовности сервисов
echo "Ожидание готовности сервисов..."
sleep 5

# Проверка статуса
echo ""
echo "=== Статус контейнеров ==="
docker compose ps

echo ""
echo "=== Информация о доступе ==="
echo "Nginx: http://$(hostname -I | awk '{print $1}')"
echo "pgAdmin: http://localhost:5050 (только локально)"
echo "Docker Registry: $(hostname -I | awk '{print $1}'):5000"
echo ""
echo "Для просмотра логов: docker compose logs -f"
