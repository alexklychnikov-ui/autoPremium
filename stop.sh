#!/bin/bash

# Скрипт остановки инфраструктуры

echo "=== Остановка Docker Compose инфраструктуры ==="

docker compose down

echo "Инфраструктура остановлена"
