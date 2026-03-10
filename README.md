# AutoPremium - Production Docker Compose Infrastructure

Production-ready Docker Compose инфраструктура для веб-приложения на Ubuntu 20.04+.

## 📋 Описание

Инфраструктура включает:
- **Nginx** - Reverse proxy и единственная точка входа
- **PostgreSQL 15** - База данных с persistent storage
- **pgAdmin** - Веб-интерфейс для управления БД
- **Docker Registry** - Приватный реестр Docker образов с авторизацией
- **Watchtower** - Автоматическое обновление контейнеров

## 🏗️ Архитектура

```
┌─────────────┐
│   Nginx     │ (Порт 80) - Единственная точка входа
└──────┬──────┘
       │
   ┌───┴───┐
   │       │
┌──▼──┐ ┌──▼──────┐
│pgAdmin│ │Registry│
└──┬───┘ └────────┘
   │
┌──▼──────┐
│PostgreSQL│
└─────────┘
```

### Сети

- **frontend_net**: Nginx, Registry, Backend (когда будет добавлен)
- **backend_net**: PostgreSQL, pgAdmin, Backend

### Безопасность

- Изоляция контейнеров через Docker networks
- Nginx не имеет прямого доступа к PostgreSQL
- Registry требует авторизацию через htpasswd
- pgAdmin доступен только локально (localhost:5050)
- Ограничены ресурсы контейнеров (CPU, память)
- Прямой доступ к Registry на порту 5000 закрыт

## 🚀 Быстрый старт

### Требования

- Ubuntu 20.04 или выше
- Root доступ или sudo права

### Установка

1. **Клонируйте репозиторий:**
```bash
git clone <repository-url>
cd autoPremium
```

2. **Установите Docker и Docker Compose:**
```bash
./install-docker.sh
```

3. **Настройте переменные окружения:**
```bash
cp .env.example .env
# Отредактируйте .env и измените пароли!
nano .env
```

4. **Запустите инфраструктуру:**
```bash
./start.sh
```

## 📝 Конфигурация

### Переменные окружения (.env)

```bash
# PostgreSQL
POSTGRES_DB=autoPremium
POSTGRES_USER=Alexander
POSTGRES_PASSWORD=your_password

# pgAdmin
PGADMIN_EMAIL=admin@example.com
PGADMIN_PASSWORD=your_password

# Docker Registry
REGISTRY_USER=admin
REGISTRY_PASSWORD=your_password
REGISTRY_HTTP_SECRET=your-secret-key
```

**⚠️ ВАЖНО:** Измените все пароли перед использованием в production!

## 🔧 Использование

### Управление инфраструктурой

```bash
# Запуск
./start.sh

# Остановка
./stop.sh

# Просмотр статуса
docker compose ps

# Просмотр логов
docker compose logs -f
```

### Доступ к сервисам

#### Nginx
- URL: `http://YOUR_SERVER_IP`
- Статус: `http://YOUR_SERVER_IP/health`

#### pgAdmin
- URL: `http://localhost:5050` (только локально)
- Или через Nginx: `http://YOUR_SERVER_IP/pgadmin/`
- Логин: из переменной `PGADMIN_EMAIL`
- Пароль: из переменной `PGADMIN_PASSWORD`

**Подключение к PostgreSQL в pgAdmin:**
- Host: `postgres`
- Port: `5432`
- Database: из переменной `POSTGRES_DB`
- Username: из переменной `POSTGRES_USER`
- Password: из переменной `POSTGRES_PASSWORD`

#### Docker Registry
- URL: `http://YOUR_SERVER_IP/registry/`
- Username: из переменной `REGISTRY_USER`
- Password: из переменной `REGISTRY_PASSWORD`

**Работа с Registry:**

```bash
# Вход в Registry
docker login YOUR_SERVER_IP -u admin

# Тегирование образа
docker tag <image> YOUR_SERVER_IP/registry/<image-name>:<tag>

# Отправка образа
docker push YOUR_SERVER_IP/registry/<image-name>:<tag>

# Загрузка образа
docker pull YOUR_SERVER_IP/registry/<image-name>:<tag>
```

**⚠️ Для работы через Docker нужно настроить insecure-registries:**
```json
// /etc/docker/daemon.json
{
  "insecure-registries": ["YOUR_SERVER_IP:5000"]
}
```
После изменения перезапустите Docker: `systemctl restart docker`

### Проверка Registry

```bash
./check-registry.sh
```

## 📁 Структура проекта

```
autoPremium/
├── docker-compose.yml      # Основная конфигурация
├── .env.example            # Пример переменных окружения
├── .gitignore              # Git ignore правила
├── README.md               # Документация
├── WORK_LOG.md             # Версионный лог работы
├── install-docker.sh       # Установка Docker
├── start.sh                # Запуск инфраструктуры
├── stop.sh                 # Остановка инфраструктуры
├── check-registry.sh       # Проверка Registry
├── setup-registry-auth.sh  # Настройка авторизации Registry
├── COMMANDS.md             # Дополнительные команды
├── nginx/
│   ├── nginx.conf          # Конфигурация Nginx
│   └── .htpasswd           # Авторизация (не в git)
├── registry/
│   ├── config.yml          # Конфигурация Registry
│   └── auth/               # Директория для авторизации
└── backend/                # Для будущего backend
```

## 🔒 Безопасность

### Рекомендации для production

1. **Измените все пароли** в `.env` файле
2. **Настройте SSL/TLS** для Nginx (HTTPS)
3. **Ограничьте доступ** к портам через firewall
4. **Регулярно обновляйте** образы контейнеров
5. **Мониторьте логи** на предмет подозрительной активности
6. **Делайте резервные копии** volumes (postgres_data, registry_data)

### Firewall

```bash
# Разрешить только необходимые порты
ufw allow 22/tcp    # SSH
ufw allow 80/tcp    # HTTP (Nginx)
ufw enable
```

## 🔄 Обновление контейнеров

Watchtower автоматически обновляет контейнеры с меткой `com.centurylinklabs.watchtower.enable=true` каждые 5 минут.

Для ручного обновления:
```bash
docker compose pull
docker compose up -d
```

## 🐛 Устранение неполадок

### Проверка статуса контейнеров
```bash
docker compose ps
docker compose logs <service-name>
```

### Проверка сетей
```bash
docker network ls
docker network inspect autopremium_frontend_net
docker network inspect autopremium_backend_net
```

### Проверка volumes
```bash
docker volume ls
docker volume inspect autopremium_postgres_data
```

### Пересоздание контейнера
```bash
docker compose up -d --force-recreate <service-name>
```

## 📚 Дополнительная документация

- [COMMANDS.md](COMMANDS.md) - Подробные команды для работы
- [WORK_LOG.md](WORK_LOG.md) - Версионный лог изменений

## 🚧 Планы развития

- [ ] Добавление backend контейнера
- [ ] Настройка CI/CD
- [ ] Добавление мониторинга (Prometheus, Grafana)
- [ ] Настройка SSL/TLS сертификатов
- [ ] Добавление frontend build контейнера

## 📄 Лицензия

[Укажите лицензию]

## 👤 Автор

[Ваше имя/команда]

## 🤝 Вклад

Приветствуются Pull Request'ы и Issues!
