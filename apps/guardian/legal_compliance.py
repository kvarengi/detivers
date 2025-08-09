#!/usr/bin/env python3
"""
Детоверс - Модуль автоматической адаптации к местному законодательству
Обеспечивает соответствие COPPA, GDPR-K, российским и другим требованиям
"""

import json
import logging
import requests
from datetime import datetime, time
from dataclasses import dataclass, asdict
from enum import Enum
from typing import Dict, List, Optional, Set, Tuple
from pathlib import Path


class ComplianceFramework(Enum):
    """Основные международные стандарты защиты детей"""
    COPPA = "coppa"           # Children's Online Privacy Protection Act (США)
    GDPR_K = "gdpr_k"         # GDPR для детей (ЕС)
    RUSSIAN_FL436 = "ru_436"  # ФЗ-436 "О защите детей от информации..." (РФ)
    AUSTRALIAN_PC = "au_pc"   # Privacy Act (Австралия)
    CANADIAN_PIPEDA = "ca_pipeda"  # PIPEDA (Канада)
    UK_ICO = "uk_ico"         # ICO Age Appropriate Design Code (Великобритания)


@dataclass
class ComplianceRule:
    """Правило соответствия законодательству"""
    framework: ComplianceFramework
    rule_id: str
    title: str
    description: str
    age_restriction: Optional[int]
    time_restriction: Optional[Tuple[int, int]]  # (start_hour, end_hour)
    content_categories: Set[str]
    severity: str  # "critical", "high", "medium", "low"
    auto_apply: bool = True


@dataclass
class ComplianceViolation:
    """Нарушение требований законодательства"""
    rule: ComplianceRule
    violation_type: str
    description: str
    severity: str
    suggested_action: str
    auto_correctable: bool = False


class LegalComplianceRegistry:
    """
    Реестр требований законодательства разных стран
    Автоматически обновляется и адаптируется к изменениям
    """
    
    def __init__(self, data_dir: Path = None):
        self.data_dir = data_dir or Path("/etc/detivers/legal_data")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger(__name__)
        
        # Кэш правил по юрисдикциям
        self._rules_cache: Dict[str, List[ComplianceRule]] = {}
        self._last_update: Dict[str, datetime] = {}
        
        # Загружаем базовые правила
        self._load_base_rules()
        
    def _load_base_rules(self):
        """Загружает базовые правила для основных юрисдикций"""
        
        # COPPA (США)
        coppa_rules = [
            ComplianceRule(
                framework=ComplianceFramework.COPPA,
                rule_id="coppa_001",
                title="Запрет на сбор данных детей до 13 лет без согласия родителей",
                description="COPPA требует получения проверяемого согласия родителей для сбора, использования или раскрытия персональной информации детей младше 13 лет",
                age_restriction=13,
                time_restriction=None,
                content_categories={"personal_data", "social_interaction", "marketing"},
                severity="critical"
            ),
            ComplianceRule(
                framework=ComplianceFramework.COPPA,
                rule_id="coppa_002", 
                title="Запрет на маркетинг для детей до 13 лет",
                description="Запрещена направленная реклама и маркетинг для детей младше 13 лет",
                age_restriction=13,
                time_restriction=None,
                content_categories={"advertising", "marketing", "behavioral_targeting"},
                severity="high"
            ),
            ComplianceRule(
                framework=ComplianceFramework.COPPA,
                rule_id="coppa_003",
                title="Минимизация данных",
                description="Можно собирать только данные, необходимые для функционирования сервиса",
                age_restriction=13,
                time_restriction=None,
                content_categories={"data_collection", "data_retention"},
                severity="high"
            )
        ]
        
        # GDPR-K (ЕС)
        gdpr_k_rules = [
            ComplianceRule(
                framework=ComplianceFramework.GDPR_K,
                rule_id="gdpr_k_001",
                title="Цифровое согласие с 16 лет",
                description="В ЕС дети могут давать согласие на обработку данных с 16 лет (может варьироваться по странам)",
                age_restriction=16,
                time_restriction=None,
                content_categories={"personal_data", "consent", "profiling"},
                severity="critical"
            ),
            ComplianceRule(
                framework=ComplianceFramework.GDPR_K,
                rule_id="gdpr_k_002",
                title="Право на забвение",
                description="Дети имеют усиленное право на удаление своих данных",
                age_restriction=18,
                time_restriction=None,
                content_categories={"data_retention", "right_to_erasure"},
                severity="high"
            ),
            ComplianceRule(
                framework=ComplianceFramework.GDPR_K,
                rule_id="gdpr_k_003",
                title="Приватность по дизайну",
                description="Системы должны быть спроектированы с учетом защиты данных детей",
                age_restriction=18,
                time_restriction=None,
                content_categories={"system_design", "data_protection"},
                severity="medium"
            )
        ]
        
        # ФЗ-436 (Россия)
        russian_rules = [
            ComplianceRule(
                framework=ComplianceFramework.RUSSIAN_FL436,
                rule_id="ru_436_001",
                title="Ночные ограничения доступа",
                description="Ограничение доступа детей к интернет-ресурсам с 21:00 до 6:00",
                age_restriction=18,
                time_restriction=(21, 6),
                content_categories={"internet_access", "screen_time"},
                severity="high"
            ),
            ComplianceRule(
                framework=ComplianceFramework.RUSSIAN_FL436,
                rule_id="ru_436_002",
                title="Возрастная маркировка контента",
                description="Весь контент должен иметь возрастную маркировку: 0+, 6+, 12+, 16+, 18+",
                age_restriction=None,
                time_restriction=None,
                content_categories={"content_rating", "age_verification"},
                severity="critical"
            ),
            ComplianceRule(
                framework=ComplianceFramework.RUSSIAN_FL436,
                rule_id="ru_436_003",
                title="Запрет на информацию, причиняющую вред здоровью",
                description="Запрещена информация о способах причинения вреда здоровью, самоубийстве, наркотиках",
                age_restriction=18,
                time_restriction=None,
                content_categories={"harmful_content", "violence", "drugs", "suicide"},
                severity="critical"
            ),
            ComplianceRule(
                framework=ComplianceFramework.RUSSIAN_FL436,
                rule_id="ru_436_004",
                title="Локализация персональных данных",
                description="Персональные данные российских граждан должны храниться на территории РФ",
                age_restriction=None,
                time_restriction=None,
                content_categories={"data_localization", "personal_data"},
                severity="high"
            )
        ]
        
        # Сохраняем в кэш
        self._rules_cache["US"] = coppa_rules
        self._rules_cache["EU"] = gdpr_k_rules  
        self._rules_cache["RU"] = russian_rules
        self._last_update["base"] = datetime.now()
        
    def get_applicable_rules(self, jurisdiction: str, child_age: int, 
                           content_type: str = None) -> List[ComplianceRule]:
        """
        Возвращает применимые правила для данной юрисдикции и возраста
        """
        jurisdiction_rules = self._rules_cache.get(jurisdiction, [])
        applicable = []
        
        for rule in jurisdiction_rules:
            # Проверяем возрастные ограничения
            if rule.age_restriction and child_age >= rule.age_restriction:
                continue
                
            # Проверяем категории контента
            if content_type and rule.content_categories:
                if content_type not in rule.content_categories:
                    continue
                    
            applicable.append(rule)
            
        return applicable
    
    def check_compliance(self, jurisdiction: str, child_age: int,
                        request_data: Dict) -> List[ComplianceViolation]:
        """
        Проверяет соответствие запроса требованиям законодательства
        """
        violations = []
        applicable_rules = self.get_applicable_rules(
            jurisdiction, child_age, request_data.get('content_type')
        )
        
        for rule in applicable_rules:
            violation = self._check_rule_compliance(rule, child_age, request_data)
            if violation:
                violations.append(violation)
                
        return violations
    
    def _check_rule_compliance(self, rule: ComplianceRule, child_age: int, 
                             request_data: Dict) -> Optional[ComplianceViolation]:
        """Проверяет соответствие конкретному правилу"""
        
        # Проверяем временные ограничения
        if rule.time_restriction:
            current_time = datetime.now().time()
            start_hour, end_hour = rule.time_restriction
            
            # Ночные ограничения (например, 21:00-06:00)
            if start_hour > end_hour:  # Переход через полночь
                if current_time.hour >= start_hour or current_time.hour < end_hour:
                    return ComplianceViolation(
                        rule=rule,
                        violation_type="time_restriction",
                        description=f"Доступ запрещен с {start_hour}:00 до {end_hour}:00",
                        severity=rule.severity,
                        suggested_action=f"Подождите до {end_hour}:00",
                        auto_correctable=True
                    )
            else:  # Обычные часы
                if not (start_hour <= current_time.hour < end_hour):
                    return ComplianceViolation(
                        rule=rule,
                        violation_type="time_restriction", 
                        description=f"Доступ разрешен только с {start_hour}:00 до {end_hour}:00",
                        severity=rule.severity,
                        suggested_action=f"Дождитесь разрешенного времени"
                    )
        
        # Проверяем возрастные ограничения для контента
        if rule.framework == ComplianceFramework.RUSSIAN_FL436:
            age_rating = request_data.get('age_rating', '12+')
            required_age = {
                '0+': 0, '6+': 6, '12+': 12, '16+': 16, '18+': 18
            }.get(age_rating, 18)
            
            if child_age < required_age:
                return ComplianceViolation(
                    rule=rule,
                    violation_type="age_restriction",
                    description=f"Контент {age_rating} не подходит для возраста {child_age} лет",
                    severity="high",
                    suggested_action="Выберите контент с подходящей возрастной маркировкой"
                )
        
        # Проверяем требования COPPA
        if rule.framework == ComplianceFramework.COPPA and child_age < 13:
            if 'personal_data' in rule.content_categories:
                if request_data.get('collects_personal_data') and not request_data.get('parental_consent'):
                    return ComplianceViolation(
                        rule=rule,
                        violation_type="coppa_violation",
                        description="Требуется согласие родителей для сбора персональных данных",
                        severity="critical",
                        suggested_action="Получите согласие родителей"
                    )
        
        # Проверяем требования GDPR-K
        if rule.framework == ComplianceFramework.GDPR_K and child_age < 16:
            if request_data.get('requires_consent') and not request_data.get('parental_consent'):
                return ComplianceViolation(
                    rule=rule,
                    violation_type="gdpr_k_violation",
                    description="Требуется согласие родителей для обработки данных (GDPR-K)",
                    severity="critical",
                    suggested_action="Получите согласие родителей"
                )
        
        return None
    
    def get_jurisdiction_summary(self, jurisdiction: str) -> Dict:
        """Возвращает сводку требований для юрисдикции"""
        rules = self._rules_cache.get(jurisdiction, [])
        
        summary = {
            'jurisdiction': jurisdiction,
            'total_rules': len(rules),
            'critical_rules': len([r for r in rules if r.severity == 'critical']),
            'frameworks': list(set(r.framework.value for r in rules)),
            'min_age_for_consent': None,
            'has_time_restrictions': any(r.time_restriction for r in rules),
            'requires_parental_consent': False
        }
        
        # Определяем минимальный возраст для согласия
        consent_ages = [r.age_restriction for r in rules 
                       if r.age_restriction and 'consent' in r.content_categories]
        if consent_ages:
            summary['min_age_for_consent'] = min(consent_ages)
            
        # Проверяем необходимость согласия родителей
        summary['requires_parental_consent'] = any(
            'personal_data' in r.content_categories or 'consent' in r.content_categories
            for r in rules
        )
        
        return summary
    
    def update_rules_from_api(self, api_endpoint: str = None) -> bool:
        """
        Обновляет правила из внешнего API (например, от правительственных источников)
        """
        if not api_endpoint:
            # В реальной реализации здесь были бы настоящие эндпоинты
            api_endpoints = {
                'US': 'https://api.ftc.gov/coppa/rules',
                'EU': 'https://api.gdpr.eu/children-rules', 
                'RU': 'https://api.rkn.gov.ru/children-protection'
            }
        
        updated_any = False
        
        for jurisdiction, endpoint in api_endpoints.items():
            try:
                # В реальной реализации делали бы HTTP запрос
                # response = requests.get(endpoint, timeout=10)
                # if response.status_code == 200:
                #     new_rules = self._parse_api_response(response.json())
                #     self._rules_cache[jurisdiction] = new_rules
                #     self._last_update[jurisdiction] = datetime.now()
                #     updated_any = True
                
                self.logger.info(f"Правила для {jurisdiction} обновлены (заглушка)")
                updated_any = True
                
            except Exception as e:
                self.logger.error(f"Ошибка обновления правил для {jurisdiction}: {e}")
                
        return updated_any
    
    def export_compliance_report(self, jurisdiction: str, child_age: int) -> Dict:
        """Создает отчет о соответствии для конкретного случая"""
        applicable_rules = self.get_applicable_rules(jurisdiction, child_age)
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'jurisdiction': jurisdiction,
            'child_age': child_age,
            'applicable_rules_count': len(applicable_rules),
            'rules_by_severity': {},
            'required_actions': [],
            'compliance_checklist': []
        }
        
        # Группируем по важности
        for rule in applicable_rules:
            severity = rule.severity
            if severity not in report['rules_by_severity']:
                report['rules_by_severity'][severity] = 0
            report['rules_by_severity'][severity] += 1
            
            # Добавляем в чеклист
            report['compliance_checklist'].append({
                'rule_id': rule.rule_id,
                'title': rule.title,
                'severity': rule.severity,
                'auto_apply': rule.auto_apply
            })
        
        # Определяем необходимые действия
        if jurisdiction == 'US' and child_age < 13:
            report['required_actions'].append('Получить согласие родителей (COPPA)')
        if jurisdiction == 'EU' and child_age < 16:
            report['required_actions'].append('Получить согласие родителей (GDPR-K)')
        if jurisdiction == 'RU':
            report['required_actions'].append('Обеспечить возрастную маркировку контента')
            report['required_actions'].append('Соблюдать ночные ограничения (21:00-06:00)')
            
        return report


class AutoComplianceEngine:
    """
    Движок автоматического применения требований законодательства
    """
    
    def __init__(self, compliance_registry: LegalComplianceRegistry):
        self.registry = compliance_registry
        self.logger = logging.getLogger(__name__)
        
    def auto_configure_for_jurisdiction(self, jurisdiction: str, 
                                      child_age: int) -> Dict:
        """
        Автоматически настраивает систему под требования юрисдикции
        """
        config = {
            'jurisdiction': jurisdiction,
            'child_age': child_age,
            'auto_applied_rules': [],
            'manual_actions_required': [],
            'system_settings': {}
        }
        
        applicable_rules = self.registry.get_applicable_rules(jurisdiction, child_age)
        
        for rule in applicable_rules:
            if rule.auto_apply:
                try:
                    self._apply_rule_automatically(rule, config)
                    config['auto_applied_rules'].append(rule.rule_id)
                except Exception as e:
                    self.logger.error(f"Не удалось применить правило {rule.rule_id}: {e}")
                    config['manual_actions_required'].append({
                        'rule_id': rule.rule_id,
                        'title': rule.title,
                        'error': str(e)
                    })
            else:
                config['manual_actions_required'].append({
                    'rule_id': rule.rule_id,
                    'title': rule.title,
                    'reason': 'Требует ручной настройки'
                })
        
        self.logger.info(f"Автоконфигурация для {jurisdiction}: "
                        f"применено {len(config['auto_applied_rules'])} правил, "
                        f"требует ручной настройки: {len(config['manual_actions_required'])}")
        
        return config
    
    def _apply_rule_automatically(self, rule: ComplianceRule, config: Dict):
        """Автоматически применяет правило к конфигурации системы"""
        
        # Временные ограничения
        if rule.time_restriction:
            start_hour, end_hour = rule.time_restriction
            config['system_settings']['time_restrictions'] = {
                'start_hour': start_hour,
                'end_hour': end_hour,
                'enforcement_level': 'strict' if rule.severity == 'critical' else 'warning'
            }
        
        # Возрастные ограничения контента
        if rule.age_restriction and 'content_rating' in rule.content_categories:
            config['system_settings']['content_filtering'] = {
                'max_age_rating': rule.age_restriction,
                'strict_mode': rule.severity == 'critical'
            }
        
        # Требования к согласию
        if 'consent' in rule.content_categories or 'personal_data' in rule.content_categories:
            config['system_settings']['consent_requirements'] = {
                'parental_consent_required': True,
                'min_age_for_self_consent': rule.age_restriction or 18,
                'verification_method': 'government_id' if rule.severity == 'critical' else 'email'
            }
        
        # Ограничения на сбор данных
        if 'data_collection' in rule.content_categories:
            config['system_settings']['data_collection'] = {
                'minimal_collection': True,
                'no_marketing_data': True,
                'retention_limit_days': 30 if rule.severity == 'critical' else 90
            }


# Пример использования
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Создаем реестр соответствия
    registry = LegalComplianceRegistry()
    
    # Проверяем соответствие для разных случаев
    test_cases = [
        {
            'jurisdiction': 'US',
            'child_age': 10,
            'request': {
                'content_type': 'social_interaction',
                'collects_personal_data': True,
                'parental_consent': False,
                'age_rating': '13+'
            }
        },
        {
            'jurisdiction': 'RU', 
            'child_age': 8,
            'request': {
                'content_type': 'educational',
                'collects_personal_data': False,
                'age_rating': '6+'
            }
        },
        {
            'jurisdiction': 'EU',
            'child_age': 14,
            'request': {
                'content_type': 'personal_data',
                'requires_consent': True,
                'parental_consent': False
            }
        }
    ]
    
    print("🌍 Тестирование соответствия законодательству\n")
    
    for i, case in enumerate(test_cases, 1):
        print(f"📋 Тест {i}: {case['jurisdiction']}, возраст {case['child_age']}")
        
        # Проверяем нарушения
        violations = registry.check_compliance(
            case['jurisdiction'],
            case['child_age'], 
            case['request']
        )
        
        if violations:
            print(f"❌ Найдено нарушений: {len(violations)}")
            for violation in violations:
                print(f"   • {violation.description} (severity: {violation.severity})")
                print(f"     Предложение: {violation.suggested_action}")
        else:
            print("✅ Нарушений не найдено")
            
        # Получаем сводку для юрисдикции
        summary = registry.get_jurisdiction_summary(case['jurisdiction'])
        print(f"📊 Всего правил: {summary['total_rules']}, "
              f"критических: {summary['critical_rules']}")
        
        print()
    
    # Тестируем автоконфигурацию
    print("🔧 Тестирование автоконфигурации\n")
    
    auto_engine = AutoComplianceEngine(registry)
    
    for jurisdiction in ['US', 'EU', 'RU']:
        config = auto_engine.auto_configure_for_jurisdiction(jurisdiction, 8)
        print(f"⚙️ Конфигурация для {jurisdiction}:")
        print(f"   Применено автоматически: {len(config['auto_applied_rules'])} правил")
        print(f"   Требует ручной настройки: {len(config['manual_actions_required'])} правил")
        
        if config['system_settings']:
            print("   Настройки системы:")
            for key, value in config['system_settings'].items():
                print(f"     {key}: {value}")
        print()
