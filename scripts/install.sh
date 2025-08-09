#!/usr/bin/env bash
set -euo pipefail

# Детоверс — установщик для Linux (GPLv3)
# Требования: systemd, bash, python3

if [[ ${EUID:-$(id -u)} -ne 0 ]]; then
  echo "[ERROR] Запустите скрипт с правами root: sudo bash scripts/install.sh" >&2
  exit 1
fi

echo "==> Установка Детоверс Guardian (родительский контроль, агент ОС)"

SYSTEM_USER="detivers"
INSTALL_DIR="/opt/detivers"
CONFIG_DIR="/etc/detivers"
LOG_DIR="/var/log/detivers"
SERVICE_NAME="detivers-guardian"
SERVICE_FILE="/etc/systemd/system/${SERVICE_NAME}.service"

echo "-- Создание системного пользователя (${SYSTEM_USER})"
if ! id -u "${SYSTEM_USER}" >/dev/null 2>&1; then
  useradd --system --create-home --home-dir /home/${SYSTEM_USER} --shell /usr/sbin/nologin ${SYSTEM_USER}
fi

echo "-- Подготовка директорий"
mkdir -p "${INSTALL_DIR}" "${CONFIG_DIR}" "${LOG_DIR}"
chown -R ${SYSTEM_USER}:${SYSTEM_USER} "${INSTALL_DIR}" "${CONFIG_DIR}" "${LOG_DIR}"
chmod 0755 "${INSTALL_DIR}" "${CONFIG_DIR}"
chmod 0750 "${LOG_DIR}"

echo "-- Копирование guardian-агента"
# Если установка запускается из корня репозитория, возьмём файл оттуда
REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC_GUARDIAN_PY="${REPO_ROOT}/apps/guardian/guardian.py"
if [[ ! -f "${SRC_GUARDIAN_PY}" ]]; then
  echo "[ERROR] Не найден ${SRC_GUARDIAN_PY}. Убедитесь, что запускаете из репозитория." >&2
  exit 1
fi
install -m 0755 "${SRC_GUARDIAN_PY}" "${INSTALL_DIR}/guardian.py"
chown ${SYSTEM_USER}:${SYSTEM_USER} "${INSTALL_DIR}/guardian.py"

echo "-- Создание базовой конфигурации"
DEFAULT_CFG="${CONFIG_DIR}/config.yaml"
if [[ ! -f "${DEFAULT_CFG}" ]]; then
  cat > "${DEFAULT_CFG}" <<'YAML'
# Детоверс — базовая конфигурация агента
guardian:
  heartbeat_interval_seconds: 30
  telemetry_log: /var/log/detivers/guardian.log
  enable_traffic_analysis: false
  enable_dns_filtering: false
  enable_time_limits: false
  levels:
    # Пример уровневого доступа (0 — самый строгий)
    - id: 0
      name: preschool
      web_allowlist: []
      app_allowlist: []
    - id: 1
      name: junior
      web_allowlist: []
      app_allowlist: []
YAML
  chown ${SYSTEM_USER}:${SYSTEM_USER} "${DEFAULT_CFG}"
  chmod 0640 "${DEFAULT_CFG}"
fi

echo "-- Установка systemd-службы"
cat > "${SERVICE_FILE}" <<SYSTEMD
[Unit]
Description=Detivers Guardian (Parental Control & AI Traffic Supervisor)
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=${SYSTEM_USER}
Group=${SYSTEM_USER}
ExecStart=/usr/bin/env python3 ${INSTALL_DIR}/guardian.py --config ${CONFIG_DIR}/config.yaml
Restart=always
RestartSec=3
AmbientCapabilities=
NoNewPrivileges=true
ProtectSystem=full
ProtectHome=true
PrivateTmp=true
ReadWritePaths=${LOG_DIR} ${CONFIG_DIR}
StateDirectory=detivers
WorkingDirectory=${INSTALL_DIR}

[Install]
WantedBy=multi-user.target
SYSTEMD

echo "-- Перезагрузка systemd и запуск службы"
systemctl daemon-reload
systemctl enable --now "${SERVICE_NAME}.service"

echo "==> Установка завершена. Статус службы:"
systemctl --no-pager status "${SERVICE_NAME}.service" | cat

echo "\nПодсказки:"
echo "  - Логи: journalctl -u ${SERVICE_NAME} --no-pager | cat"
echo "  - Конфиг: ${DEFAULT_CFG}"
echo "  - Остановить/запустить: systemctl stop/start ${SERVICE_NAME}"



