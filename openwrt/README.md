# Kristina Edge для OpenWrt

Этот пакет превращает любой роутер на OpenWrt в умный шлюз родительского контроля с поддержкой Kristina AI.

## Возможности

- 🛡️ **DNS-фильтрация** - блокировка вредного контента на уровне DNS
- ⏰ **Временные ограничения** - контроль времени использования интернета
- 👶 **Возрастные профили** - настройки для дошкольников, школьников и подростков
- 🤖 **Kristina AI** - интеграция с ИИ-консультантом для детей
- 📊 **Мониторинг** - отслеживание сетевой активности
- 🔐 **Безопасность** - шифрование и защищенные обновления

## Установка

### Из пакета (рекомендуется)

```bash
# Добавить репозиторий Kristina
echo "src/gz kristina https://packages.detivers.org/openwrt" >> /etc/opkg/customfeeds.conf
opkg update

# Установить пакет
opkg install kristina-edge
```

### Из исходников

```bash
# Скачать исходники OpenWrt
git clone https://github.com/openwrt/openwrt.git
cd openwrt

# Добавить фид Kristina
echo "src-git kristina https://github.com/detivers/openwrt-packages.git" >> feeds.conf
./scripts/feeds update kristina
./scripts/feeds install kristina-edge

# Собрать пакет
make package/kristina-edge/compile
```

## Настройка

### Базовая конфигурация

1. Отредактируйте `/etc/kristina/config.json`:
```json
{
  "kristina": {
    "endpoint": "https://api.kristina.detivers.org",
    "edge_id": "ваш-уникальный-id",
    "api_key": "ваш-api-ключ"
  }
}
```

2. Настройте профили в `/etc/kristina/profiles.json`

3. Перезапустите сервис:
```bash
/etc/init.d/kristina-edge restart
```

### Профили пользователей

Kristina Edge поддерживает 4 встроенных профиля:

- **preschool** (3-6 лет) - 30 мин/день, строгая фильтрация
- **junior** (7-12 лет) - 90 мин/день, умеренная фильтрация  
- **teen** (13-16 лет) - 180 мин/день, мягкая фильтрация
- **family** - без ограничений, базовая защита

### Автоматическое определение устройств

Kristina автоматически определяет тип устройства и назначает соответствующий профиль:

```json
{
  "detection_rules": [
    {"pattern": "iPad|iPhone", "profile": "junior"},
    {"pattern": "Android.*SM-", "profile": "teen"},
    {"pattern": "Nintendo|PlayStation|Xbox", "profile": "junior"}
  ]
}
```

## Использование

### Проверка статуса

```bash
/etc/init.d/kristina-edge status
kristina-edge status
```

### Просмотр логов

```bash
tail -f /var/log/kristina-edge.log
logread | grep kristina
```

### Управление сервисом

```bash
# Запуск
/etc/init.d/kristina-edge start

# Остановка  
/etc/init.d/kristina-edge stop

# Перезапуск
/etc/init.d/kristina-edge restart
```

## Требования

### Минимальные системные требования

- RAM: 32 MB свободной памяти
- Storage: 10 MB свободного места
- OpenWrt: 21.02 или новее

### Зависимости

- `python3` - основной интерпретатор
- `python3-pip` - управление пакетами Python
- `iptables` - фильтрация трафика
- `dnsmasq` - DNS-сервер
- `curl` - HTTP-клиент для API

## Совместимость

### Поддерживаемые роутеры

Kristina Edge работает на любом роутере с OpenWrt, включая:

- TP-Link Archer серии
- Netgear WNR/WNDR серии  
- Linksys WRT серии
- ASUS RT серии
- Xiaomi Mi Router серии
- GL.iNet Travel Router серии

### Провайдеры

Совместимо с любыми интернет-провайдерами. Дополнительная настройка может потребоваться для:
- Провайдеров с принудительным DNS
- Корпоративных сетей с прокси
- Мобильных операторов с NAT

## Безопасность

- Все коммуникации с Kristina API шифруются TLS 1.3
- Локальные настройки защищены правами доступа файловой системы
- Обновления проверяются цифровой подписью
- Логи не содержат персональных данных

## Поддержка

- 📧 Email: support@detivers.org
- 💬 Telegram: @detivers_support  
- 🐛 Issues: https://github.com/detivers/detivers/issues
- 📖 Документация: https://docs.detivers.org

## Лицензия

GPL-3.0-or-later - см. файл [LICENSE](../LICENSE)
