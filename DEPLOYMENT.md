# Деплой AI Audio Coach через Docker

## Требования

- Docker
- Docker Compose
- Минимум 512MB RAM
- 2GB свободного места на диске

## Инструкция по запуску

### 1. Установка Docker (если не установлен)

#### На Ubuntu/Debian:
```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo systemctl enable docker
sudo systemctl start docker
```

#### На macOS:
Скачайте Docker Desktop с https://www.docker.com/products/docker-desktop

### 2. Подготовка проекта

```bash
# Убедитесь что файл .env существует
cat .env
```

Файл .env должен содержать:
```
TELEGRAM_BOT_TOKEN=ваш_токен_бота
OPENAI_API_KEY=ваш_openai_ключ
OPENAI_MODEL=gpt-4o
```

### 3. Сборка Docker образа

```bash
docker-compose build
```

### 4. Индексация консультаций (один раз)

```bash
docker-compose run --rm ai-audio-coach python3 setup.py
```

### 5. Запуск бота

```bash
# Запуск в фоне
docker-compose up -d

# Просмотр логов
docker-compose logs -f

# Просмотр только последних 100 строк
docker-compose logs --tail=100 -f
```

### 6. Управление ботом

```bash
# Остановка бота
docker-compose stop

# Запуск бота
docker-compose start

# Перезапуск бота
docker-compose restart

# Остановка и удаление контейнера
docker-compose down

# Остановка с удалением volumes (ВНИМАНИЕ: удалит ChromaDB)
docker-compose down -v
```

### 7. Обновление кода

```bash
# Остановите контейнер
docker-compose down

# Обновите код (git pull или скопируйте файлы)
git pull

# Пересоберите образ
docker-compose build

# Запустите заново
docker-compose up -d
```

### 8. Добавление новых консультаций

```bash
# 1. Добавьте аудио в data/audio/
# 2. Обновите data/consultations.json
# 3. Переиндексируйте
docker-compose run --rm ai-audio-coach python3 setup.py

# 4. Перезапустите бота
docker-compose restart
```

## Деплой на VPS сервер

### Способ 1: Через Git

```bash
# На сервере
git clone https://github.com/ваш-репозиторий/ai-audio-coach.git
cd ai-audio-coach

# Создайте .env файл
nano .env
# Добавьте ваши ключи

# Запустите
docker-compose build
docker-compose run --rm ai-audio-coach python3 setup.py
docker-compose up -d
```

### Способ 2: Через SCP

```bash
# На локальной машине
scp -r /Users/vymoiseenkov/Desktop/ai-audio-coach user@server-ip:/home/user/

# На сервере
ssh user@server-ip
cd ai-audio-coach
docker-compose build
docker-compose run --rm ai-audio-coach python3 setup.py
docker-compose up -d
```

## Автозапуск при перезагрузке сервера

Docker Compose с параметром `restart: unless-stopped` автоматически запустит бота после перезагрузки сервера.

Дополнительно можно настроить Docker автозапуск:
```bash
sudo systemctl enable docker
```

## Мониторинг

```bash
# Статус контейнера
docker-compose ps

# Использование ресурсов
docker stats

# Логи с фильтрацией
docker-compose logs | grep "Бот запущен"
docker-compose logs | grep "ERROR"
```

## Резервное копирование

Важно регулярно создавать бэкапы:

```bash
# Бэкап векторной БД и аудио
tar -czf backup-$(date +%Y%m%d).tar.gz data/

# Восстановление
tar -xzf backup-20241005.tar.gz
```

## Troubleshooting

### Бот не запускается
```bash
docker-compose logs --tail=50
```

### Переиндексация не работает
```bash
docker-compose run --rm ai-audio-coach python3 setup.py
```

### Очистка всего и запуск с нуля
```bash
docker-compose down -v
rm -rf data/chroma_db/
docker-compose build --no-cache
docker-compose run --rm ai-audio-coach python3 setup.py
docker-compose up -d
```

## Оптимизация для production

1. Используйте .env для всех секретов
2. Настройте log rotation (уже включен в docker-compose.yml)
3. Мониторьте использование диска для data/chroma_db/
4. Регулярно делайте бэкапы
5. Используйте reverse proxy (nginx) если планируете добавить web интерфейс

