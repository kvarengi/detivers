#!/usr/bin/env python3
"""
Детоверс OS Guardian - Продвинутый системный агент родительского контроля
Версия 2.0 с эллиптическим распределением риска и адаптацией к законодательству
"""

import argparse
import json
import logging
import signal
import sys
import time
import subprocess
import threading
import psutil
import socket
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Set
from dataclasses import dataclass, asdict

try:
    import yaml  # type: ignore
except Exception:  # pragma: no cover
    yaml = None

# Импортируем наши модули контроля
try:
    from control_engine import AdaptiveControlEngine, ChildProfile, ActivityRequest, AgeGroup
    from legal_compliance import LegalComplianceRegistry, AutoComplianceEngine
except ImportError:
    # Если модули не найдены, создаем заглушки
    logging.warning("Модули контроля не найдены, используем базовую функциональность")
    AdaptiveControlEngine = None
    LegalComplianceRegistry = None


@dataclass
class SystemMetrics:
    """Системные метрики для мониторинга"""
    timestamp: datetime
    cpu_usage: float
    memory_usage: float
    network_connections: int
    active_processes: List[str]
    screen_time_today: int
    current_session_time: int
    
    
@dataclass  
class SecurityEvent:
    """Событие безопасности"""
    timestamp: datetime
    event_type: str
    severity: str
    description: str
    child_profile: str
    action_taken: str
    needs_parent_attention: bool = False


class ProcessMonitor:
    """Монитор процессов для отслеживания активности детей"""
    
    def __init__(self, logger: logging.Logger):
        self.logger = logger
        self.monitored_processes: Set[str] = set()
        self.blocked_processes: Set[str] = set()
        self.time_limits: Dict[str, int] = {}  # процесс -> лимит в минутах
        self.usage_tracking: Dict[str, timedelta] = {}
        
    def add_monitored_process(self, process_name: str, time_limit: int = None):
        """Добавляет процесс в мониторинг"""
        self.monitored_processes.add(process_name)
        if time_limit:
            self.time_limits[process_name] = time_limit
        self.logger.info(f"Добавлен в мониторинг: {process_name}")
        
    def check_running_processes(self) -> List[str]:
        """Проверяет запущенные контролируемые процессы"""
        running = []
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                proc_name = proc.info['name']
                if proc_name in self.monitored_processes:
                    running.append(proc_name)
                    
                # Проверяем заблокированные процессы
                if proc_name in self.blocked_processes:
                    self.logger.warning(f"Обнаружен заблокированный процесс: {proc_name}")
                    proc.terminate()
                    
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
                
        return running
    
    def block_process(self, process_name: str):
        """Блокирует процесс"""
        self.blocked_processes.add(process_name)
        self.logger.info(f"Процесс заблокирован: {process_name}")
        
        # Завершаем если уже запущен
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                if proc.info['name'] == process_name:
                    proc.terminate()
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue


class NetworkMonitor:
    """Монитор сетевой активности"""
    
    def __init__(self, logger: logging.Logger):
        self.logger = logger
        self.blocked_domains: Set[str] = set()
        self.allowed_domains: Set[str] = set()
        self.connection_log: List[Dict] = []
        
    def get_network_connections(self) -> List[Dict]:
        """Получает активные сетевые соединения"""
        connections = []
        for conn in psutil.net_connections(kind='inet'):
            if conn.raddr:  # Только внешние соединения
                connections.append({
                    'local_addr': f"{conn.laddr.ip}:{conn.laddr.port}",
                    'remote_addr': f"{conn.raddr.ip}:{conn.raddr.port}",
                    'status': conn.status,
                    'pid': conn.pid
                })
        return connections
    
    def check_domain_allowed(self, domain: str) -> bool:
        """Проверяет разрешен ли домен"""
        if self.allowed_domains and domain not in self.allowed_domains:
            return False
        if domain in self.blocked_domains:
            return False
        return True
    
    def add_blocked_domain(self, domain: str):
        """Добавляет домен в черный список"""
        self.blocked_domains.add(domain)
        self.logger.info(f"Домен заблокирован: {domain}")
        
    def add_allowed_domain(self, domain: str):
        """Добавляет домен в белый список"""
        self.allowed_domains.add(domain)
        self.logger.info(f"Домен разрешен: {domain}")


class AdvancedGuardian:
    """Продвинутый Guardian с системой контроля на основе ИИ"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Инициализируем компоненты
        self.process_monitor = ProcessMonitor(self.logger)
        self.network_monitor = NetworkMonitor(self.logger)
        self.security_events: List[SecurityEvent] = []
        
        # Система контроля
        self.control_engine = None
        self.legal_registry = None
        
        if AdaptiveControlEngine and LegalComplianceRegistry:
            self.control_engine = AdaptiveControlEngine()
            self.legal_registry = LegalComplianceRegistry()
        
        # Профили детей
        self.child_profiles: Dict[str, ChildProfile] = {}
        self.current_active_child: Optional[str] = None
        
        # Метрики
        self.metrics_history: List[SystemMetrics] = []
        self.session_start_time = datetime.now()
        
        self._setup_monitoring()
        
    def _setup_monitoring(self):
        """Настраивает мониторинг на основе конфигурации"""
        guardian_cfg = self.config.get('guardian', {})
        
        # Настраиваем мониторинг процессов
        monitored_apps = guardian_cfg.get('monitored_applications', [])
        for app in monitored_apps:
            self.process_monitor.add_monitored_process(
                app['name'], 
                app.get('time_limit_minutes')
            )
            
        # Настраиваем сетевые ограничения
        blocked_domains = guardian_cfg.get('blocked_domains', [])
        for domain in blocked_domains:
            self.network_monitor.add_blocked_domain(domain)
            
        allowed_domains = guardian_cfg.get('allowed_domains', [])
        for domain in allowed_domains:
            self.network_monitor.add_allowed_domain(domain)
            
        # Загружаем профили детей
        children = guardian_cfg.get('children', [])
        for child_data in children:
            profile = ChildProfile(
                name=child_data['name'],
                age=child_data['age'],
                age_group=AgeGroup(child_data.get('age_group', 'junior')),
                jurisdiction=child_data.get('jurisdiction', 'RU'),
                locale=child_data.get('locale', 'ru_RU'),
                custom_restrictions=child_data.get('restrictions', {})
            )
            self.child_profiles[child_data['name']] = profile
            
        self.logger.info(f"Настроен мониторинг для {len(self.child_profiles)} детей")
    
    def collect_system_metrics(self) -> SystemMetrics:
        """Собирает системные метрики"""
        # Базовые системные метрики
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        
        # Сетевые соединения
        connections = self.network_monitor.get_network_connections()
        
        # Активные процессы
        running_processes = self.process_monitor.check_running_processes()
        
        # Экранное время
        current_session = int((datetime.now() - self.session_start_time).total_seconds() / 60)
        
        metrics = SystemMetrics(
            timestamp=datetime.now(),
            cpu_usage=cpu_percent,
            memory_usage=memory.percent,
            network_connections=len(connections),
            active_processes=running_processes,
            screen_time_today=self._get_daily_screen_time(),
            current_session_time=current_session
        )
        
        self.metrics_history.append(metrics)
        
        # Ограничиваем историю последними 1000 записями
        if len(self.metrics_history) > 1000:
            self.metrics_history = self.metrics_history[-1000:]
            
        return metrics
    
    def _get_daily_screen_time(self) -> int:
        """Вычисляет общее экранное время за день"""
        today = datetime.now().date()
        total_minutes = 0
        
        for metrics in self.metrics_history:
            if metrics.timestamp.date() == today:
                total_minutes += 1  # Каждая запись = 1 минута (при интервале 60 сек)
                
        return total_minutes
    
    def evaluate_activity_request(self, child_name: str, activity_type: str, 
                                 metadata: Dict = None) -> bool:
        """Оценивает запрос на активность"""
        if not self.control_engine or child_name not in self.child_profiles:
            # Fallback на простую логику
            return self._simple_activity_check(child_name, activity_type)
            
        child_profile = self.child_profiles[child_name]
        
        # Создаем запрос активности
        request = ActivityRequest(
            content_type=activity_type,
            ai_interaction=metadata.get('ai_interaction', False) if metadata else False,
            social_features=metadata.get('social_features', False) if metadata else False,
            external_links=metadata.get('external_links', False) if metadata else False,
            creative_tools=metadata.get('creative_tools', False) if metadata else False,
            timestamp=datetime.now(),
            estimated_duration=metadata.get('duration', 30) if metadata else 30,
            metadata=metadata
        )
        
        # Получаем решение от системы контроля
        decision = self.control_engine.evaluate_request(child_profile, request)
        
        # Логируем событие безопасности
        if not decision.allowed:
            event = SecurityEvent(
                timestamp=datetime.now(),
                event_type="activity_blocked",
                severity=decision.risk_level.value,
                description=f"Заблокирована активность '{activity_type}' для {child_name}",
                child_profile=child_name,
                action_taken="access_denied",
                needs_parent_attention=decision.risk_level.value in ['high', 'critical']
            )
            self.security_events.append(event)
            
            # Уведомляем родителей если критично
            if event.needs_parent_attention:
                self._notify_parents(event)
                
        return decision.allowed
    
    def _simple_activity_check(self, child_name: str, activity_type: str) -> bool:
        """Простая проверка активности без ИИ"""
        current_hour = datetime.now().hour
        
        # Базовые временные ограничения
        if current_hour < 7 or current_hour > 21:
            return False
            
        # Проверяем экранное время
        daily_time = self._get_daily_screen_time()
        if daily_time > 120:  # 2 часа лимит
            return False
            
        return True
    
    def _notify_parents(self, event: SecurityEvent):
        """Уведомляет родителей о важных событиях"""
        self.logger.warning(f"ВНИМАНИЕ РОДИТЕЛЕЙ: {event.description}")
        
        # В реальной реализации здесь была бы отправка уведомлений:
        # - Telegram бот
        # - Push уведомления в мобильное приложение
        # - Email уведомления
        # - SMS в критических случаях
        
    def generate_daily_report(self) -> Dict:
        """Генерирует ежедневный отчет"""
        today = datetime.now().date()
        
        # Фильтруем события за сегодня
        today_events = [
            event for event in self.security_events 
            if event.timestamp.date() == today
        ]
        
        # Группируем по детям
        events_by_child = {}
        for event in today_events:
            child = event.child_profile
            if child not in events_by_child:
                events_by_child[child] = []
            events_by_child[child].append(event)
        
        report = {
            'date': today.isoformat(),
            'total_events': len(today_events),
            'children_activity': {},
            'system_metrics': {
                'avg_cpu_usage': 0,
                'avg_memory_usage': 0,
                'total_network_connections': 0
            },
            'recommendations': []
        }
        
        # Анализ по детям
        for child_name, profile in self.child_profiles.items():
            child_events = events_by_child.get(child_name, [])
            
            report['children_activity'][child_name] = {
                'age': profile.age,
                'total_events': len(child_events),
                'blocked_activities': len([e for e in child_events if e.event_type == 'activity_blocked']),
                'screen_time_minutes': self._get_daily_screen_time(),  # Упрощенно для примера
                'risk_level': 'low'  # Упрощенно
            }
        
        # Системные метрики за день
        today_metrics = [m for m in self.metrics_history if m.timestamp.date() == today]
        if today_metrics:
            report['system_metrics']['avg_cpu_usage'] = sum(m.cpu_usage for m in today_metrics) / len(today_metrics)
            report['system_metrics']['avg_memory_usage'] = sum(m.memory_usage for m in today_metrics) / len(today_metrics)
            
        # Рекомендации
        if len(today_events) > 10:
            report['recommendations'].append("Рассмотрите ужесточение ограничений")
        if report['system_metrics']['avg_cpu_usage'] > 80:
            report['recommendations'].append("Высокая нагрузка на систему")
            
        return report
    
    def run_monitoring_cycle(self):
        """Выполняет один цикл мониторинга"""
        try:
            # Собираем метрики
            metrics = self.collect_system_metrics()
            
            # Проверяем процессы
            running_processes = self.process_monitor.check_running_processes()
            
            # Проверяем сетевые соединения
            connections = self.network_monitor.get_network_connections()
            
            # Логируем состояние
            self.logger.info(
                f"Метрики: CPU={metrics.cpu_usage:.1f}%, "
                f"RAM={metrics.memory_usage:.1f}%, "
                f"Процессы={len(running_processes)}, "
                f"Соединения={len(connections)}"
            )
            
            # Проверяем лимиты времени
            for child_name, profile in self.child_profiles.items():
                daily_time = self._get_daily_screen_time()
                if daily_time > 180:  # 3 часа
                    self.logger.warning(f"Превышен дневной лимит времени для {child_name}: {daily_time} мин")
                    
        except Exception as e:
            self.logger.error(f"Ошибка в цикле мониторинга: {e}")
    
    def get_status_summary(self) -> Dict:
        """Возвращает сводку статуса системы"""
        return {
            'timestamp': datetime.now().isoformat(),
            'active_children': len(self.child_profiles),
            'current_active_child': self.current_active_child,
            'total_security_events': len(self.security_events),
            'system_uptime_minutes': int((datetime.now() - self.session_start_time).total_seconds() / 60),
            'monitored_processes': len(self.process_monitor.monitored_processes),
            'blocked_domains': len(self.network_monitor.blocked_domains),
            'control_engine_active': self.control_engine is not None,
            'legal_compliance_active': self.legal_registry is not None
        }


def load_config(config_path: Path) -> dict:
    if not config_path.exists():
        return {}
    if yaml is not None and config_path.suffix in {".yml", ".yaml"}:
        return yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    # Fallback: try JSON
    try:
        return json.loads(config_path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def setup_logger(log_path: Path) -> logging.Logger:
    logger = logging.getLogger("detivers.guardian")
    logger.setLevel(logging.INFO)
    handler = logging.FileHandler(log_path, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    logger.addHandler(handler)
    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    logger.addHandler(console)
    return logger


class GracefulShutdown:
    def __init__(self):
        self._stopped = False
        signal.signal(signal.SIGTERM, self._stop)
        signal.signal(signal.SIGINT, self._stop)

    def _stop(self, *_):
        self._stopped = True

    @property
    def stopped(self) -> bool:
        return self._stopped


def main() -> int:
    parser = argparse.ArgumentParser(description="Detivers Guardian Agent v2.0")
    parser.add_argument("--config", type=str, default="/etc/detivers/config.yaml")
    parser.add_argument("--status", action="store_true", help="Показать статус системы")
    parser.add_argument("--report", action="store_true", help="Создать ежедневный отчет")
    args = parser.parse_args()

    config_path = Path(args.config)
    cfg = load_config(config_path)
    guardian_cfg = cfg.get("guardian", {})

    log_path = Path(guardian_cfg.get("telemetry_log", "/var/log/detivers/guardian.log"))
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logger = setup_logger(log_path)

    # Создаем продвинутый Guardian
    try:
        guardian = AdvancedGuardian(cfg)
        logger.info("Продвинутый Guardian инициализирован успешно")
    except Exception as e:
        logger.error(f"Ошибка инициализации Guardian: {e}")
        return 1

    # Обработка специальных команд
    if args.status:
        status = guardian.get_status_summary()
        print(json.dumps(status, indent=2, ensure_ascii=False))
        return 0
        
    if args.report:
        report = guardian.generate_daily_report()
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    # Основные настройки
    interval = int(guardian_cfg.get("heartbeat_interval_seconds", 60))
    enable_advanced = bool(guardian_cfg.get("enable_advanced_monitoring", True))
    
    shutdown = GracefulShutdown()

    logger.info("🛡️ Детоверс Guardian v2.0 запущен")
    logger.info(f"Конфигурация: {config_path}")
    logger.info(f"Интервал мониторинга: {interval}с")
    logger.info(f"Продвинутый мониторинг: {'включен' if enable_advanced else 'отключен'}")
    logger.info(f"Система контроля: {'активна' if guardian.control_engine else 'базовая'}")
    
    # Основной цикл мониторинга
    cycle_count = 0
    last_report_time = datetime.now()
    
    while not shutdown.stopped:
        try:
            cycle_count += 1
            
            if enable_advanced:
                # Продвинутый мониторинг
                guardian.run_monitoring_cycle()
            else:
                # Базовый heartbeat
                logger.info(f"heartbeat #{cycle_count}")
            
            # Создаем ежедневный отчет раз в сутки
            now = datetime.now()
            if (now - last_report_time).days >= 1:
                try:
                    report = guardian.generate_daily_report()
                    report_file = Path("/var/log/detivers/daily_reports") / f"report_{now.date()}.json"
                    report_file.parent.mkdir(parents=True, exist_ok=True)
                    report_file.write_text(json.dumps(report, indent=2, ensure_ascii=False))
                    logger.info(f"Ежедневный отчет создан: {report_file}")
                    last_report_time = now
                except Exception as e:
                    logger.error(f"Ошибка создания отчета: {e}")
            
            # Пауза до следующего цикла
            time.sleep(interval)
            
        except KeyboardInterrupt:
            logger.info("Получен сигнал прерывания")
            break
        except Exception as e:
            logger.error(f"Ошибка в основном цикле: {e}")
            time.sleep(interval)

    logger.info("🛡️ Детоверс Guardian останавливается...")
    
    # Создаем финальный отчет
    try:
        final_status = guardian.get_status_summary()
        logger.info(f"Финальный статус: {json.dumps(final_status, ensure_ascii=False)}")
    except Exception as e:
        logger.error(f"Ошибка создания финального статуса: {e}")
    
    logger.info("Guardian остановлен")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())



