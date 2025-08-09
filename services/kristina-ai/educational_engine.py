#!/usr/bin/env python3
"""
Детоверс - Образовательный ИИ-движок Вожатой Кристины
Персонализированное обучение с душой Снегурочки

Этот модуль создает уникальные образовательные опыты,
адаптированные под каждого ребенка с заботой и мудростью.
"""

import random
import math
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any, Callable
from enum import Enum
import logging
from datetime import datetime, timedelta
import numpy as np


class LearningStyle(Enum):
    """Стили обучения детей"""
    VISUAL = "visual"           # Визуальный
    AUDITORY = "auditory"       # Аудиальный  
    KINESTHETIC = "kinesthetic" # Кинестетический
    READING = "reading"         # Чтение/письмо


class LearningObjective(Enum):
    """Образовательные цели"""
    COGNITIVE_DEVELOPMENT = "cognitive_development"     # Когнитивное развитие
    EMOTIONAL_INTELLIGENCE = "emotional_intelligence"  # Эмоциональный интеллект
    CREATIVITY = "creativity"                          # Творчество
    PROBLEM_SOLVING = "problem_solving"                # Решение проблем
    COMMUNICATION = "communication"                    # Коммуникация
    CRITICAL_THINKING = "critical_thinking"            # Критическое мышление
    COLLABORATION = "collaboration"                    # Сотрудничество
    SELF_REGULATION = "self_regulation"               # Саморегуляция


class DifficultyLevel(Enum):
    """Уровни сложности"""
    BEGINNER = "beginner"       # Начинающий
    DEVELOPING = "developing"   # Развивающийся
    PROFICIENT = "proficient"   # Компетентный
    ADVANCED = "advanced"       # Продвинутый
    EXPERT = "expert"          # Эксперт


@dataclass
class LearningProfile:
    """Образовательный профиль ребенка"""
    child_id: str
    learning_styles: Dict[LearningStyle, float]  # Предпочтения в стилях обучения
    interests: List[str]                         # Интересы и увлечения
    strengths: List[str]                         # Сильные стороны
    areas_for_growth: List[str]                  # Области для развития
    attention_span_minutes: int                  # Продолжительность внимания
    preferred_difficulty: DifficultyLevel        # Предпочитаемая сложность
    motivation_factors: List[str]                # Мотивирующие факторы
    learning_history: List[Dict] = field(default_factory=list)


@dataclass
class LearningActivity:
    """Образовательная активность"""
    activity_id: str
    title: str
    description: str
    learning_objectives: List[LearningObjective]
    target_age_range: Tuple[int, int]
    difficulty_level: DifficultyLevel
    estimated_duration_minutes: int
    required_materials: List[str]
    learning_style_alignment: Dict[LearningStyle, float]
    
    # Контент активности
    instructions: List[str]
    content_blocks: List[Dict]
    assessment_criteria: Dict[str, Any]
    follow_up_activities: List[str] = field(default_factory=list)


@dataclass
class LearningSession:
    """Сессия обучения"""
    session_id: str
    child_id: str
    start_time: datetime
    activities: List[LearningActivity]
    session_objectives: List[LearningObjective]
    adaptive_adjustments: List[str] = field(default_factory=list)
    
    # Результаты сессии
    completion_rate: float = 0.0
    engagement_level: float = 0.0
    learning_outcomes: Dict[str, float] = field(default_factory=dict)
    child_feedback: str = ""
    next_session_recommendations: List[str] = field(default_factory=list)


class LearningContentGenerator:
    """
    Генератор образовательного контента
    Создает персонализированные обучающие материалы
    """
    
    def __init__(self):
        self.content_templates = self._load_content_templates()
        self.story_elements = self._load_story_elements()
        self.interactive_elements = self._load_interactive_elements()
        
    def generate_story_based_lesson(self, topic: str, age: int, 
                                  learning_objectives: List[LearningObjective]) -> Dict:
        """Создает урок на основе истории"""
        
        # Выбираем подходящие элементы истории
        story_setting = self._select_age_appropriate_setting(age)
        characters = self._select_relatable_characters(age, topic)
        conflict = self._create_educational_conflict(topic, learning_objectives)
        
        story_structure = {
            'introduction': self._create_story_introduction(characters, story_setting),
            'problem_presentation': self._present_learning_challenge(conflict, topic),
            'guided_exploration': self._create_guided_discovery(topic, learning_objectives),
            'resolution': self._create_satisfying_resolution(topic),
            'reflection': self._create_reflection_questions(learning_objectives)
        }
        
        return {
            'story_content': story_structure,
            'interactive_elements': self._add_interactive_components(age, topic),
            'assessment_opportunities': self._embed_assessment_moments(learning_objectives),
            'extension_activities': self._suggest_follow_up_activities(topic, age)
        }
    
    def generate_interactive_experiment(self, scientific_concept: str, age: int) -> Dict:
        """Создает интерактивный эксперимент"""
        
        experiment_design = {
            'hypothesis_formation': self._guide_hypothesis_creation(scientific_concept, age),
            'materials_exploration': self._introduce_materials_safely(age),
            'step_by_step_procedure': self._create_age_appropriate_steps(scientific_concept, age),
            'observation_prompts': self._create_observation_guides(age),
            'conclusion_drawing': self._guide_conclusion_process(age),
            'real_world_connections': self._connect_to_daily_life(scientific_concept, age)
        }
        
        return {
            'experiment_structure': experiment_design,
            'safety_considerations': self._ensure_age_appropriate_safety(age),
            'adaptation_options': self._provide_difficulty_variations(scientific_concept),
            'documentation_tools': self._suggest_recording_methods(age)
        }
    
    def generate_creative_project(self, creative_domain: str, age: int, 
                                interests: List[str]) -> Dict:
        """Создает творческий проект"""
        
        project_framework = {
            'inspiration_phase': self._provide_inspiring_examples(creative_domain, interests),
            'brainstorming_activities': self._facilitate_idea_generation(age),
            'skill_building_exercises': self._sequence_skill_development(creative_domain, age),
            'creation_process': self._guide_creative_process(creative_domain, age),
            'sharing_opportunities': self._create_safe_sharing_spaces(age),
            'iteration_support': self._encourage_refinement(age)
        }
        
        return {
            'project_structure': project_framework,
            'resource_suggestions': self._recommend_age_appropriate_tools(creative_domain, age),
            'inspiration_gallery': self._curate_inspiring_examples(creative_domain, interests),
            'collaboration_options': self._suggest_peer_collaboration(age)
        }
    
    def _select_age_appropriate_setting(self, age: int) -> str:
        """Выбирает подходящую обстановку для истории"""
        settings_by_age = {
            (3, 6): ['волшебный лес', 'дружелюбная ферма', 'уютный дом'],
            (7, 12): ['школа магии', 'научная лаборатория', 'космическая станция'],
            (13, 16): ['современный город', 'виртуальная реальность', 'экспедиция']
        }
        
        for age_range, settings in settings_by_age.items():
            if age_range[0] <= age <= age_range[1]:
                return random.choice(settings)
        return 'удивительное место'
    
    def _create_educational_conflict(self, topic: str, objectives: List[LearningObjective]) -> str:
        """Создает образовательный конфликт для истории"""
        conflict_templates = {
            LearningObjective.PROBLEM_SOLVING: "персонажи сталкиваются с загадкой, которую нужно решить",
            LearningObjective.CREATIVITY: "героям нужно придумать новый способ сделать что-то",
            LearningObjective.COLLABORATION: "только работая вместе, персонажи могут достичь цели",
            LearningObjective.CRITICAL_THINKING: "героям нужно разобраться, что правда, а что нет"
        }
        
        primary_objective = objectives[0] if objectives else LearningObjective.COGNITIVE_DEVELOPMENT
        return conflict_templates.get(primary_objective, "персонажи учатся чему-то новому")
    
    def _load_content_templates(self) -> Dict:
        """Загружает шаблоны контента"""
        return {
            'story_beginnings': [
                "Жила-была...", "Однажды в далекой стране...", "В одном удивительном месте..."
            ],
            'problem_introductions': [
                "Но вдруг случилось что-то интересное...",
                "И тут перед ними возникла загадка...",
                "Неожиданно они заметили..."
            ],
            'solution_frameworks': [
                "Давайте подумаем вместе...",
                "Что если попробовать...",
                "А может быть, секрет в том, что..."
            ]
        }
    
    def _load_story_elements(self) -> Dict:
        """Загружает элементы для историй"""
        return {
            'characters': {
                'animals': ['умный лисенок', 'любознательная сова', 'храбрый медвежонок'],
                'humans': ['юный изобретатель', 'начинающий волшебник', 'смелый исследователь'],
                'fantasy': ['добрый дракон', 'мудрый единорог', 'веселый гном']
            },
            'magical_objects': ['волшебная книга', 'загадочный кристалл', 'умное зеркало'],
            'settings': ['заколдованная библиотека', 'лаборатория чудес', 'сад знаний']
        }
    
    def _load_interactive_elements(self) -> Dict:
        """Загружает интерактивные элементы"""
        return {
            'questions': [
                "Что думаешь об этом?",
                "Как бы ты поступил?",
                "Что заметил интересного?"
            ],
            'choices': [
                "Выбери путь героя",
                "Реши за персонажа",
                "Предложи свою идею"
            ],
            'activities': [
                "Нарисуй то, что представляешь",
                "Покажи, как это работает",
                "Придумай продолжение"
            ]
        }


class AdaptiveDifficultySystem:
    """
    Система адаптивной сложности
    Автоматически подстраивает сложность под способности ребенка
    """
    
    def __init__(self):
        self.performance_history: Dict[str, List[float]] = {}
        self.difficulty_adjustments: Dict[str, float] = {}
        
    def calculate_optimal_difficulty(self, child_id: str, 
                                   current_performance: float,
                                   learning_objective: LearningObjective) -> DifficultyLevel:
        """Вычисляет оптимальный уровень сложности"""
        
        # Добавляем текущую производительность в историю
        if child_id not in self.performance_history:
            self.performance_history[child_id] = []
        
        self.performance_history[child_id].append(current_performance)
        
        # Анализируем тренд производительности
        recent_performance = self.performance_history[child_id][-5:]  # Последние 5 результатов
        average_performance = sum(recent_performance) / len(recent_performance)
        
        # Определяем зону ближайшего развития (по Выготскому)
        if average_performance > 0.85:
            # Высокая производительность - увеличиваем сложность
            return self._increase_difficulty_level(child_id)
        elif average_performance < 0.6:
            # Низкая производительность - уменьшаем сложность
            return self._decrease_difficulty_level(child_id)
        else:
            # Оптимальная зона - поддерживаем текущий уровень
            return self._maintain_difficulty_level(child_id)
    
    def _increase_difficulty_level(self, child_id: str) -> DifficultyLevel:
        """Повышает уровень сложности"""
        current_adjustment = self.difficulty_adjustments.get(child_id, 0.0)
        self.difficulty_adjustments[child_id] = min(current_adjustment + 0.2, 1.0)
        
        adjustment = self.difficulty_adjustments[child_id]
        if adjustment < 0.2:
            return DifficultyLevel.BEGINNER
        elif adjustment < 0.4:
            return DifficultyLevel.DEVELOPING
        elif adjustment < 0.6:
            return DifficultyLevel.PROFICIENT
        elif adjustment < 0.8:
            return DifficultyLevel.ADVANCED
        else:
            return DifficultyLevel.EXPERT
    
    def _decrease_difficulty_level(self, child_id: str) -> DifficultyLevel:
        """Понижает уровень сложности"""
        current_adjustment = self.difficulty_adjustments.get(child_id, 0.0)
        self.difficulty_adjustments[child_id] = max(current_adjustment - 0.2, -1.0)
        
        adjustment = self.difficulty_adjustments[child_id]
        if adjustment < -0.6:
            return DifficultyLevel.BEGINNER
        elif adjustment < -0.2:
            return DifficultyLevel.DEVELOPING
        elif adjustment < 0.2:
            return DifficultyLevel.PROFICIENT
        elif adjustment < 0.6:
            return DifficultyLevel.ADVANCED
        else:
            return DifficultyLevel.EXPERT
    
    def _maintain_difficulty_level(self, child_id: str) -> DifficultyLevel:
        """Поддерживает текущий уровень сложности"""
        adjustment = self.difficulty_adjustments.get(child_id, 0.0)
        
        if adjustment < -0.4:
            return DifficultyLevel.BEGINNER
        elif adjustment < -0.1:
            return DifficultyLevel.DEVELOPING
        elif adjustment < 0.3:
            return DifficultyLevel.PROFICIENT
        elif adjustment < 0.7:
            return DifficultyLevel.ADVANCED
        else:
            return DifficultyLevel.EXPERT


class PersonalizedLearningEngine:
    """
    Главный движок персонализированного обучения
    Координирует все аспекты образовательного процесса
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Компоненты системы
        self.content_generator = LearningContentGenerator()
        self.difficulty_system = AdaptiveDifficultySystem()
        
        # Базы данных
        self.learning_profiles: Dict[str, LearningProfile] = {}
        self.activity_library: Dict[str, LearningActivity] = {}
        self.session_history: Dict[str, List[LearningSession]] = {}
        
        # Инициализируем библиотеку активностей
        self._initialize_activity_library()
    
    def create_learning_profile(self, child_id: str, age: int, 
                              initial_assessment: Dict) -> LearningProfile:
        """Создает образовательный профиль ребенка"""
        
        # Анализируем стили обучения из оценки
        learning_styles = self._analyze_learning_styles(initial_assessment)
        
        # Извлекаем интересы и мотивацию
        interests = initial_assessment.get('interests', [])
        motivation_factors = initial_assessment.get('motivation', ['praise', 'curiosity'])
        
        # Определяем продолжительность внимания по возрасту
        attention_span = self._calculate_attention_span(age)
        
        profile = LearningProfile(
            child_id=child_id,
            learning_styles=learning_styles,
            interests=interests,
            strengths=initial_assessment.get('strengths', []),
            areas_for_growth=initial_assessment.get('growth_areas', []),
            attention_span_minutes=attention_span,
            preferred_difficulty=DifficultyLevel.DEVELOPING,
            motivation_factors=motivation_factors
        )
        
        self.learning_profiles[child_id] = profile
        return profile
    
    def design_learning_session(self, child_id: str, 
                               session_objectives: List[LearningObjective],
                               available_time_minutes: int) -> LearningSession:
        """Проектирует персонализированную сессию обучения"""
        
        profile = self.learning_profiles.get(child_id)
        if not profile:
            raise ValueError(f"Профиль для ребенка {child_id} не найден")
        
        # Выбираем подходящие активности
        suitable_activities = self._select_activities_for_session(
            profile, session_objectives, available_time_minutes
        )
        
        # Адаптируем активности под ребенка
        personalized_activities = self._personalize_activities(suitable_activities, profile)
        
        # Создаем сессию
        session = LearningSession(
            session_id=f"session_{datetime.now().timestamp()}",
            child_id=child_id,
            start_time=datetime.now(),
            activities=personalized_activities,
            session_objectives=session_objectives
        )
        
        return session
    
    def execute_learning_activity(self, session: LearningSession, 
                                 activity_index: int, 
                                 child_responses: Dict) -> Dict:
        """Выполняет конкретную образовательную активность"""
        
        if activity_index >= len(session.activities):
            raise ValueError("Неверный индекс активности")
        
        activity = session.activities[activity_index]
        profile = self.learning_profiles[session.child_id]
        
        # Адаптируем активность в реальном времени
        adaptive_content = self._adapt_activity_in_real_time(
            activity, child_responses, profile
        )
        
        # Оцениваем прогресс
        progress_assessment = self._assess_learning_progress(
            activity, child_responses, profile
        )
        
        # Обновляем профиль на основе результатов
        self._update_profile_based_on_performance(
            profile, activity, progress_assessment
        )
        
        return {
            'adapted_content': adaptive_content,
            'progress_assessment': progress_assessment,
            'next_steps': self._suggest_next_steps(activity, progress_assessment),
            'encouragement': self._generate_personalized_encouragement(
                profile, progress_assessment
            )
        }
    
    def generate_learning_insights(self, child_id: str, 
                                 time_period_days: int = 7) -> Dict:
        """Генерирует инсайты о прогрессе обучения"""
        
        profile = self.learning_profiles.get(child_id)
        sessions = self.session_history.get(child_id, [])
        
        if not profile or not sessions:
            return {'message': 'Недостаточно данных для анализа'}
        
        # Фильтруем сессии по периоду
        cutoff_date = datetime.now() - timedelta(days=time_period_days)
        recent_sessions = [s for s in sessions if s.start_time >= cutoff_date]
        
        insights = {
            'learning_progress': self._analyze_learning_progress(recent_sessions),
            'engagement_patterns': self._analyze_engagement_patterns(recent_sessions),
            'strength_development': self._track_strength_development(profile, recent_sessions),
            'recommendations': self._generate_learning_recommendations(profile, recent_sessions),
            'celebration_moments': self._identify_celebration_opportunities(recent_sessions)
        }
        
        return insights
    
    def _select_activities_for_session(self, profile: LearningProfile,
                                     objectives: List[LearningObjective],
                                     time_limit: int) -> List[LearningActivity]:
        """Выбирает подходящие активности для сессии"""
        
        suitable_activities = []
        total_time = 0
        
        for activity_id, activity in self.activity_library.items():
            # Проверяем соответствие целям
            if any(obj in activity.learning_objectives for obj in objectives):
                # Проверяем временные ограничения
                if total_time + activity.estimated_duration_minutes <= time_limit:
                    # Проверяем соответствие стилю обучения
                    style_match = self._calculate_style_match(activity, profile)
                    if style_match > 0.5:
                        suitable_activities.append(activity)
                        total_time += activity.estimated_duration_minutes
                        
                        # Ограничиваем количество активностей
                        if len(suitable_activities) >= 3:
                            break
        
        return suitable_activities
    
    def _calculate_style_match(self, activity: LearningActivity, 
                             profile: LearningProfile) -> float:
        """Вычисляет соответствие активности стилю обучения ребенка"""
        
        total_match = 0.0
        total_weight = 0.0
        
        for style, child_preference in profile.learning_styles.items():
            activity_alignment = activity.learning_style_alignment.get(style, 0.0)
            total_match += child_preference * activity_alignment
            total_weight += child_preference
        
        return total_match / total_weight if total_weight > 0 else 0.0
    
    def _personalize_activities(self, activities: List[LearningActivity],
                              profile: LearningProfile) -> List[LearningActivity]:
        """Персонализирует активности под конкретного ребенка"""
        
        personalized = []
        
        for activity in activities:
            # Клонируем активность для персонализации
            personalized_activity = self._clone_activity(activity)
            
            # Адаптируем под интересы
            personalized_activity = self._incorporate_interests(personalized_activity, profile.interests)
            
            # Адаптируем под внимание
            personalized_activity = self._adjust_for_attention_span(
                personalized_activity, profile.attention_span_minutes
            )
            
            # Адаптируем мотивационные элементы
            personalized_activity = self._add_motivation_elements(
                personalized_activity, profile.motivation_factors
            )
            
            personalized.append(personalized_activity)
        
        return personalized
    
    def _analyze_learning_styles(self, assessment: Dict) -> Dict[LearningStyle, float]:
        """Анализирует предпочтения в стилях обучения"""
        
        # В реальной реализации здесь был бы более сложный анализ
        # На основе ответов ребенка, наблюдений и тестов
        
        styles = {
            LearningStyle.VISUAL: 0.3,
            LearningStyle.AUDITORY: 0.2,
            LearningStyle.KINESTHETIC: 0.3,
            LearningStyle.READING: 0.2
        }
        
        # Адаптируем на основе оценки
        if 'prefers_pictures' in assessment:
            styles[LearningStyle.VISUAL] += 0.2
        if 'enjoys_music' in assessment:
            styles[LearningStyle.AUDITORY] += 0.2
        if 'likes_movement' in assessment:
            styles[LearningStyle.KINESTHETIC] += 0.2
        if 'enjoys_reading' in assessment:
            styles[LearningStyle.READING] += 0.2
        
        # Нормализуем
        total = sum(styles.values())
        return {style: score/total for style, score in styles.items()}
    
    def _calculate_attention_span(self, age: int) -> int:
        """Вычисляет ожидаемую продолжительность внимания по возрасту"""
        # Базовая формула: возраст в минутах + 2-5 минут
        base_span = age + random.randint(2, 5)
        return min(base_span, 25)  # Максимум 25 минут для любого возраста
    
    def _initialize_activity_library(self):
        """Инициализирует библиотеку образовательных активностей"""
        
        # Пример активностей (в реальной системе загружались бы из базы данных)
        sample_activities = [
            LearningActivity(
                activity_id="story_math_1",
                title="Математическое приключение в волшебном лесу",
                description="История о зверятах, которые учатся считать грибы",
                learning_objectives=[LearningObjective.COGNITIVE_DEVELOPMENT],
                target_age_range=(5, 8),
                difficulty_level=DifficultyLevel.DEVELOPING,
                estimated_duration_minutes=15,
                required_materials=["картинки", "счетный материал"],
                learning_style_alignment={
                    LearningStyle.VISUAL: 0.8,
                    LearningStyle.AUDITORY: 0.6,
                    LearningStyle.KINESTHETIC: 0.4,
                    LearningStyle.READING: 0.3
                },
                instructions=["Послушай историю", "Посчитай предметы", "Ответь на вопросы"],
                content_blocks=[],
                assessment_criteria={"counting_accuracy": 0.8, "engagement": 0.7}
            ),
            
            LearningActivity(
                activity_id="creative_storytelling_1",
                title="Создай свою сказку",
                description="Творческое упражнение по созданию собственной истории",
                learning_objectives=[LearningObjective.CREATIVITY, LearningObjective.COMMUNICATION],
                target_age_range=(7, 12),
                difficulty_level=DifficultyLevel.PROFICIENT,
                estimated_duration_minutes=20,
                required_materials=["бумага", "карандаши", "воображение"],
                learning_style_alignment={
                    LearningStyle.VISUAL: 0.7,
                    LearningStyle.AUDITORY: 0.8,
                    LearningStyle.KINESTHETIC: 0.5,
                    LearningStyle.READING: 0.9
                },
                instructions=["Выбери героя", "Придумай приключение", "Расскажи историю"],
                content_blocks=[],
                assessment_criteria={"creativity": 0.8, "story_structure": 0.6}
            )
        ]
        
        for activity in sample_activities:
            self.activity_library[activity.activity_id] = activity
    
    def _clone_activity(self, activity: LearningActivity) -> LearningActivity:
        """Создает копию активности для персонализации"""
        # В реальной реализации использовался бы deep copy
        return activity
    
    def _generate_personalized_encouragement(self, profile: LearningProfile,
                                           assessment: Dict) -> str:
        """Генерирует персонализированную поддержку"""
        
        performance = assessment.get('overall_score', 0.5)
        
        if performance > 0.8:
            encouragements = [
                f"Невероятно! Ты проявил настоящий талант!",
                f"Потрясающая работа! Я горжусь твоими достижениями!",
                f"Ты превзошел мои ожидания! Продолжай в том же духе!"
            ]
        elif performance > 0.6:
            encouragements = [
                f"Отличная работа! Ты действительно стараешься!",
                f"Здорово получается! Видно, что ты вкладываешь душу!",
                f"Замечательный прогресс! Ты на правильном пути!"
            ]
        else:
            encouragements = [
                f"Ты молодец, что пытаешься! Это самое главное!",
                f"Не переживай, обучение - это процесс. Ты справишься!",
                f"Каждый шаг важен. Давай попробуем еще раз вместе!"
            ]
        
        return random.choice(encouragements)


# Пример использования
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Создаем образовательный движок
    learning_engine = PersonalizedLearningEngine()
    
    # Создаем профиль ребенка
    assessment = {
        'interests': ['животные', 'космос', 'рисование'],
        'strengths': ['творчество', 'любознательность'],
        'growth_areas': ['математика', 'внимание'],
        'prefers_pictures': True,
        'enjoys_music': True,
        'motivation': ['похвала', 'новые открытия']
    }
    
    profile = learning_engine.create_learning_profile(
        child_id="alice_002",
        age=8,
        initial_assessment=assessment
    )
    
    print("🌟 Создан образовательный профиль:")
    print(f"Интересы: {', '.join(profile.interests)}")
    print(f"Стили обучения: {profile.learning_styles}")
    print(f"Продолжительность внимания: {profile.attention_span_minutes} мин")
    
    # Создаем сессию обучения
    session = learning_engine.design_learning_session(
        child_id="alice_002",
        session_objectives=[LearningObjective.CREATIVITY, LearningObjective.COGNITIVE_DEVELOPMENT],
        available_time_minutes=30
    )
    
    print(f"\n📚 Создана сессия обучения:")
    print(f"Количество активностей: {len(session.activities)}")
    for i, activity in enumerate(session.activities):
        print(f"  {i+1}. {activity.title} ({activity.estimated_duration_minutes} мин)")
    
    # Симулируем выполнение активности
    child_responses = {
        'engagement': 0.8,
        'understanding': 0.7,
        'creativity_shown': True,
        'questions_asked': 2
    }
    
    execution_result = learning_engine.execute_learning_activity(
        session, 0, child_responses
    )
    
    print(f"\n💫 Результат выполнения активности:")
    print(f"Прогресс: {execution_result['progress_assessment']}")
    print(f"Поддержка: {execution_result['encouragement']}")
    
    # Генерируем инсайты
    learning_engine.session_history["alice_002"] = [session]
    insights = learning_engine.generate_learning_insights("alice_002", 7)
    
    print(f"\n🔍 Образовательные инсайты:")
    for key, value in insights.items():
        if key != 'recommendations':
            print(f"{key}: {value}")
        
    print("\n✨ Кристина готова помочь каждому ребенку учиться с радостью!")
