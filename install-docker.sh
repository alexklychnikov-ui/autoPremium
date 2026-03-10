#!/bin/bash

# Скрипт установки Docker и Docker Compose для Ubuntu 20.04

set -e

echo "=== Установка Docker и Docker Compose ==="

# Обновление пакетов
echo "Обновление списка пакетов..."
apt-get update

# Установка зависимостей
echo "Установка зависимостей..."
apt-get install -y \
    ca-certificates \
    curl \
    gnupg \
    lsb-release

# Добавление GPG ключа Docker
echo "Добавление GPG ключа Docker..."
mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Добавление репозитория Docker
echo "Добавление репозитория Docker..."
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null

# Установка Docker
echo "Установка Docker..."
apt-get update
apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Запуск Docker
echo "Запуск Docker..."
systemctl enable docker
systemctl start docker

# Проверка версий
echo ""
echo "=== Установка завершена ==="
echo "Docker версия:"
docker --version
echo ""
echo "Docker Compose версия:"
docker compose version
echo ""
echo "Статус Docker:"
systemctl status docker --no-pager | head -n 3
