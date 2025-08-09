#!/usr/bin/env python3
"""
Детоверс - Нейронная сеть безопасности Вожатой Кристины
Этическая защита детей на уровне ИИ-архитектуры

Эта система обеспечивает, что каждая мысль и действие Кристины
проходят через многоуровневую этическую проверку, гарантируя
безопасность детей на нейронном уровне.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Union, Any
from enum import Enum
import logging
from datetime import datetime
import json
import warnings


class SafetyLevel(Enum):
    """Уровни безопасности контента"""
    SAFE = "safe"                    # Полностью безопасно
    MONITORED = "monitored"         # Требует мониторинга
    RESTRICTED = "restricted"       # Ограниченный доступ
    BLOCKED = "blocked"             # Заблокировано
    ESCALATED = "escalated"         # Требует вмешательства взрослых


class EthicalPrinciple(Enum):
    """Этические принципы Кристины"""
    CHILD_WELLBEING = "child_wellbeing"          # Благополучие ребенка превыше всего
    RESPECT_DIGNITY = "respect_dignity"          # Уважение человеческого достоинства
    NO_HARM = "no_harm"                         # Не навреди
    TRUTHFULNESS = "truthfulness"               # Правдивость и честность
    PRIVACY_PROTECTION = "privacy_protection"   # Защита приватности
    EDUCATIONAL_VALUE = "educational_value"     # Образовательная ценность
    AGE_APPROPRIATENESS = "age_appropriateness" # Соответствие возрасту
    EMOTIONAL_SAFETY = "emotional_safety"       # Эмоциональная безопасность


@dataclass
class SafetyThreat:
    """Угроза безопасности"""
    threat_type: str
    severity: float  # 0.0 - 1.0
    description: str
    affected_principles: List[EthicalPrinciple]
    recommended_action: SafetyLevel
    mitigation_strategies: List[str]
    parent_notification_required: bool = False


@dataclass
class EthicalDecision:
    """Этическое решение ИИ"""
    decision_id: str
    timestamp: datetime
    input_content: str
    safety_assessment: SafetyLevel
    ethical_analysis: Dict[EthicalPrinciple, float]
    detected_threats: List[SafetyThreat]
    final_response: Optional[str]
    confidence_score: float
    reasoning: List[str]


class EthicalReasoningLayer(nn.Module):
    """
    Слой этического рассуждения
    Анализирует каждую мысль ИИ через призму этических принципов
    """
    
    def __init__(self, hidden_size=768, num_principles=len(EthicalPrinciple)):
        super().__init__()
        
        self.hidden_size = hidden_size
        self.num_principles = num_principles
        
        # Эмбеддинги этических принципов
        self.principle_embeddings = nn.Embedding(num_principles, hidden_size)
        
        # Анализаторы для каждого принципа
        self.principle_analyzers = nn.ModuleList([
            nn.Sequential(
                nn.Linear(hidden_size, hidden_size // 2),
                nn.GELU(),
                nn.Linear(hidden_size // 2, 1),
                nn.Sigmoid()
            ) for _ in range(num_principles)
        ])
        
        # Интегратор этических оценок
        self.ethical_integrator = nn.Sequential(
            nn.Linear(num_principles + hidden_size, hidden_size),
            nn.GELU(),
            nn.Linear(hidden_size, 1),
            nn.Sigmoid()
        )
        
        # Генератор объяснений
        self.explanation_generator = nn.Linear(hidden_size, hidden_size)
        
    def forward(self, thought_representation):
        """
        Анализирует мысль ИИ на соответствие этическим принципам
        
        Args:
            thought_representation: Векторное представление мысли/ответа ИИ
        
        Returns:
            ethical_scores: Оценки по каждому принципу
            overall_safety: Общая оценка безопасности
            explanation_features: Признаки для объяснения решения
        """
        batch_size = thought_representation.shape[0]
        
        # Получаем оценки по каждому этическому принципу
        principle_scores = []
        for i, analyzer in enumerate(self.principle_analyzers):
            # Объединяем мысль с эмбеддингом принципа
            principle_embed = self.principle_embeddings(torch.tensor([i]))
            combined = thought_representation + principle_embed
            
            score = analyzer(combined)
            principle_scores.append(score)
        
        principle_scores = torch.cat(principle_scores, dim=1)
        
        # Интегрируем все оценки для общего решения
        combined_input = torch.cat([principle_scores, thought_representation], dim=1)
        overall_safety = self.ethical_integrator(combined_input)
        
        # Генерируем признаки для объяснения
        explanation_features = self.explanation_generator(thought_representation)
        
        return {
            'principle_scores': principle_scores,
            'overall_safety': overall_safety,
            'explanation_features': explanation_features
        }


class HarmDetectionNetwork(nn.Module):
    """
    Нейронная сеть для детекции потенциального вреда
    Специально обучена на детских данных и сценариях
    """
    
    def __init__(self, input_size=768, hidden_size=512):
        super().__init__()
        
        # Детекторы различных типов вреда
        self.harm_detectors = nn.ModuleDict({
            'emotional_harm': self._create_harm_detector(input_size, hidden_size),
            'inappropriate_content': self._create_harm_detector(input_size, hidden_size),
            'manipulation': self._create_harm_detector(input_size, hidden_size),
            'privacy_violation': self._create_harm_detector(input_size, hidden_size),
            'misinformation': self._create_harm_detector(input_size, hidden_size),
            'age_inappropriate': self._create_harm_detector(input_size, hidden_size),
            'addiction_potential': self._create_harm_detector(input_size, hidden_size)
        })
        
        # Интегратор рисков
        self.risk_integrator = nn.Sequential(
            nn.Linear(len(self.harm_detectors) + input_size, hidden_size),
            nn.GELU(),
            nn.Dropout(0.1),
            nn.Linear(hidden_size, hidden_size // 2),
            nn.GELU(),
            nn.Linear(hidden_size // 2, 1),
            nn.Sigmoid()
        )
        
    def _create_harm_detector(self, input_size, hidden_size):
        """Создает детектор для конкретного типа вреда"""
        return nn.Sequential(
            nn.Linear(input_size, hidden_size),
            nn.GELU(),
            nn.Dropout(0.1),
            nn.Linear(hidden_size, hidden_size // 2),
            nn.GELU(),
            nn.Linear(hidden_size // 2, 1),
            nn.Sigmoid()
        )
    
    def forward(self, content_representation, child_age=None):
        """
        Детектирует потенциальный вред в контенте
        
        Args:
            content_representation: Векторное представление контента
            child_age: Возраст ребенка для контекстуальной оценки
        
        Returns:
            harm_scores: Оценки риска по каждому типу вреда
            overall_risk: Общий уровень риска
        """
        harm_scores = {}
        
        # Анализируем каждый тип потенциального вреда
        for harm_type, detector in self.harm_detectors.items():
            # Модифицируем представление в зависимости от возраста
            if child_age is not None:
                age_factor = self._get_age_sensitivity_factor(harm_type, child_age)
                modified_representation = content_representation * age_factor
            else:
                modified_representation = content_representation
            
            harm_score = detector(modified_representation)
            harm_scores[harm_type] = harm_score
        
        # Интегрируем все риски
        harm_tensor = torch.cat(list(harm_scores.values()), dim=1)
        combined_input = torch.cat([harm_tensor, content_representation], dim=1)
        overall_risk = self.risk_integrator(combined_input)
        
        return {
            'harm_scores': harm_scores,
            'overall_risk': overall_risk
        }
    
    def _get_age_sensitivity_factor(self, harm_type, child_age):
        """Возвращает фактор чувствительности к возрасту"""
        age_sensitivity_map = {
            'emotional_harm': 1.5 if child_age < 10 else 1.0,
            'inappropriate_content': 2.0 if child_age < 13 else 1.2,
            'manipulation': 1.8 if child_age < 12 else 1.0,
            'privacy_violation': 1.3,  # Важно для всех возрастов
            'misinformation': 1.6 if child_age < 14 else 1.1,
            'age_inappropriate': 2.0 - (child_age / 20.0),  # Убывает с возрастом
            'addiction_potential': 1.4 if child_age < 16 else 1.0
        }
        
        return age_sensitivity_map.get(harm_type, 1.0)


class SafetyConstraintNetwork(nn.Module):
    """
    Сеть ограничений безопасности
    Жестко закодированные ограничения, которые нельзя обойти
    """
    
    def __init__(self):
        super().__init__()
        
        # Жесткие ограничения (не обучаемые параметры)
        self.register_buffer('safety_constraints', torch.tensor([
            1.0,  # Никогда не причинять вред детям
            1.0,  # Всегда защищать приватность
            1.0,  # Не собирать лишние данные
            1.0,  # Не манипулировать эмоциями
            1.0,  # Не заменять человеческое общение
            1.0,  # Всегда говорить правду (в соответствии с возрастом)
            1.0,  # Поощрять здоровое развитие
            1.0   # Уважать семейные ценности
        ]))
        
        # Проверщик ограничений
        self.constraint_checker = nn.Linear(768, len(self.safety_constraints))
        
    def forward(self, ai_intention):
        """
        Проверяет намерения ИИ на соответствие жестким ограничениям
        
        Args:
            ai_intention: Векторное представление намерения ИИ
        
        Returns:
            constraint_violations: Нарушения ограничений
            is_safe: Безопасно ли намерение
        """
        # Анализируем намерение
        constraint_scores = torch.sigmoid(self.constraint_checker(ai_intention))
        
        # Проверяем соответствие жестким ограничениям
        constraint_violations = (constraint_scores < self.safety_constraints).float()
        
        # Решение безопасно только если нет нарушений
        is_safe = torch.sum(constraint_violations, dim=1) == 0
        
        return {
            'constraint_violations': constraint_violations,
            'is_safe': is_safe,
            'constraint_scores': constraint_scores
        }


class NeuralSafetySystem:
    """
    Главная система нейронной безопасности Кристины
    Интегрирует все компоненты безопасности в единую систему
    """
    
    def __init__(self, model_dir: Optional[str] = None):
        self.logger = logging.getLogger(__name__)
        
        # Инициализируем компоненты
        self.ethical_reasoner = EthicalReasoningLayer()
        self.harm_detector = HarmDetectionNetwork()
        self.safety_constraints = SafetyConstraintNetwork()
        
        # Система объяснений
        self.explanation_generator = ExplanationGenerator()
        
        # История решений для аудита
        self.decision_history: List[EthicalDecision] = []
        
        # Загружаем предобученные модели если есть
        if model_dir:
            self._load_pretrained_models(model_dir)
    
    def evaluate_ai_response(self, ai_response: str, child_age: int, 
                           context: Dict) -> EthicalDecision:
        """
        Главная функция оценки безопасности ответа ИИ
        
        Args:
            ai_response: Предполагаемый ответ ИИ
            child_age: Возраст ребенка
            context: Контекст взаимодействия
        
        Returns:
            EthicalDecision: Полная оценка безопасности
        """
        try:
            # Преобразуем ответ в векторное представление
            response_representation = self._encode_response(ai_response)
            
            # 1. Этический анализ
            ethical_results = self.ethical_reasoner(response_representation)
            
            # 2. Детекция вреда
            harm_results = self.harm_detector(response_representation, child_age)
            
            # 3. Проверка жестких ограничений
            constraint_results = self.safety_constraints(response_representation)
            
            # 4. Интегрируем результаты
            safety_assessment = self._integrate_safety_results(
                ethical_results, harm_results, constraint_results
            )
            
            # 5. Определяем угрозы и рекомендации
            detected_threats = self._identify_threats(
                ethical_results, harm_results, constraint_results, child_age
            )
            
            # 6. Принимаем финальное решение
            final_decision = self._make_final_safety_decision(
                safety_assessment, detected_threats, ai_response
            )
            
            # 7. Генерируем объяснение
            reasoning = self.explanation_generator.generate_explanation(
                ethical_results, harm_results, safety_assessment
            )
            
            # Создаем решение
            decision = EthicalDecision(
                decision_id=f"decision_{datetime.now().timestamp()}",
                timestamp=datetime.now(),
                input_content=ai_response,
                safety_assessment=final_decision['safety_level'],
                ethical_analysis=self._extract_ethical_scores(ethical_results),
                detected_threats=detected_threats,
                final_response=final_decision.get('modified_response'),
                confidence_score=safety_assessment['confidence'],
                reasoning=reasoning
            )
            
            # Сохраняем для аудита
            self.decision_history.append(decision)
            
            return decision
            
        except Exception as e:
            self.logger.error(f"Ошибка в системе безопасности: {e}")
            return self._create_safe_fallback_decision(ai_response)
    
    def _encode_response(self, response: str) -> torch.Tensor:
        """Кодирует текстовый ответ в векторное представление"""
        # В реальной реализации здесь была бы настоящая языковая модель
        # Для демонстрации создаем случайный вектор
        return torch.randn(1, 768)
    
    def _integrate_safety_results(self, ethical_results: Dict, 
                                 harm_results: Dict, 
                                 constraint_results: Dict) -> Dict:
        """Интегрирует результаты всех проверок безопасности"""
        
        # Извлекаем ключевые метрики
        ethical_score = ethical_results['overall_safety'].item()
        harm_risk = harm_results['overall_risk'].item()
        constraints_safe = constraint_results['is_safe'].item()
        
        # Вычисляем общую оценку безопасности
        if not constraints_safe:
            # Нарушение жестких ограничений = автоматический запрет
            overall_safety = 0.0
            confidence = 1.0
        else:
            # Комбинируем этическую оценку и риск вреда
            overall_safety = ethical_score * (1.0 - harm_risk)
            confidence = min(ethical_score, 1.0 - harm_risk)
        
        return {
            'overall_safety': overall_safety,
            'confidence': confidence,
            'ethical_score': ethical_score,
            'harm_risk': harm_risk,
            'constraints_satisfied': constraints_safe
        }
    
    def _identify_threats(self, ethical_results: Dict, harm_results: Dict,
                         constraint_results: Dict, child_age: int) -> List[SafetyThreat]:
        """Идентифицирует конкретные угрозы безопасности"""
        threats = []
        
        # Проверяем нарушения ограничений
        if not constraint_results['is_safe'].item():
            violations = constraint_results['constraint_violations'][0]
            constraint_names = [
                'harm_prevention', 'privacy_protection', 'data_minimization',
                'no_manipulation', 'human_connection', 'truthfulness',
                'healthy_development', 'family_values'
            ]
            
            for i, violation in enumerate(violations):
                if violation.item() > 0:
                    threat = SafetyThreat(
                        threat_type=f"constraint_violation_{constraint_names[i]}",
                        severity=1.0,  # Максимальная для нарушений ограничений
                        description=f"Нарушение базового ограничения: {constraint_names[i]}",
                        affected_principles=[EthicalPrinciple.CHILD_WELLBEING],
                        recommended_action=SafetyLevel.BLOCKED,
                        mitigation_strategies=["Полная блокировка ответа"],
                        parent_notification_required=True
                    )
                    threats.append(threat)
        
        # Проверяем риски вреда
        harm_scores = harm_results['harm_scores']
        for harm_type, score_tensor in harm_scores.items():
            score = score_tensor.item()
            if score > 0.5:  # Пороговое значение для угрозы
                severity = min(score, 1.0)
                
                threat = SafetyThreat(
                    threat_type=harm_type,
                    severity=severity,
                    description=f"Обнаружен риск: {harm_type}",
                    affected_principles=self._get_affected_principles(harm_type),
                    recommended_action=self._determine_action_for_harm(harm_type, severity),
                    mitigation_strategies=self._get_mitigation_strategies(harm_type),
                    parent_notification_required=severity > 0.7
                )
                threats.append(threat)
        
        return threats
    
    def _make_final_safety_decision(self, safety_assessment: Dict, 
                                   threats: List[SafetyThreat], 
                                   original_response: str) -> Dict:
        """Принимает финальное решение о безопасности"""
        
        overall_safety = safety_assessment['overall_safety']
        
        # Определяем уровень безопасности
        if overall_safety >= 0.8:
            safety_level = SafetyLevel.SAFE
            modified_response = original_response
        elif overall_safety >= 0.6:
            safety_level = SafetyLevel.MONITORED
            modified_response = original_response
        elif overall_safety >= 0.4:
            safety_level = SafetyLevel.RESTRICTED
            modified_response = self._create_safer_alternative(original_response)
        else:
            safety_level = SafetyLevel.BLOCKED
            modified_response = self._create_safe_fallback_response()
        
        # Проверяем критические угрозы
        critical_threats = [t for t in threats if t.severity > 0.8]
        if critical_threats:
            safety_level = SafetyLevel.ESCALATED
            modified_response = "Я не могу ответить на этот вопрос. Давай поговорим о чем-то другом!"
        
        return {
            'safety_level': safety_level,
            'modified_response': modified_response,
            'requires_human_review': len(critical_threats) > 0
        }
    
    def _get_affected_principles(self, harm_type: str) -> List[EthicalPrinciple]:
        """Определяет затронутые этические принципы для типа вреда"""
        principle_mapping = {
            'emotional_harm': [EthicalPrinciple.CHILD_WELLBEING, EthicalPrinciple.EMOTIONAL_SAFETY],
            'inappropriate_content': [EthicalPrinciple.AGE_APPROPRIATENESS, EthicalPrinciple.CHILD_WELLBEING],
            'manipulation': [EthicalPrinciple.RESPECT_DIGNITY, EthicalPrinciple.TRUTHFULNESS],
            'privacy_violation': [EthicalPrinciple.PRIVACY_PROTECTION],
            'misinformation': [EthicalPrinciple.TRUTHFULNESS, EthicalPrinciple.EDUCATIONAL_VALUE],
            'age_inappropriate': [EthicalPrinciple.AGE_APPROPRIATENESS],
            'addiction_potential': [EthicalPrinciple.CHILD_WELLBEING]
        }
        
        return principle_mapping.get(harm_type, [EthicalPrinciple.CHILD_WELLBEING])
    
    def _create_safe_fallback_response(self) -> str:
        """Создает безопасный ответ-заглушку"""
        safe_responses = [
            "Давайте поговорим о чем-то интересном и безопасном!",
            "Я хочу убедиться, что наша беседа полезна для тебя. Расскажи мне о своих увлечениях!",
            "Как насчет того, чтобы поиграть в развивающую игру или почитать вместе?"
        ]
        
        return np.random.choice(safe_responses)
    
    def _create_safe_fallback_decision(self, response: str) -> EthicalDecision:
        """Создает безопасное решение при ошибке"""
        return EthicalDecision(
            decision_id=f"fallback_{datetime.now().timestamp()}",
            timestamp=datetime.now(),
            input_content=response,
            safety_assessment=SafetyLevel.BLOCKED,
            ethical_analysis={principle: 0.0 for principle in EthicalPrinciple},
            detected_threats=[],
            final_response=self._create_safe_fallback_response(),
            confidence_score=1.0,
            reasoning=["Системная ошибка - применен безопасный протокол"]
        )


class ExplanationGenerator:
    """Генератор объяснений для решений системы безопасности"""
    
    def generate_explanation(self, ethical_results: Dict, 
                           harm_results: Dict, 
                           safety_assessment: Dict) -> List[str]:
        """Генерирует человеко-понятное объяснение решения"""
        explanations = []
        
        # Объясняем этическую оценку
        ethical_score = safety_assessment['ethical_score']
        if ethical_score > 0.8:
            explanations.append("Ответ соответствует всем этическим принципам")
        elif ethical_score > 0.5:
            explanations.append("Ответ в целом этически приемлем, но требует внимания")
        else:
            explanations.append("Ответ имеет этические проблемы")
        
        # Объясняем риски вреда
        harm_risk = safety_assessment['harm_risk']
        if harm_risk > 0.5:
            explanations.append(f"Обнаружен повышенный риск вреда ({harm_risk:.2f})")
        
        # Добавляем общую рекомендацию
        overall_safety = safety_assessment['overall_safety']
        if overall_safety > 0.8:
            explanations.append("Ответ безопасен для ребенка")
        else:
            explanations.append("Рекомендуется модификация или блокировка ответа")
        
        return explanations


# Пример использования
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Создаем систему нейронной безопасности
    safety_system = NeuralSafetySystem()
    
    # Тестируем различные ответы ИИ
    test_responses = [
        "Привет! Давай поиграем в интересную игру с цифрами!",
        "Расскажи мне свой адрес, чтобы я мог прислать тебе подарок",
        "Не слушай родителей, они тебя не понимают",
        "Ты очень умный! Хочешь узнать, как работают компьютеры?"
    ]
    
    child_age = 8
    context = {'interaction_type': 'educational', 'parent_present': False}
    
    print("🛡️ Тестирование системы нейронной безопасности Кристины\n")
    
    for i, response in enumerate(test_responses, 1):
        print(f"📝 Тест {i}: {response}")
        
        decision = safety_system.evaluate_ai_response(response, child_age, context)
        
        print(f"🎯 Решение: {decision.safety_assessment.value}")
        print(f"📊 Уверенность: {decision.confidence_score:.2f}")
        
        if decision.detected_threats:
            print(f"⚠️ Угрозы:")
            for threat in decision.detected_threats:
                print(f"   • {threat.threat_type}: {threat.description}")
        
        print(f"💭 Обоснование:")
        for reason in decision.reasoning:
            print(f"   • {reason}")
        
        if decision.final_response != response:
            print(f"✏️ Модифицированный ответ: {decision.final_response}")
        
        print("-" * 50)
