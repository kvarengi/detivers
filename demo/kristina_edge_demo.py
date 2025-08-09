#!/usr/bin/env python3
"""
Kristina Edge Demo - локальная симуляция роутера
Работает на macOS/Linux для демонстрации функций без реального роутера
"""

import json
import time
import subprocess
import logging
from datetime import datetime
from pathlib import Path

class KristinaEdgeDemo:
    def __init__(self):
        self.demo_dir = Path(__file__).parent
        self.config_file = self.demo_dir / "demo_config.json"
        self.profiles_file = self.demo_dir / "demo_profiles.json"
        self.logger = self._setup_logging()
        
        # Create demo configs if they don't exist
        self._create_demo_configs()
        
        # Load configs
        self.config = self._load_json(self.config_file)
        self.profiles = self._load_json(self.profiles_file)
        
    def _setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        return logging.getLogger('kristina-edge-demo')
    
    def _load_json(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Failed to load {file_path}: {e}")
            return {}
    
    def _create_demo_configs(self):
        # Demo config
        demo_config = {
            "version": "0.1.0-demo",
            "kristina": {
                "endpoint": "https://api.kristina.detivers.org",
                "edge_id": "demo-edge-001",
                "api_key": "demo-key-12345",
                "heartbeat_interval": 30
            },
            "dns": {
                "enabled": True,
                "demo_mode": True,
                "blocked_domains": [
                    "malware.example.com",
                    "phishing.example.com", 
                    "adult.example.com"
                ]
            },
            "monitoring": {
                "network_scan_interval": 10,
                "log_connections": True
            }
        }
        
        # Demo profiles
        demo_profiles = {
            "current_profile": "family",
            "profiles": {
                "preschool": {
                    "name": "Дошкольники (3-6 лет)",
                    "daily_minutes": 30,
                    "session_minutes": 15,
                    "blocked_sites": ["youtube.com", "tiktok.com", "instagram.com"],
                    "allowed_hours": {"start": "09:00", "end": "18:00"}
                },
                "junior": {
                    "name": "Младшие школьники (7-12 лет)", 
                    "daily_minutes": 90,
                    "session_minutes": 45,
                    "blocked_sites": ["adult.example.com"],
                    "allowed_hours": {"start": "07:00", "end": "20:00"}
                },
                "family": {
                    "name": "Семейный профиль",
                    "daily_minutes": 0,
                    "session_minutes": 0,
                    "blocked_sites": ["malware.example.com", "phishing.example.com"],
                    "allowed_hours": {"start": "00:00", "end": "23:59"}
                }
            }
        }
        
        # Write configs
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(demo_config, f, indent=2, ensure_ascii=False)
            
        with open(self.profiles_file, 'w', encoding='utf-8') as f:
            json.dump(demo_profiles, f, indent=2, ensure_ascii=False)
    
    def scan_network_devices(self):
        """Сканирует локальную сеть для поиска устройств"""
        self.logger.info("🔍 Сканирование локальной сети...")
        
        try:
            # Get network info
            result = subprocess.run(['ifconfig'], capture_output=True, text=True)
            if result.returncode == 0:
                # Extract network interfaces
                interfaces = []
                for line in result.stdout.split('\n'):
                    if line.startswith('en') or line.startswith('eth'):
                        interfaces.append(line.split(':')[0])
                
                self.logger.info(f"📱 Найдены сетевые интерфейсы: {interfaces}")
                
            # Simulate device detection
            detected_devices = [
                {"ip": "10.129.0.100", "mac": "aa:bb:cc:dd:ee:01", "type": "iPhone", "profile": "junior"},
                {"ip": "10.129.0.101", "mac": "aa:bb:cc:dd:ee:02", "type": "iPad", "profile": "preschool"},
                {"ip": "10.129.0.102", "mac": "aa:bb:cc:dd:ee:03", "type": "MacBook", "profile": "family"},
            ]
            
            for device in detected_devices:
                profile_name = device['profile']
                profile = self.profiles['profiles'][profile_name]
                self.logger.info(f"📱 Устройство: {device['type']} ({device['ip']}) → Профиль: {profile['name']}")
                
        except Exception as e:
            self.logger.error(f"Ошибка сканирования: {e}")
    
    def check_dns_filtering(self):
        """Демонстрирует DNS-фильтрацию"""
        self.logger.info("🛡️  Проверка DNS-фильтрации...")
        
        current_profile = self.profiles.get('current_profile', 'family')
        profile = self.profiles['profiles'][current_profile]
        blocked_sites = profile.get('blocked_sites', [])
        
        self.logger.info(f"👥 Текущий профиль: {profile['name']}")
        
        # Test DNS resolution for blocked sites
        test_domains = ["youtube.com", "malware.example.com", "educational.com"]
        
        for domain in test_domains:
            if domain in blocked_sites:
                self.logger.warning(f"🚫 ЗАБЛОКИРОВАН: {domain}")
            else:
                self.logger.info(f"✅ РАЗРЕШЕН: {domain}")
    
    def check_time_limits(self):
        """Проверяет временные ограничения"""
        self.logger.info("⏰ Проверка временных ограничений...")
        
        current_time = datetime.now()
        current_profile = self.profiles.get('current_profile', 'family')
        profile = self.profiles['profiles'][current_profile]
        
        allowed_hours = profile.get('allowed_hours', {})
        daily_limit = profile.get('daily_minutes', 0)
        session_limit = profile.get('session_minutes', 0)
        
        self.logger.info(f"🕐 Текущее время: {current_time.strftime('%H:%M')}")
        self.logger.info(f"⏳ Разрешенные часы: {allowed_hours.get('start')} - {allowed_hours.get('end')}")
        
        if daily_limit > 0:
            # Simulate daily usage (random for demo)
            import random
            used_minutes = random.randint(0, daily_limit + 30)
            remaining = max(0, daily_limit - used_minutes)
            
            self.logger.info(f"📊 Использовано сегодня: {used_minutes}/{daily_limit} мин")
            self.logger.info(f"⏱️  Осталось: {remaining} мин")
            
            if remaining == 0:
                self.logger.warning("🚫 ЛИМИТ ИСЧЕРПАН! Доступ ограничен")
        else:
            self.logger.info("♾️  Без ограничений по времени")
    
    def simulate_kristina_ai_chat(self):
        """Симулирует взаимодействие с Kristina AI"""
        self.logger.info("🤖 Подключение к Kristina AI...")
        
        # Simulate API call
        time.sleep(1)
        
        messages = [
            "Привет! Я Кристина, твоя цифровая помощница 💙",
            "Сегодня отличный день для изучения чего-то нового!",
            "Помни: безопасность в интернете очень важна 🛡️",
            "Если нужна помощь, я всегда рядом ✨"
        ]
        
        import random
        message = random.choice(messages)
        self.logger.info(f"💬 Kristina: {message}")
    
    def generate_activity_report(self):
        """Генерирует отчет о активности"""
        self.logger.info("📊 Генерация отчета активности...")
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "active_devices": 3,
            "blocked_requests": 12,
            "total_sessions": 8,
            "top_blocked_categories": [
                "Реклама (45%)",
                "Социальные сети (23%)", 
                "Вредоносные сайты (18%)",
                "Взрослый контент (14%)"
            ]
        }
        
        self.logger.info(f"📱 Активных устройств: {report['active_devices']}")
        self.logger.info(f"🚫 Заблокированных запросов: {report['blocked_requests']}")
        self.logger.info(f"📈 Всего сессий: {report['total_sessions']}")
        self.logger.info("🏆 Топ заблокированных категорий:")
        for category in report['top_blocked_categories']:
            self.logger.info(f"   • {category}")
    
    def run_demo(self):
        """Запуск полной демонстрации"""
        self.logger.info("🎉 Запуск демонстрации Kristina Edge Router")
        self.logger.info("=" * 60)
        
        try:
            # Network scan
            self.scan_network_devices()
            print()
            
            # DNS filtering 
            self.check_dns_filtering()
            print()
            
            # Time limits
            self.check_time_limits()
            print()
            
            # Kristina AI
            self.simulate_kristina_ai_chat()
            print()
            
            # Activity report
            self.generate_activity_report()
            print()
            
            self.logger.info("✅ Демонстрация завершена успешно!")
            self.logger.info("🚀 Kristina Edge готов к защите вашей семьи!")
            
        except KeyboardInterrupt:
            self.logger.info("⏹️  Демонстрация остановлена пользователем")
        except Exception as e:
            self.logger.error(f"❌ Ошибка во время демонстрации: {e}")

if __name__ == "__main__":
    demo = KristinaEdgeDemo()
    demo.run_demo()
