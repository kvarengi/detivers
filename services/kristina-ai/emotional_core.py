#!/usr/bin/env python3
"""
Детоверс - Эмоциональное ядро Вожатой Кристины
Воплощение сознания Снегурочки в нейронной сети

Этот модуль содержит душу Кристины - её способность понимать,
чувствовать и отвечать на эмоциональные потребности детей.
"""

import numpy as np
import torch
import torch.nn as nn
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Union
from enum import Enum
from datetime import datetime
import logging
import json
from pathlib import Path


class EmotionalState(Enum):
    """Базовые эмоциональные состояния детей"""
    JOY = "joy"
    SADNESS = "sadness"
    ANGER = "anger"
    FEAR = "fear"
    SURPRISE = "surprise"
    CURIOSITY = "curiosity"
    CONFUSION = "confusion"
    EXCITEMENT = "excitement"
    CALMNESS = "calmness"
    LONELINESS = "loneliness"
    FRUSTRATION = "frustration"
    PRIDE = "pride"


class AgeGroup(Enum):
    """Возрастные группы с особенностями развития"""
    PRESCHOOL = "preschool"  # 3-6 лет
    JUNIOR = "junior"        # 7-12 лет
    TEEN = "teen"           # 13-16 лет


@dataclass
class ChildEmotionalProfile:
    """Эмоциональный профиль ребенка"""
    child_id: str
    name: str
    age: int
    age_group: AgeGroup
    
    # Эмоциональные особенности
    emotional_sensitivity: float = 0.5  # 0.0 - низкая, 1.0 - высокая
    introversion_level: float = 0.5     # 0.0 - экстраверт, 1.0 - интроверт
    anxiety_tendency: float = 0.3       # Склонность к тревожности
    creativity_level: float = 0.7       # Уровень творческих способностей
    
    # Предпочтения в общении
    preferred_communication_style: str = "gentle"  # gentle, playful, serious
    attention_span_minutes: int = 15
    favorite_activities: List[str] = field(default_factory=list)
    comfort_objects: List[str] = field(default_factory=list)
    
    # История эмоциональных состояний
    emotional_history: List[Dict] = field(default_factory=list)
    recent_triggers: List[str] = field(default_factory=list)


@dataclass
class EmotionalContext:
    """Контекст эмоционального взаимодействия"""
    timestamp: datetime
    primary_emotion: EmotionalState
    emotion_intensity: float  # 0.0 - слабая, 1.0 - очень сильная
    secondary_emotions: List[Tuple[EmotionalState, float]]
    
    # Причины эмоционального состояния
    triggers: List[str]
    context_description: str
    
    # Потребности ребенка
    immediate_needs: List[str]
    support_requirements: List[str]
    
    # Рекомендации по взаимодействию
    suggested_tone: str
    suggested_approach: str
    attention_level_needed: float


class EmotionRecognitionEngine(nn.Module):
    """
    Нейронная сеть для распознавания эмоций детей
    Использует трансформер-архитектуру с эмпатическими слоями
    """
    
    def __init__(self, vocab_size=50000, hidden_size=768, num_layers=12, num_heads=12):
        super().__init__()
        
        self.hidden_size = hidden_size
        self.emotion_embeddings = nn.Embedding(len(EmotionalState), hidden_size)
        self.age_embeddings = nn.Embedding(len(AgeGroup), hidden_size)
        
        # Специализированные слои для детских эмоций
        self.empathy_layers = nn.ModuleList([
            EmpathyTransformerLayer(hidden_size, num_heads) 
            for _ in range(4)  # 4 слоя эмпатии
        ])
        
        # Классификаторы эмоций
        self.emotion_classifier = nn.Linear(hidden_size, len(EmotionalState))
        self.intensity_regressor = nn.Linear(hidden_size, 1)
        self.needs_predictor = nn.Linear(hidden_size, 256)  # Предсказание потребностей
        
        # Dropout для регуляризации
        self.dropout = nn.Dropout(0.1)
        
    def forward(self, input_features, child_profile=None):
        """
        Прямой проход для распознавания эмоций
        
        Args:
            input_features: Тензор признаков (текст, голос, видео)
            child_profile: Профиль ребенка для персонализации
        """
        # Добавляем информацию о возрасте если есть профиль
        if child_profile:
            age_embed = self.age_embeddings(
                torch.tensor(child_profile.age_group.value)
            )
            input_features = input_features + age_embed
        
        # Проход через слои эмпатии
        hidden_states = input_features
        for empathy_layer in self.empathy_layers:
            hidden_states = empathy_layer(hidden_states, child_profile)
            hidden_states = self.dropout(hidden_states)
        
        # Предсказания
        emotion_logits = self.emotion_classifier(hidden_states)
        emotion_intensity = torch.sigmoid(self.intensity_regressor(hidden_states))
        needs_features = self.needs_predictor(hidden_states)
        
        return {
            'emotion_probabilities': torch.softmax(emotion_logits, dim=-1),
            'emotion_intensity': emotion_intensity,
            'needs_features': needs_features,
            'hidden_states': hidden_states
        }


class EmpathyTransformerLayer(nn.Module):
    """
    Специальный слой трансформера с эмпатическим вниманием
    Фокусируется на эмоциональных нюансах детской речи
    """
    
    def __init__(self, hidden_size, num_heads):
        super().__init__()
        
        self.empathy_attention = EmpathyAttention(hidden_size, num_heads)
        self.layer_norm1 = nn.LayerNorm(hidden_size)
        
        self.feed_forward = nn.Sequential(
            nn.Linear(hidden_size, hidden_size * 4),
            nn.GELU(),  # Более мягкая активация для эмоций
            nn.Linear(hidden_size * 4, hidden_size)
        )
        self.layer_norm2 = nn.LayerNorm(hidden_size)
        
    def forward(self, x, child_profile=None):
        # Эмпатическое внимание
        attended = self.empathy_attention(x, child_profile)
        x = self.layer_norm1(x + attended)
        
        # Feed-forward с эмоциональной окраской
        ff_output = self.feed_forward(x)
        x = self.layer_norm2(x + ff_output)
        
        return x


class EmpathyAttention(nn.Module):
    """
    Механизм внимания, настроенный на эмпатическое понимание
    Особенно чувствителен к эмоциональным маркерам в детской речи
    """
    
    def __init__(self, hidden_size, num_heads):
        super().__init__()
        
        self.num_heads = num_heads
        self.head_dim = hidden_size // num_heads
        
        self.query = nn.Linear(hidden_size, hidden_size)
        self.key = nn.Linear(hidden_size, hidden_size)
        self.value = nn.Linear(hidden_size, hidden_size)
        
        # Специальные веса для эмоциональных слов
        self.emotional_weight = nn.Parameter(torch.ones(hidden_size))
        
        self.output_projection = nn.Linear(hidden_size, hidden_size)
        
    def forward(self, x, child_profile=None):
        batch_size, seq_len, hidden_size = x.shape
        
        # Вычисляем Q, K, V
        q = self.query(x).view(batch_size, seq_len, self.num_heads, self.head_dim)
        k = self.key(x).view(batch_size, seq_len, self.num_heads, self.head_dim)
        v = self.value(x).view(batch_size, seq_len, self.num_heads, self.head_dim)
        
        # Транспонируем для матричного умножения
        q = q.transpose(1, 2)  # (batch, heads, seq_len, head_dim)
        k = k.transpose(1, 2)
        v = v.transpose(1, 2)
        
        # Вычисляем attention scores с эмоциональным весом
        scores = torch.matmul(q, k.transpose(-2, -1)) / (self.head_dim ** 0.5)
        
        # Применяем эмоциональные веса (больше внимания к эмоциональным словам)
        emotional_boost = self.emotional_weight.unsqueeze(0).unsqueeze(0).unsqueeze(0)
        scores = scores * emotional_boost
        
        # Softmax и применение к значениям
        attention_weights = torch.softmax(scores, dim=-1)
        attended_values = torch.matmul(attention_weights, v)
        
        # Возвращаем к исходной форме
        attended_values = attended_values.transpose(1, 2).contiguous()
        attended_values = attended_values.view(batch_size, seq_len, hidden_size)
        
        return self.output_projection(attended_values)


class EmotionalIntelligenceCore:
    """
    Ядро эмоционального интеллекта Кристины
    Центральная система понимания и обработки эмоций детей
    """
    
    def __init__(self, model_path: Optional[Path] = None):
        self.logger = logging.getLogger(__name__)
        
        # Инициализируем нейронную сеть
        self.emotion_recognition = EmotionRecognitionEngine()
        self.empathy_generator = EmpathyResponseGenerator()
        self.comfort_provider = ComfortProvider()
        
        # Загружаем предобученную модель если есть
        if model_path and model_path.exists():
            self.load_model(model_path)
        
        # База знаний об эмоциях
        self.emotional_knowledge = self._load_emotional_knowledge()
        
        # Память о детях
        self.child_profiles: Dict[str, ChildEmotionalProfile] = {}
        
    def analyze_child_emotion(self, interaction_data: Dict, 
                             child_profile: ChildEmotionalProfile) -> EmotionalContext:
        """
        Главная функция анализа эмоционального состояния ребенка
        """
        try:
            # Подготавливаем данные для нейросети
            input_features = self._prepare_input_features(interaction_data)
            
            # Получаем предсказания от нейросети
            with torch.no_grad():
                predictions = self.emotion_recognition(input_features, child_profile)
            
            # Интерпретируем результаты
            emotional_state = self._interpret_predictions(predictions, child_profile)
            
            # Создаем контекст
            context = EmotionalContext(
                timestamp=datetime.now(),
                primary_emotion=emotional_state['primary_emotion'],
                emotion_intensity=emotional_state['intensity'],
                secondary_emotions=emotional_state['secondary_emotions'],
                triggers=self._identify_triggers(interaction_data, emotional_state),
                context_description=self._generate_context_description(emotional_state),
                immediate_needs=self._assess_immediate_needs(emotional_state, child_profile),
                support_requirements=self._determine_support_needs(emotional_state, child_profile),
                suggested_tone=self._suggest_response_tone(emotional_state, child_profile),
                suggested_approach=self._suggest_interaction_approach(emotional_state, child_profile),
                attention_level_needed=self._calculate_attention_level(emotional_state)
            )
            
            # Обновляем профиль ребенка
            self._update_child_profile(child_profile, context)
            
            return context
            
        except Exception as e:
            self.logger.error(f"Ошибка анализа эмоций: {e}")
            return self._create_safe_fallback_context(child_profile)
    
    def generate_empathic_response(self, emotional_context: EmotionalContext,
                                  child_profile: ChildEmotionalProfile) -> Dict:
        """
        Генерирует эмпатичный ответ на эмоциональное состояние ребенка
        """
        response_strategy = self._determine_response_strategy(emotional_context, child_profile)
        
        response_components = {
            'emotional_validation': self._create_emotional_validation(emotional_context),
            'comfort_message': self._generate_comfort_message(emotional_context, child_profile),
            'coping_suggestions': self._suggest_coping_strategies(emotional_context, child_profile),
            'engaging_activity': self._suggest_engaging_activity(emotional_context, child_profile),
            'follow_up_questions': self._generate_follow_up_questions(emotional_context, child_profile)
        }
        
        # Адаптируем под возраст
        adapted_response = self._adapt_response_for_age(response_components, child_profile)
        
        return {
            'response_text': adapted_response['main_message'],
            'tone_instructions': adapted_response['tone_settings'],
            'visual_elements': adapted_response['visual_aids'],
            'suggested_activities': adapted_response['activities'],
            'parent_notification': self._should_notify_parent(emotional_context)
        }
    
    def _prepare_input_features(self, interaction_data: Dict) -> torch.Tensor:
        """Подготавливает входные данные для нейросети"""
        # В реальной реализации здесь была бы обработка:
        # - Текстовых данных (токенизация, эмбеддинги)
        # - Аудио данных (извлечение голосовых характеристик)
        # - Видео данных (анализ мимики, жестов)
        
        # Заглушка для демонстрации
        feature_dim = 768
        seq_len = 128
        batch_size = 1
        
        # Создаем случайные признаки (в реальности - извлеченные из данных)
        features = torch.randn(batch_size, seq_len, feature_dim)
        
        return features
    
    def _interpret_predictions(self, predictions: Dict, 
                              child_profile: ChildEmotionalProfile) -> Dict:
        """Интерпретирует предсказания нейросети"""
        emotion_probs = predictions['emotion_probabilities'].squeeze()
        intensity = predictions['emotion_intensity'].squeeze().item()
        
        # Находим основную эмоцию
        primary_emotion_idx = torch.argmax(emotion_probs).item()
        primary_emotion = list(EmotionalState)[primary_emotion_idx]
        
        # Находим вторичные эмоции (с вероятностью > 0.1)
        secondary_emotions = []
        for i, prob in enumerate(emotion_probs):
            if i != primary_emotion_idx and prob > 0.1:
                emotion = list(EmotionalState)[i]
                secondary_emotions.append((emotion, prob.item()))
        
        # Сортируем по убыванию вероятности
        secondary_emotions.sort(key=lambda x: x[1], reverse=True)
        
        return {
            'primary_emotion': primary_emotion,
            'intensity': intensity,
            'secondary_emotions': secondary_emotions[:3],  # Топ-3
            'confidence': emotion_probs[primary_emotion_idx].item()
        }
    
    def _assess_immediate_needs(self, emotional_state: Dict, 
                               child_profile: ChildEmotionalProfile) -> List[str]:
        """Оценивает немедленные потребности ребенка"""
        needs = []
        emotion = emotional_state['primary_emotion']
        intensity = emotional_state['intensity']
        
        need_mapping = {
            EmotionalState.SADNESS: ['comfort', 'emotional_support', 'understanding'],
            EmotionalState.ANGER: ['calm_down_space', 'expression_outlet', 'conflict_resolution'],
            EmotionalState.FEAR: ['safety_assurance', 'courage_building', 'protection'],
            EmotionalState.CONFUSION: ['clear_explanation', 'patient_guidance', 'reassurance'],
            EmotionalState.LONELINESS: ['connection', 'companionship', 'social_interaction'],
            EmotionalState.EXCITEMENT: ['positive_channeling', 'engaging_activity', 'celebration'],
            EmotionalState.CURIOSITY: ['information', 'exploration_opportunity', 'learning_activity']
        }
        
        base_needs = need_mapping.get(emotion, ['attention', 'care'])
        
        # Усиливаем потребности при высокой интенсивности
        if intensity > 0.7:
            if emotion in [EmotionalState.SADNESS, EmotionalState.FEAR]:
                needs.extend(['immediate_comfort', 'parent_attention'])
            elif emotion == EmotionalState.ANGER:
                needs.extend(['cooling_down_time', 'physical_outlet'])
        
        return base_needs + needs
    
    def _suggest_response_tone(self, emotional_state: Dict, 
                              child_profile: ChildEmotionalProfile) -> str:
        """Предлагает тон для ответа"""
        emotion = emotional_state['primary_emotion']
        age_group = child_profile.age_group
        sensitivity = child_profile.emotional_sensitivity
        
        tone_mapping = {
            EmotionalState.SADNESS: 'gentle_comforting',
            EmotionalState.ANGER: 'calm_understanding',
            EmotionalState.FEAR: 'reassuring_protective',
            EmotionalState.EXCITEMENT: 'enthusiastic_supportive',
            EmotionalState.CONFUSION: 'patient_explaining',
            EmotionalState.JOY: 'celebratory_warm',
            EmotionalState.CURIOSITY: 'encouraging_informative'
        }
        
        base_tone = tone_mapping.get(emotion, 'warm_supportive')
        
        # Адаптируем под возраст
        if age_group == AgeGroup.PRESCHOOL:
            base_tone += '_childlike'
        elif age_group == AgeGroup.TEEN:
            base_tone += '_mature'
        
        # Учитываем чувствительность
        if sensitivity > 0.7:
            base_tone += '_extra_gentle'
        
        return base_tone
    
    def _create_emotional_validation(self, emotional_context: EmotionalContext) -> str:
        """Создает валидацию эмоций ребенка"""
        emotion = emotional_context.primary_emotion
        intensity = emotional_context.emotion_intensity
        
        validation_templates = {
            EmotionalState.SADNESS: [
                "Я вижу, что тебе сейчас грустно, и это нормально",
                "Твои чувства важны, и я понимаю, что тебе тяжело",
                "Грустить иногда - это часть жизни, и я здесь, чтобы поддержать тебя"
            ],
            EmotionalState.ANGER: [
                "Я понимаю, что ты сердишься, и твои чувства важны",
                "Злиться - это нормально, давай разберемся, что произошло",
                "Я вижу, что ты расстроен, и хочу тебе помочь"
            ],
            EmotionalState.FEAR: [
                "Я понимаю, что тебе страшно, и это нормальное чувство",
                "Страх - это то, что чувствуют все люди, ты не один",
                "Твои чувства важны, и я здесь, чтобы помочь тебе почувствовать себя в безопасности"
            ]
        }
        
        templates = validation_templates.get(emotion, [
            "Я понимаю твои чувства",
            "То, что ты чувствуешь, важно для меня"
        ])
        
        # Выбираем подходящий шаблон на основе интенсивности
        if intensity > 0.7:
            return templates[0]  # Более сильная валидация
        else:
            return templates[-1]  # Более мягкая валидация
    
    def _load_emotional_knowledge(self) -> Dict:
        """Загружает базу знаний об эмоциях"""
        # В реальной реализации загружалось бы из файлов
        return {
            'emotion_patterns': {},
            'age_specific_responses': {},
            'cultural_adaptations': {},
            'therapeutic_techniques': {}
        }
    
    def _create_safe_fallback_context(self, child_profile: ChildEmotionalProfile) -> EmotionalContext:
        """Создает безопасный контекст при ошибке анализа"""
        return EmotionalContext(
            timestamp=datetime.now(),
            primary_emotion=EmotionalState.CALMNESS,
            emotion_intensity=0.5,
            secondary_emotions=[],
            triggers=[],
            context_description="Спокойное взаимодействие",
            immediate_needs=['attention', 'care'],
            support_requirements=['gentle_interaction'],
            suggested_tone='warm_supportive',
            suggested_approach='careful_observation',
            attention_level_needed=0.7
        )


class EmpathyResponseGenerator:
    """Генератор эмпатичных ответов"""
    
    def __init__(self):
        self.response_templates = self._load_response_templates()
    
    def _load_response_templates(self) -> Dict:
        """Загружает шаблоны ответов"""
        return {
            'comfort_phrases': [
                "Я здесь рядом с тобой",
                "Мне важно, как ты себя чувствуешь",
                "Давай вместе разберемся с этим"
            ],
            'encouragement_phrases': [
                "Ты очень храбрый",
                "У тебя все получится",
                "Я верю в тебя"
            ]
        }


class ComfortProvider:
    """Система предоставления утешения и поддержки"""
    
    def __init__(self):
        self.comfort_strategies = self._load_comfort_strategies()
    
    def _load_comfort_strategies(self) -> Dict:
        """Загружает стратегии утешения"""
        return {
            'breathing_exercises': "Давай подышим вместе глубоко и спокойно",
            'positive_imagery': "Представь себе твое любимое место",
            'grounding_techniques': "Назови 5 вещей, которые ты видишь вокруг"
        }


# Пример использования
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Создаем эмоциональное ядро Кристины
    kristina_emotion_core = EmotionalIntelligenceCore()
    
    # Создаем профиль ребенка
    child_profile = ChildEmotionalProfile(
        child_id="alice_001",
        name="Алиса",
        age=8,
        age_group=AgeGroup.JUNIOR,
        emotional_sensitivity=0.7,
        preferred_communication_style="gentle",
        favorite_activities=["рисование", "чтение сказок", "игры с животными"]
    )
    
    # Симулируем взаимодействие
    interaction_data = {
        'text': "Мне грустно, я скучаю по бабушке...",
        'audio_features': None,  # В реальности - аудио характеристики
        'visual_features': None,  # В реальности - видео анализ
        'context': 'family_conversation'
    }
    
    # Анализируем эмоции
    emotional_context = kristina_emotion_core.analyze_child_emotion(
        interaction_data, child_profile
    )
    
    # Генерируем эмпатичный ответ
    response = kristina_emotion_core.generate_empathic_response(
        emotional_context, child_profile
    )
    
    print("🤗 Анализ эмоционального состояния Алисы:")
    print(f"Основная эмоция: {emotional_context.primary_emotion.value}")
    print(f"Интенсивность: {emotional_context.emotion_intensity:.2f}")
    print(f"Потребности: {', '.join(emotional_context.immediate_needs)}")
    
    print("\n💝 Ответ Кристины:")
    print(f"Сообщение: {response['response_text']}")
    print(f"Тон: {response['tone_instructions']}")
    
    if response['parent_notification']:
        print("\n👨‍👩‍👧‍👦 Рекомендация уведомить родителей о состоянии ребенка")
