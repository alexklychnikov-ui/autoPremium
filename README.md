# AutoPremium — Лид-генерация для премиум автосервиса

Production-ready Docker Compose инфраструктура для веб-приложения лид-генерации (премиум автосервис) на Ubuntu 20.04+.

## 📋 Описание

Полнофункциональное приложение:
- **Frontend** — форма заявки с трекингом поведения (Vite, vanilla JS)
- **Backend** — FastAPI, CRUD, PostgreSQL (приватный, только внутри сети)
- **Nginx** — reverse proxy, единственная точка входа
- **PostgreSQL 15** — БД с persistent storage
- **pgAdmin** — веб-интерфейс для управления БД
- **Docker Registry** — приватный реестр с авторизацией
- **Watchtower** — автообновление контейнеров

## 🏗️ Архитектура

```
┌─────────────┐
│   Nginx     │ (Порт 80) — / (frontend), /api/, /docs, /pgadmin/, /registry/
└──────┬──────┘
       │
   ┌───┴───────┬────────────┐
   │           │            │
┌──▼──┐   ┌───▼───┐   ┌────▼────┐
│Frontend│ │Backend│   │pgAdmin  │
│ (dist) │ │FastAPI│   │Registry │
└───────┘ └───┬───┘   └─────────┘
              │
         ┌────▼────┐
         │PostgreSQL│
         └─────────┘
```

### Сети

- **frontend_net**: Nginx, Registry, Backend
- **backend_net**: PostgreSQL, pgAdmin, Backend
- Backend не пробрасывает порты — доступ только через Nginx

### Безопасность

- Изоляция контейнеров через Docker networks
- Nginx не имеет прямого доступа к PostgreSQL
- Registry требует авторизацию через htpasswd
- pgAdmin: 512M RAM, доступ через Nginx /pgadmin/
- Ограничены ресурсы контейнеров (CPU, память)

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

# JWT (админ-панель)
JWT_SECRET=your-jwt-secret-key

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

#### Frontend (форма заявки)
- URL: `http://YOUR_SERVER_IP/`
- Форма с полями: контакты, бизнес, задача, бюджет, способ связи
- Трекинг поведения: время на странице, клики, возвраты

#### Backend API
- Swagger UI: `http://YOUR_SERVER_IP/docs`
- OpenAPI: `http://YOUR_SERVER_IP/openapi.json`
- Health: `http://YOUR_SERVER_IP/health`

**API endpoints:**
| Метод | Endpoint | Описание |
|-------|----------|----------|
| POST | `/api/submit/` | Отправка заявки (lead + behavior) |
| GET/POST | `/api/leads/` | Список и создание заявок (JWT) |
| GET/PATCH/DELETE | `/api/leads/{id}` | Одна заявка (JWT) |
| GET/POST | `/api/lead-behaviors/` | Поведение пользователей (JWT) |
| GET | `/api/lead-behaviors/by-lead/{id}` | Поведение по lead (JWT) |
| GET/POST | `/api/admin-config/` | Конфиг (services, budget_ranges) (JWT) |
| GET | `/api/admin-config/key/{key}` | Конфиг по ключу (публичный) |
| POST | `/api/behavior-metrics/` | Метрики поведения (время, клики, курсор) |
| GET | `/api/behavior-metrics/` | Список метрик |
| GET | `/api/behavior-metrics/heatmap/aggregate` | Агрегат для heatmap курсора |
| GET | `/api/auth/admins-exist` | Есть ли админы (can_register) |
| POST | `/api/auth/login` | Вход (JWT) |
| POST | `/api/auth/register` | Регистрация первого админа |
| GET | `/api/auth/me` | Текущий админ (JWT) |

#### Админ-панель
- URL: `http://YOUR_SERVER_IP/admin/`
- JWT авторизация, localStorage токен
- Список заявок, CRUD для admin_configs (услуги, budget_ranges)
- Кнопка «Статистика пользователей»: время на странице (день/неделя/месяц), heatmap координат курсора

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
├── backend/
│   ├── main.py
│   ├── seed_data.py        # Тестовые данные (премиум авто)
│   ├── core/database.py
│   ├── core/auth.py        # JWT, bcrypt
│   ├── models/             # Lead, LeadBehavior, AdminConfig, Admin, BehaviorMetric
│   ├── schemas/
│   ├── routes/
│   ├── Dockerfile
│   └── requirements.txt
└── frontend/
    ├── index.html
    ├── style.css
    ├── main.js
    ├── admin/              # Админ-панель (JWT, CRUD, статистика, heatmap)
    │   ├── index.html
    │   ├── admin.js
    │   └── admin.css
    ├── build.sh             # npm install && npm run build
    ├── vite.config.js
    ├── package.json
    └── dist/                # Собранный фронт (nginx)
```

## 🔨 Сборка Frontend

```bash
cd frontend
./build.sh
# или
npm install && npm run build
```

После сборки `dist/` обновляется, Nginx автоматически отдаёт новую версию.

## 🌱 Тестовые данные

Заполнение БД тестовыми данными (премиум автосервис):

```bash
docker cp backend/seed_data.py backend:/app/seed_data.py
docker exec backend python seed_data.py
```

Добавляет: 5 leads, 5 lead_behaviors, 5 admin_configs (services, budget_ranges и др.).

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

- [x] Backend (FastAPI)
- [x] Frontend (Vite, форма заявки)
- [x] Трекинг поведения пользователей
- [x] Админ-панель с JWT
- [x] CRUD для admin_configs, статистика и heatmap
- [ ] Настройка CI/CD
- [ ] Добавление мониторинга (Prometheus, Grafana)
- [ ] Настройка SSL/TLS сертификатов

## 📄 Лицензия

[Укажите лицензию]

## 👤 Автор

[Ваше имя/команда]

## 🤝 Вклад

Приветствуются Pull Request'ы и Issues!
