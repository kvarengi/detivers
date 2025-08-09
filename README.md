<div align="center">

# 🛡️ Детоверс — безопасная AI‑среда для детей

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)
[![Build Status](https://img.shields.io/badge/build-passing-brightgreen)](https://github.com/deteivers/deteivers)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Security](https://img.shields.io/badge/security-first-green)](https://github.com/deteivers/deteivers/blob/main/docs/SafetyPolicy.md)

**Миссия**: дать детям возможность безопасно общаться и творить с ИИ под надёжным контролем родителей и с соблюдением приватности.

![Детоверс Архитектура](https://via.placeholder.com/800x400/4A90E2/FFFFFF?text=Детоверс+Архитектура)

</div>

## ✨ Ключевые особенности

<table>
  <tr>
    <td align="center">
      <img src="https://via.placeholder.com/80x80/FF6B6B/FFFFFF?text=🛡️" width="50"/>
      <br><strong>Безопасность по умолчанию</strong>
      <br>Все запросы/ответы проходят через Safety Gateway и модерацию
    </td>
    <td align="center">
      <img src="https://via.placeholder.com/80x80/4ECDC4/FFFFFF?text=🔒" width="50"/>
      <br><strong>Приватность по дизайну</strong>
      <br>Минимизация данных, псевдонимизация, экспорты/удаление
    </td>
    <td align="center">
      <img src="https://via.placeholder.com/80x80/45B7D1/FFFFFF?text=👶" width="50"/>
      <br><strong>Возрастная уместность</strong>
      <br>Уровни доступа и политики по возрастным группам
    </td>
  </tr>
  <tr>
    <td align="center">
      <img src="https://via.placeholder.com/80x80/F7DC6F/FFFFFF?text=👨‍👩‍👧‍👦" width="50"/>
      <br><strong>Родительский контроль</strong>
      <br>Прозрачные настройки, отчёты, granular consent
    </td>
    <td align="center">
      <img src="https://via.placeholder.com/80x80/BB8FCE/FFFFFF?text=🎨" width="50"/>
      <br><strong>Творчество детей</strong>
      <br>Инструменты для создания «миров» и совместной игры
    </td>
    <td align="center">
      <img src="https://via.placeholder.com/80x80/85C1E9/FFFFFF?text=🌍" width="50"/>
      <br><strong>Глобальная совместимость</strong>
      <br>Адаптация к местному законодательству (COPPA, GDPR-K, РФ)
    </td>
  </tr>
</table>

## 🏗️ Архитектура системы

```mermaid
graph TB
    subgraph "🖥️ Клиентский уровень"
        WEB[📱 Web App<br/>Next.js/React]
        MOB[📱 Mobile App<br/>Expo/React Native]
        BOT[🤖 Telegram Bot<br/>Управление и уведомления]
    end
    
    subgraph "🛡️ Безопасность и контроль"
        GUARD[👮‍♂️ OS Guardian<br/>Системный агент]
        GATE[🚪 Safety Gateway<br/>AI фильтрация]
        MOD[🔍 Moderation<br/>Контент модерация]
    end
    
    subgraph "⚙️ Основные сервисы"
        API[🔌 API Service<br/>NestJS/FastAPI]
        AUTH[🔐 AuthZ Service<br/>RBAC/ABAC]
        RT[⚡ Realtime<br/>WebSocket/SFU]
    end
    
    subgraph "💾 Хранение данных"
        PG[(🐘 PostgreSQL<br/>Основные данные)]
        REDIS[(⚡ Redis<br/>Кэш/Сессии)]
        S3[(📦 S3 Storage<br/>Медиа контент)]
    end
    
    WEB --> API
    MOB --> API
    BOT --> API
    API --> AUTH
    API --> GATE
    API --> MOD
    API --> RT
    GUARD --> API
    API --> PG
    API --> REDIS
    API --> S3
```

<details>
<summary>📁 Структура монорепозитория</summary>

```
Детоверс/
├── 📱 apps/
│   ├── web/                 # Веб‑клиент (Next.js/React)
│   ├── mobile/              # Мобильные приложения (Expo)
│   └── guardian/            # OS‑агент (systemd), уровневый контроль
├── 🔧 services/
│   ├── api/                 # Backend API (Auth, Worlds, Profiles)
│   ├── safety-gateway/      # AI фильтрация и безопасность
│   ├── moderation/          # Модерация контента
│   ├── authz/               # Авторизация и разрешения
│   ├── realtime/            # WebSocket для совместной работы
│   └── telegram-bot/        # Telegram бот для управления
├── 📚 docs/                 # Документация и спецификации
├── 🏗️ infra/               # Инфраструктура (Terraform, Docker)
└── 🔧 scripts/              # Установочные и утилитарные скрипты
```
</details>

См. ключевые документы в `docs/`:
- `PRD.md` — продуктовые требования и сценарии
- `Architecture.md` — целевая архитектура
- `SafetyPolicy.md` — политика безопасности/модерации
- `PermissionTokens.md` — модель разрешающих токенов/доступов
- `DataModel.md` — модель данных
- `ThreatModel.md` — модель угроз

## 🚀 Быстрый старт

### 📋 Предварительные требования

<table>
  <tr>
    <td>🐧 <strong>ОС</strong></td>
    <td>Linux (Ubuntu 20.04+, CentOS 8+)</td>
  </tr>
  <tr>
    <td>🐍 <strong>Python</strong></td>
    <td>3.9+</td>
  </tr>
  <tr>
    <td>⚙️ <strong>Системные</strong></td>
    <td>systemd, bash, curl</td>
  </tr>
  <tr>
    <td>🔐 <strong>Права</strong></td>
    <td>sudo доступ для установки</td>
  </tr>
</table>

### ⚡ Автоматическая установка

```bash
# Скачивание и установка одной командой
curl -fsSL https://raw.githubusercontent.com/deteivers/deteivers/main/scripts/install.sh | sudo bash

# Или клонирование репозитория
git clone https://github.com/deteivers/deteivers.git
cd deteivers
sudo bash scripts/install.sh
```

### ✅ Проверка установки

```bash
# Статус службы
sudo systemctl status detivers-guardian

# Просмотр логов
sudo journalctl -u detivers-guardian --no-pager | cat

# Конфигурация
sudo cat /etc/detivers/config.yaml
```

### 🔧 Настройка уровней контроля

```yaml
# /etc/detivers/config.yaml
guardian:
  enable_traffic_analysis: true
  enable_dns_filtering: true
  enable_time_limits: true
  age_profiles:
    preschool:    # 3-6 лет
      allowed_hours: "09:00-18:00"
      max_session_minutes: 30
      content_filter_level: "strict"
    junior:       # 7-12 лет
      allowed_hours: "07:00-20:00"
      max_session_minutes: 60
      content_filter_level: "moderate"
    teen:         # 13-16 лет
      allowed_hours: "06:00-22:00"
      max_session_minutes: 120
      content_filter_level: "standard"
```

## 🤝 Участие в разработке

Мы приветствуем вклад сообщества! Проект следует принципам открытого исходного кода с элементами устойчивой бизнес-модели.

### 💡 Как принять участие

<table>
  <tr>
    <td align="center">
      <img src="https://via.placeholder.com/60x60/FF6B6B/FFFFFF?text=🐛" width="40"/>
      <br><strong>Сообщить о баге</strong>
      <br><a href="https://github.com/deteivers/deteivers/issues">Issues</a>
    </td>
    <td align="center">
      <img src="https://via.placeholder.com/60x60/4ECDC4/FFFFFF?text=💡" width="40"/>
      <br><strong>Предложить идею</strong>
      <br><a href="https://github.com/deteivers/deteivers/discussions">Discussions</a>
    </td>
    <td align="center">
      <img src="https://via.placeholder.com/60x60/45B7D1/FFFFFF?text=🔧" width="40"/>
      <br><strong>Внести код</strong>
      <br><a href="https://github.com/deteivers/deteivers/pulls">Pull Requests</a>
    </td>
    <td align="center">
      <img src="https://via.placeholder.com/60x60/F7DC6F/FFFFFF?text=📖" width="40"/>
      <br><strong>Улучшить документацию</strong>
      <br><a href="https://github.com/deteivers/deteivers/tree/main/docs">Docs</a>
    </td>
  </tr>
</table>

### 💰 Модель финансирования

- 🆓 **Открытый исходный код**: GPL-3.0, свободное использование
- 💎 **Премиум поддержка**: $336/мес для коммерческого использования  
- 🎯 **Целевые донаты**: поддержка конкретных фич через GitHub Sponsors

## 📞 Поддержка и сообщество

<div align="center">

[![Telegram](https://img.shields.io/badge/Telegram-Community-blue?style=for-the-badge&logo=telegram)](https://t.me/deteivers_community)
[![Discord](https://img.shields.io/badge/Discord-Developers-7289da?style=for-the-badge&logo=discord)](https://discord.gg/deteivers)
[![Email](https://img.shields.io/badge/Email-Support-red?style=for-the-badge&logo=gmail)](mailto:support@deteivers.org)

</div>

## 📄 Лицензия

<div align="center">

**GPL-3.0-or-later** — см. файл [LICENSE](LICENSE)

*Детоверс создан с ❤️ для безопасного будущего наших детей*

---

<sub>© 2024 Детоверс. Безопасная AI-среда для детей под контролем родителей.</sub>

</div>

## 🛣️ Дорожная карта развития

```mermaid
gantt
    title Roadmap Детоверс 2024-2025
    dateFormat  YYYY-MM-DD
    section Фундамент
    Документация и архитектура    :done, doc, 2024-01-01, 2024-02-15
    Базовая инфраструктура       :done, infra, 2024-02-01, 2024-03-01
    OS Guardian v1               :active, guard1, 2024-02-15, 2024-04-01
    
    section Безопасность  
    Safety Gateway MVP           :active, safety1, 2024-03-01, 2024-05-01
    Модерация контента          :mod1, 2024-04-01, 2024-06-01
    Уровневый контроль          :levels, 2024-05-01, 2024-07-01
    
    section Продукт
    Web приложение MVP          :web1, 2024-06-01, 2024-08-01
    Telegram бот               :bot1, 2024-07-01, 2024-08-15
    Mobile приложение          :mobile1, 2024-08-01, 2024-10-01
    
    section Масштабирование
    Публичный релиз            :release, 2024-10-01, 2024-11-01
    Внешние интеграции         :integr, 2024-11-01, 2025-01-01
```

<details>
<summary>📅 Детальный план по версиям</summary>

### 🔥 M0: Фундамент (Q1 2024) ✅
- [x] Архитектурная документация
- [x] Модель угроз и безопасности  
- [x] Базовый OS Guardian
- [x] Установочные скрипты

### 🚀 M1: MVP безопасности (Q2 2024)
- [ ] Safety Gateway с базовой фильтрацией
- [ ] Система авторизации и ролей
- [ ] Web интерфейс для родителей
- [ ] Telegram бот для управления

### 🎮 M2: Детский интерфейс (Q3 2024)
- [ ] Безопасный чат с ИИ
- [ ] Билдер простых "миров"
- [ ] Модерация UGC контента
- [ ] Мобильное приложение

### 🌟 M3: Совместная работа (Q4 2024)
- [ ] Realtime взаимодействие
- [ ] Шаринг миров между детьми
- [ ] Продвинутая аналитика для родителей
- [ ] Интеграция с образовательными платформами

</details>


