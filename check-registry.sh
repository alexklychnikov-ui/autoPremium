#!/bin/bash

# Скрипт для проверки доступа к Docker Registry

set -e

# Загрузка переменных из .env если файл существует
if [ -f .env ]; then
    set -a
    source .env
    set +a
fi

REGISTRY_HOST="${REGISTRY_HOST:-localhost}"
REGISTRY_PATH="${REGISTRY_PATH:-/registry}"
REGISTRY_USER="${REGISTRY_USER:-admin}"
REGISTRY_PASSWORD="${REGISTRY_PASSWORD:-Kentavr4801}"

echo "=== Проверка Docker Registry ==="
echo "Registry: $REGISTRY_HOST"
echo ""

# Проверка доступности Registry через Nginx
echo "1. Проверка доступности Registry через Nginx..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://$REGISTRY_HOST$REGISTRY_PATH/ 2>&1)
if [ "$HTTP_CODE" = "401" ]; then
    echo "   ✅ Registry доступен через Nginx (HTTP $HTTP_CODE - требуется авторизация)"
else
    echo "   ❌ Registry недоступен (HTTP $HTTP_CODE)"
    echo "   Проверьте статус: docker compose ps registry nginx"
    exit 1
fi

# Проверка авторизации через curl
echo ""
echo "2. Проверка авторизации через curl..."
RESPONSE=$(curl -s -u "$REGISTRY_USER:$REGISTRY_PASSWORD" http://$REGISTRY_HOST$REGISTRY_PATH/v2/)
if [ "$RESPONSE" = "{}" ]; then
    echo "   ✅ Авторизация успешна"
else
    echo "   ❌ Ошибка авторизации: $RESPONSE"
    exit 1
fi

# Проверка списка репозиториев
echo ""
echo "3. Список репозиториев в Registry:"
CATALOG=$(curl -s -u "$REGISTRY_USER:$REGISTRY_PASSWORD" http://$REGISTRY_HOST$REGISTRY_PATH/v2/_catalog)
echo "   $CATALOG"

# Проверка docker login
echo ""
echo "4. Проверка docker login..."
if docker login $REGISTRY_HOST -u "$REGISTRY_USER" --password-stdin <<< "$REGISTRY_PASSWORD" > /dev/null 2>&1; then
    echo "   ✅ Docker login успешен"
else
    echo "   ⚠️  Docker login не удался (может потребоваться настройка insecure-registries)"
    echo "   Проверьте настройки insecure-registries в /etc/docker/daemon.json"
fi

# Проверка push/pull (если есть тестовый образ)
echo ""
echo "5. Проверка работы Registry:"
if docker images | grep -q "$REGISTRY_HOST/test-image"; then
    echo "   ✅ Тестовый образ найден"
    echo "   Для проверки push: docker push $REGISTRY_HOST/test-image:latest"
    echo "   Для проверки pull: docker pull $REGISTRY_HOST/test-image:latest"
else
    echo "   ℹ️  Тестовый образ не найден"
    echo "   Для создания тестового образа:"
    echo "   docker pull hello-world"
    echo "   docker tag hello-world $REGISTRY_HOST/test-image:latest"
    echo "   docker push $REGISTRY_HOST/test-image:latest"
fi

echo ""
echo "=== Проверка завершена ==="
