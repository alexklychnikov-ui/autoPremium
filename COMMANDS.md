# Команды для работы с инфраструктурой

## Установка Docker и Docker Compose

```bash
./install-docker.sh
```

Или вручную:

```bash
# Обновление пакетов
apt-get update

# Установка зависимостей
apt-get install -y ca-certificates curl gnupg lsb-release

# Добавление GPG ключа
mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Добавление репозитория
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null

# Установка
apt-get update
apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Запуск
systemctl enable docker
systemctl start docker
```

## Настройка авторизации Docker Registry

```bash
./setup-registry-auth.sh <username> <password>
```

Пример:
```bash
./setup-registry-auth.sh admin mypassword
```

## Запуск инфраструктуры

```bash
# Создать .env файл (если его нет)
cp .env.example .env

# Запустить все сервисы
./start.sh

# Или вручную
docker compose up -d
```

## Остановка инфраструктуры

```bash
./stop.sh

# Или вручную
docker compose down
```

## Полезные команды

### Просмотр логов
```bash
# Все сервисы
docker compose logs -f

# Конкретный сервис
docker compose logs -f nginx
docker compose logs -f postgres
docker compose logs -f registry
```

### Проверка статуса
```bash
docker compose ps
```

### Перезапуск сервиса
```bash
docker compose restart nginx
```

### Вход в контейнер
```bash
docker exec -it postgres psql -U appuser -d appdb
docker exec -it nginx sh
```

### Работа с Docker Registry

**Важно:** Для работы с Registry по HTTP (без SSL) нужно настроить insecure-registries в `/etc/docker/daemon.json`:
```json
{
  "insecure-registries": ["193.168.196.12:5000"]
}
```
После изменения перезапустите Docker: `systemctl restart docker`

**Проверка Registry:**
```bash
# Автоматическая проверка
./check-registry.sh

# Или вручную через curl
curl -u admin:Kentavr4801 http://localhost:5000/v2/
curl -u admin:Kentavr4801 http://localhost:5000/v2/_catalog
```

**Работа с Registry:**

**Важно:** Прямой доступ к порту 5000 закрыт. Registry доступен только через Nginx на `/registry/` с авторизацией.

**Через браузер:**
- URL: `http://193.168.196.12/registry/`
- Браузер запросит логин и пароль
- Username: `admin`
- Password: `Kentavr4801`

**Через Docker (нужно настроить insecure-registries):**
```bash
# Вход в registry через Nginx
docker login 193.168.196.12 -u admin
# Введите пароль при запросе

# Или через переменные окружения
docker login 193.168.196.12 -u admin --password-stdin <<< "Kentavr4801"

# Тегирование образа (используйте путь /registry/v2/)
docker tag <image> 193.168.196.12/registry/<image-name>:<tag>

# Отправка образа
docker push 193.168.196.12/registry/<image-name>:<tag>

# Загрузка образа
docker pull 193.168.196.12/registry/<image-name>:<tag>
```

**Через curl:**
```bash
# Список репозиториев
curl -u admin:Kentavr4801 http://193.168.196.12/registry/v2/_catalog

# Проверка доступности
curl -u admin:Kentavr4801 http://193.168.196.12/registry/v2/
```

### Доступ к pgAdmin

pgAdmin доступен только локально на порту 5050:
- URL: http://localhost:5050
- Email: из переменной PGADMIN_EMAIL (.env)
- Password: из переменной PGADMIN_PASSWORD (.env)

Для подключения к PostgreSQL в pgAdmin:
- Host: postgres
- Port: 5432
- Database: из переменной POSTGRES_DB (.env)
- Username: из переменной POSTGRES_USER (.env)
- Password: из переменной POSTGRES_PASSWORD (.env)

## Архитектура сетей

- **frontend_net**: Nginx, Registry, Backend (когда будет добавлен)
- **backend_net**: PostgreSQL, pgAdmin, Backend

Правила доступа:
- Nginx → Backend (через frontend_net)
- Backend → PostgreSQL (через backend_net)
- pgAdmin → PostgreSQL (через backend_net)
- Nginx НЕ имеет доступа к PostgreSQL
