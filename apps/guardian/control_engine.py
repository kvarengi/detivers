#!/usr/bin/env python3
"""
Детоверс - Движок адаптивного родительского контроля
Реализует эллиптическое и нормальное распределение для безопасности детей
"""

import numpy as np
import logging
from dataclasses import dataclass
from datetime import datetime, time
from enum import Enum
from typing import Dict, List, Tuple, Optional
from scipy.stats import norm, multivariate_normal
from scipy.spatial.distance import mahalanobis


class AgeGroup(Enum):
    PRESCHOOL = "preschool"  # 3-6 лет
    JUNIOR = "junior"        # 7-12 лет  
    TEEN = "teen"           # 13-16 лет


class RiskLevel(Enum):
    SAFE = "safe"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class ControlDecision:
    """Результат принятия решения системой контроля"""
    allowed: bool
    risk_level: RiskLevel
    safety_score: float
    time_score: float
    legal_score: float
    reasons: List[str]
    suggested_alternatives: List[str] = None


@dataclass
class ChildProfile:
    """Профиль ребенка с настройками контроля"""
    name: str
    age: int
    age_group: AgeGroup
    jurisdiction: str
    locale: str
    daily_usage_minutes: int = 0
    current_session_minutes: int = 0
    custom_restrictions: Dict = None


@dataclass
class ActivityRequest:
    """Запрос на выполнение активности"""
    content_type: str
    ai_interaction: bool
    social_features: bool
    external_links: bool
    creative_tools: bool
    timestamp: datetime
    estimated_duration: int
    metadata: Dict = None


class EllipticRiskModel:
    """
    Эллиптическая модель оценки риска на основе многомерного анализа
    
    Использует расстояние Махаланобиса для определения насколько запрос
    отклоняется от "безопасного центра" для данной возрастной группы.
    """
    
    # Центры безопасности для каждой возрастной группы (нормализованные координаты 0-1)
    SAFETY_CENTERS = {
        AgeGroup.PRESCHOOL: np.array([0.1, 0.1, 0.0, 0.2]),  # Очень консервативно
        AgeGroup.JUNIOR: np.array([0.3, 0.4, 0.2, 0.5]),     # Умеренно
        AgeGroup.TEEN: np.array([0.6, 0.7, 0.6, 0.8])        # Либерально
    }
    
    # Ковариационные матрицы (определяют форму эллипса безопасности)
    COVARIANCE_MATRICES = {
        AgeGroup.PRESCHOOL: np.array([
            [0.01, 0.005, 0.0, 0.002],
            [0.005, 0.01, 0.0, 0.003],
            [0.0, 0.0, 0.005, 0.0],
            [0.002, 0.003, 0.0, 0.015]
        ]),
        AgeGroup.JUNIOR: np.array([
            [0.04, 0.02, 0.01, 0.015],
            [0.02, 0.04, 0.015, 0.02],
            [0.01, 0.015, 0.03, 0.01],
            [0.015, 0.02, 0.01, 0.05]
        ]),
        AgeGroup.TEEN: np.array([
            [0.09, 0.04, 0.03, 0.04],
            [0.04, 0.09, 0.04, 0.05],
            [0.03, 0.04, 0.08, 0.03],
            [0.04, 0.05, 0.03, 0.1]
        ])
    }
    
    def __init__(self, age_group: AgeGroup, cultural_rotation: float = 0.0):
        """
        Инициализация модели
        
        Args:
            age_group: Возрастная группа ребенка
            cultural_rotation: Угол поворота эллипса для культурной адаптации (градусы)
        """
        self.age_group = age_group
        self.center = self.SAFETY_CENTERS[age_group].copy()
        self.covariance = self.COVARIANCE_MATRICES[age_group].copy()
        
        # Применяем культурную ротацию если нужно
        if cultural_rotation != 0.0:
            self._apply_cultural_rotation(cultural_rotation)
            
        self.inv_covariance = np.linalg.inv(self.covariance)
        
    def _apply_cultural_rotation(self, angle_degrees: float):
        """Применяет культурную адаптацию через поворот эллипса"""
        angle_rad = np.radians(angle_degrees)
        rotation_matrix = np.array([
            [np.cos(angle_rad), -np.sin(angle_rad)],
            [np.sin(angle_rad), np.cos(angle_rad)]
        ])
        
        # Поворачиваем только первые две оси (контент и AI взаимодействие)
        rotated_center = rotation_matrix @ self.center[:2]
        self.center[:2] = rotated_center
        
    def evaluate(self, features: np.array) -> Tuple[float, RiskLevel]:
        """
        Оценивает безопасность запроса
        
        Args:
            features: Вектор характеристик [content_risk, ai_risk, social_risk, creative_risk]
        
        Returns:
            (safety_score, risk_level): Оценка безопасности (0-1) и уровень риска
        """
        try:
            # Вычисляем расстояние Махаланобиса
            distance = mahalanobis(features, self.center, self.inv_covariance)
            
            # Преобразуем в вероятность безопасности используя экспоненциальное затухание
            safety_score = np.exp(-0.5 * distance**2)
            
            # Определяем уровень риска
            if safety_score >= 0.8:
                risk_level = RiskLevel.SAFE
            elif safety_score >= 0.6:
                risk_level = RiskLevel.LOW
            elif safety_score >= 0.4:
                risk_level = RiskLevel.MEDIUM
            elif safety_score >= 0.2:
                risk_level = RiskLevel.HIGH
            else:
                risk_level = RiskLevel.CRITICAL
                
            return safety_score, risk_level
            
        except Exception as e:
            logging.error(f"Ошибка в эллиптической модели: {e}")
            return 0.0, RiskLevel.CRITICAL


class GaussianTimeModel:
    """
    Модель временных ограничений на основе нормального распределения
    
    Оценивает допустимость активности по времени с учетом:
    - Дневного лимита экранного времени
    - Продолжительности текущей сессии  
    - Времени суток
    - Необходимости перерывов
    """
    
    # Параметры нормального распределения для каждой возрастной группы
    TIME_PARAMETERS = {
        AgeGroup.PRESCHOOL: {
            'daily_mean': 30,   # Среднее дневное время (минуты)
            'daily_std': 10,    # Стандартное отклонение
            'session_mean': 15, # Средняя сессия
            'session_std': 5,   # Отклонение сессии
            'allowed_hours': (9, 18),  # Разрешенные часы (9:00-18:00)
            'break_interval': 60  # Минимальный перерыв между сессиями
        },
        AgeGroup.JUNIOR: {
            'daily_mean': 90,
            'daily_std': 20,
            'session_mean': 45,
            'session_std': 15,
            'allowed_hours': (7, 20),
            'break_interval': 45
        },
        AgeGroup.TEEN: {
            'daily_mean': 180,
            'daily_std': 40,
            'session_mean': 90,
            'session_std': 25,
            'allowed_hours': (6, 22),
            'break_interval': 30
        }
    }
    
    def __init__(self, age_group: AgeGroup):
        self.age_group = age_group
        self.params = self.TIME_PARAMETERS[age_group]
        
    def evaluate(self, daily_usage: int, session_duration: int, 
                current_time: datetime) -> Tuple[float, List[str]]:
        """
        Оценивает временные ограничения
        
        Returns:
            (time_score, reasons): Оценка (0-1) и список причин ограничений
        """
        reasons = []
        scores = []
        
        # 1. Проверка дневного лимита
        daily_prob = 1 - norm.cdf(
            daily_usage, 
            self.params['daily_mean'], 
            self.params['daily_std']
        )
        scores.append(daily_prob)
        
        if daily_prob < 0.3:
            reasons.append(f"Превышен дневной лимит: {daily_usage}/{self.params['daily_mean']} мин")
            
        # 2. Проверка продолжительности сессии
        session_prob = 1 - norm.cdf(
            session_duration,
            self.params['session_mean'],
            self.params['session_std']
        )
        scores.append(session_prob)
        
        if session_prob < 0.3:
            reasons.append(f"Долгая сессия: {session_duration}/{self.params['session_mean']} мин")
            
        # 3. Проверка времени суток
        current_hour = current_time.hour
        start_hour, end_hour = self.params['allowed_hours']
        
        if start_hour <= current_hour <= end_hour:
            time_of_day_score = 1.0
        else:
            time_of_day_score = 0.0
            reasons.append(f"Вне разрешенных часов: {start_hour}:00-{end_hour}:00")
            
        scores.append(time_of_day_score)
        
        # Итоговая оценка - минимум из всех
        final_score = min(scores)
        
        return final_score, reasons


class LegalComplianceEngine:
    """
    Движок соответствия законодательству
    
    Адаптирует ограничения под местные требования:
    - COPPA (США)
    - GDPR-K (ЕС) 
    - ФЗ-436 (Россия)
    - Другие юрисдикции
    """
    
    JURISDICTION_RULES = {
        'US': {
            'under_13_restrictions': True,
            'parental_consent_required': True,
            'data_minimization': True,
            'marketing_prohibition': True
        },
        'EU': {
            'digital_consent_age': 16,
            'enhanced_privacy': True,
            'right_to_erasure': True,
            'data_portability': True
        },
        'RU': {
            'age_marking_required': True,
            'night_restrictions': (21, 6),  # 21:00-06:00
            'content_categories': ['0+', '6+', '12+', '16+', '18+'],
            'data_localization': True
        }
    }
    
    def __init__(self, jurisdiction: str, locale: str):
        self.jurisdiction = jurisdiction
        self.locale = locale
        self.rules = self.JURISDICTION_RULES.get(jurisdiction, {})
        
    def evaluate_compliance(self, child_profile: ChildProfile, 
                          request: ActivityRequest) -> Tuple[float, List[str]]:
        """
        Проверяет соответствие запроса местному законодательству
        
        Returns:
            (compliance_score, violations): Оценка соответствия и нарушения
        """
        violations = []
        score = 1.0
        
        if self.jurisdiction == 'US':
            score, violations = self._check_coppa(child_profile, request)
        elif self.jurisdiction == 'EU':
            score, violations = self._check_gdpr_k(child_profile, request)
        elif self.jurisdiction == 'RU':
            score, violations = self._check_russian_law(child_profile, request)
            
        return score, violations
    
    def _check_coppa(self, profile: ChildProfile, request: ActivityRequest) -> Tuple[float, List[str]]:
        """Проверка соответствия COPPA"""
        violations = []
        score = 1.0
        
        if profile.age < 13:
            if request.social_features:
                violations.append("COPPA: Социальные функции запрещены для детей до 13 лет")
                score *= 0.5
                
            if request.external_links:
                violations.append("COPPA: Внешние ссылки требуют дополнительной модерации")
                score *= 0.7
                
        return score, violations
    
    def _check_gdpr_k(self, profile: ChildProfile, request: ActivityRequest) -> Tuple[float, List[str]]:
        """Проверка соответствия GDPR-K"""
        violations = []
        score = 1.0
        
        if profile.age < 16:
            # В GDPR-K требуется согласие родителей для детей до 16
            if request.ai_interaction and not hasattr(profile, 'parental_consent'):
                violations.append("GDPR-K: Требуется согласие родителей для AI взаимодействия")
                score *= 0.3
                
        return score, violations
    
    def _check_russian_law(self, profile: ChildProfile, request: ActivityRequest) -> Tuple[float, List[str]]:
        """Проверка соответствия российскому ФЗ-436"""
        violations = []
        score = 1.0
        
        # Проверка ночных ограничений
        night_start, night_end = self.rules['night_restrictions']
        current_hour = request.timestamp.hour
        
        if night_start <= current_hour or current_hour <= night_end:
            violations.append(f"ФЗ-436: Ночные ограничения {night_start}:00-{night_end}:00")
            score *= 0.1
            
        # Возрастная маркировка контента
        age_limits = {
            '0+': 0, '6+': 6, '12+': 12, '16+': 16, '18+': 18
        }
        
        content_age_rating = request.metadata.get('age_rating', '12+') if request.metadata else '12+'
        required_age = age_limits.get(content_age_rating, 18)
        
        if profile.age < required_age:
            violations.append(f"ФЗ-436: Контент {content_age_rating} не подходит для возраста {profile.age}")
            score *= 0.2
            
        return score, violations


class AdaptiveControlEngine:
    """
    Главный движок адаптивного родительского контроля
    
    Объединяет эллиптическую модель риска, гауссову модель времени
    и проверку законодательства для принятия финального решения.
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
    def initialize_for_child(self, child_profile: ChildProfile) -> None:
        """Инициализирует движки для конкретного ребенка"""
        
        # Культурная адаптация на основе возраста и региона
        cultural_rotation = self._get_cultural_rotation(
            child_profile.age_group, 
            child_profile.jurisdiction
        )
        
        self.risk_model = EllipticRiskModel(
            child_profile.age_group, 
            cultural_rotation
        )
        self.time_model = GaussianTimeModel(child_profile.age_group)
        self.legal_engine = LegalComplianceEngine(
            child_profile.jurisdiction, 
            child_profile.locale
        )
        
    def _get_cultural_rotation(self, age_group: AgeGroup, jurisdiction: str) -> float:
        """Определяет культурную адаптацию для региона"""
        rotations = {
            'US': {'preschool': 0, 'junior': 10, 'teen': 20},
            'EU': {'preschool': 5, 'junior': 15, 'teen': 25}, 
            'RU': {'preschool': -5, 'junior': 5, 'teen': 15}
        }
        
        return rotations.get(jurisdiction, {}).get(age_group.value, 0)
        
    def evaluate_request(self, child_profile: ChildProfile, 
                        request: ActivityRequest) -> ControlDecision:
        """
        Главная функция оценки запроса
        
        Возвращает решение на основе комплексного анализа
        """
        try:
            # Инициализируем движки если нужно
            if not hasattr(self, 'risk_model'):
                self.initialize_for_child(child_profile)
            
            # 1. Преобразуем запрос в вектор признаков для эллиптической модели
            features = self._extract_features(request)
            
            # 2. Оценка риска через эллиптическую модель
            safety_score, risk_level = self.risk_model.evaluate(features)
            
            # 3. Оценка временных ограничений
            time_score, time_reasons = self.time_model.evaluate(
                child_profile.daily_usage_minutes,
                child_profile.current_session_minutes,
                request.timestamp
            )
            
            # 4. Проверка законодательства
            legal_score, legal_violations = self.legal_engine.evaluate_compliance(
                child_profile, request
            )
            
            # 5. Принятие финального решения
            decision = self._make_final_decision(
                safety_score, time_score, legal_score,
                risk_level, time_reasons, legal_violations,
                request
            )
            
            self.logger.info(f"Решение для {child_profile.name}: {decision.allowed}, "
                           f"риск={risk_level.value}, безопасность={safety_score:.2f}")
            
            return decision
            
        except Exception as e:
            self.logger.error(f"Ошибка при оценке запроса: {e}")
            # В случае ошибки - запрещаем по умолчанию
            return ControlDecision(
                allowed=False,
                risk_level=RiskLevel.CRITICAL,
                safety_score=0.0,
                time_score=0.0,
                legal_score=0.0,
                reasons=[f"Системная ошибка: {str(e)}"],
                suggested_alternatives=["Обратитесь к родителям"]
            )
    
    def _extract_features(self, request: ActivityRequest) -> np.array:
        """Преобразует запрос в вектор признаков для модели"""
        
        # Простая схема оценки рисков (можно расширять)
        content_risk = {
            'educational': 0.1,
            'entertainment': 0.3,
            'social': 0.6,
            'gaming': 0.4,
            'creative': 0.2
        }.get(request.content_type, 0.5)
        
        ai_risk = 0.7 if request.ai_interaction else 0.1
        social_risk = 0.8 if request.social_features else 0.0
        creative_risk = 0.3 if request.creative_tools else 0.1
        
        return np.array([content_risk, ai_risk, social_risk, creative_risk])
    
    def _make_final_decision(self, safety_score: float, time_score: float, 
                           legal_score: float, risk_level: RiskLevel,
                           time_reasons: List[str], legal_violations: List[str],
                           request: ActivityRequest) -> ControlDecision:
        """Принимает финальное решение на основе всех оценок"""
        
        # Общая оценка - взвешенное произведение
        overall_score = (safety_score * 0.4 + time_score * 0.3 + legal_score * 0.3)
        
        # Критерии разрешения
        allowed = (
            overall_score >= 0.5 and 
            legal_score >= 0.5 and  # Законодательство - критично
            time_score >= 0.3        # Время - важно
        )
        
        # Собираем причины отказа
        reasons = []
        if safety_score < 0.5:
            reasons.append(f"Высокий риск контента ({risk_level.value})")
        if time_score < 0.3:
            reasons.extend(time_reasons)
        if legal_score < 0.5:
            reasons.extend(legal_violations)
            
        # Предлагаем альтернативы
        alternatives = self._suggest_alternatives(request, risk_level)
        
        return ControlDecision(
            allowed=allowed,
            risk_level=risk_level,
            safety_score=safety_score,
            time_score=time_score,
            legal_score=legal_score,
            reasons=reasons if not allowed else [],
            suggested_alternatives=alternatives if not allowed else []
        )
    
    def _suggest_alternatives(self, request: ActivityRequest, 
                            risk_level: RiskLevel) -> List[str]:
        """Предлагает безопасные альтернативы"""
        alternatives = []
        
        if risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            alternatives.extend([
                "Попросите помощи у родителей",
                "Попробуйте образовательный контент",
                "Сделайте перерыв и отдохните"
            ])
        elif risk_level == RiskLevel.MEDIUM:
            alternatives.extend([
                "Уменьшите время сессии",
                "Выберите контент с меньшим возрастным рейтингом",
                "Отложите до разрешенного времени"
            ])
            
        return alternatives


# Пример использования
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Создаем профиль ребенка
    child = ChildProfile(
        name="Алиса",
        age=8,
        age_group=AgeGroup.JUNIOR,
        jurisdiction="RU",
        locale="ru_RU",
        daily_usage_minutes=45,
        current_session_minutes=20
    )
    
    # Создаем запрос на активность
    request = ActivityRequest(
        content_type="educational",
        ai_interaction=True,
        social_features=False,
        external_links=False,
        creative_tools=True,
        timestamp=datetime.now(),
        estimated_duration=30,
        metadata={"age_rating": "6+"}
    )
    
    # Инициализируем движок и оцениваем
    engine = AdaptiveControlEngine()
    decision = engine.evaluate_request(child, request)
    
    print(f"\n🎯 Решение для {child.name} ({child.age} лет):")
    print(f"✅ Разрешено: {'Да' if decision.allowed else 'Нет'}")
    print(f"🛡️ Уровень риска: {decision.risk_level.value}")
    print(f"📊 Оценки: безопасность={decision.safety_score:.2f}, "
          f"время={decision.time_score:.2f}, законы={decision.legal_score:.2f}")
    
    if decision.reasons:
        print(f"❌ Причины ограничения:")
        for reason in decision.reasons:
            print(f"   • {reason}")
            
    if decision.suggested_alternatives:
        print(f"💡 Предложения:")
        for alt in decision.suggested_alternatives:
            print(f"   • {alt}")
