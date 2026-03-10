#!/bin/bash

# Скрипт для настройки авторизации Docker Registry
# Использование: ./setup-registry-auth.sh <username> <password>

if [ $# -ne 2 ]; then
    echo "Использование: $0 <username> <password>"
    exit 1
fi

USERNAME=$1
PASSWORD=$2

# Создаем директорию для auth если её нет
mkdir -p registry/auth

# Проверяем наличие htpasswd
if ! command -v htpasswd &> /dev/null; then
    echo "Установка apache2-utils для htpasswd..."
    apt-get update && apt-get install -y apache2-utils
fi

# Создаем или обновляем файл htpasswd
if [ -f registry/auth/htpasswd ]; then
    htpasswd -B registry/auth/htpasswd "$USERNAME" <<< "$PASSWORD"
else
    htpasswd -Bbc registry/auth/htpasswd "$USERNAME" "$PASSWORD"
fi

echo "Авторизация настроена для пользователя: $USERNAME"
echo "Файл: registry/auth/htpasswd"
echo ""
echo "Для входа используйте:"
echo "docker login $(hostname -I | awk '{print $1}'):5000"
