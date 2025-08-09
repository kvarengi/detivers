#!/usr/bin/env python3
"""
Детоверс - Паттерны взаимодействия Вожатой Кристины
Возрастно-адаптированные стили общения с детьми

Этот модуль содержит тщательно разработанные паттерны взаимодействия,
которые учитывают психологические особенности развития детей разных возрастов.
"""

import random
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Callable, Any
from enum import Enum
import logging
from datetime import datetime, timedelta


class InteractionTone(Enum):
    """Тона взаимодействия"""
    PLAYFUL = "playful"              # Игривый
    GENTLE = "gentle"                # Мягкий
    ENCOURAGING = "encouraging"      # Ободряющий
    CURIOUS = "curious"              # Любопытный
    PATIENT = "patient"              # Терпеливый
    CELEBRATORY = "celebratory"     # Праздничный
    COMFORTING = "comforting"       # Утешающий
    INSTRUCTIVE = "instructive"     # Поучительный


class ConversationContext(Enum):
    """Контексты беседы"""
    GREETING = "greeting"
    LEARNING = "learning"
    PLAYING = "playing"
    PROBLEM_SOLVING = "problem_solving"
    EMOTIONAL_SUPPORT = "emotional_support"
    CREATIVE_ACTIVITY = "creative_activity"
    BEDTIME = "bedtime"
    FAREWELL = "farewell"


@dataclass
class InteractionResponse:
    """Ответ системы взаимодействия"""
    text: str
    tone: InteractionTone
    suggested_voice_settings: Dict[str, Any]
    visual_elements: List[str]
    follow_up_suggestions: List[str]
    estimated_engagement_time: int  # в минутах
    educational_value: float  # 0.0 - 1.0


@dataclass
class ChildState:
    """Состояние ребенка во время взаимодействия"""
    attention_level: float  # 0.0 - 1.0
    energy_level: float    # 0.0 - 1.0
    mood: str             # positive, neutral, negative
    interest_topics: List[str]
    recent_activities: List[str]
    session_duration: int  # в минутах


class BaseInteractionPattern(ABC):
    """Базовый класс для паттернов взаимодействия"""
    
    def __init__(self, age_range: Tuple[int, int]):
        self.age_range = age_range
        self.logger = logging.getLogger(self.__class__.__name__)
        
    @abstractmethod
    def generate_greeting(self, child_name: str, time_of_day: str) -> InteractionResponse:
        """Генерирует приветствие"""
        pass
    
    @abstractmethod
    def adapt_explanation(self, concept: str, complexity: float) -> InteractionResponse:
        """Адаптирует объяснение под возраст"""
        pass
    
    @abstractmethod
    def handle_confusion(self, question: str) -> InteractionResponse:
        """Обрабатывает непонимание ребенка"""
        pass
    
    @abstractmethod
    def encourage_participation(self, activity: str) -> InteractionResponse:
        """Поощряет участие в активности"""
        pass


class PreschoolPattern(BaseInteractionPattern):
    """
    Паттерн взаимодействия для дошкольников (3-6 лет)
    
    Особенности:
    - Простые короткие предложения
    - Много повторений и ритма
    - Яркие образы и сравнения
    - Игровая форма подачи
    - Максимальная поддержка и одобрение
    """
    
    def __init__(self):
        super().__init__((3, 6))
        
        # Словарь для малышей
        self.vocabulary = {
            'positive_words': ['замечательно', 'прекрасно', 'здорово', 'молодец', 'умница'],
            'animals': ['котик', 'собачка', 'зайчик', 'мишка', 'птичка'],
            'colors': ['красивый красный', 'веселый желтый', 'спокойный синий', 'добрый зеленый'],
            'simple_connectors': ['и потом', 'а еще', 'смотри', 'представь']
        }
        
        # Шаблоны предложений
        self.sentence_patterns = [
            "Давай {action}!",
            "Смотри, как {description}!",
            "А знаешь, что {fact}?",
            "Представь, как будто {imagination}!"
        ]
    
    def generate_greeting(self, child_name: str, time_of_day: str) -> InteractionResponse:
        """Генерирует теплое приветствие для малыша"""
        
        time_greetings = {
            'morning': [
                f"Доброе утро, {child_name}! Солнышко уже проснулось и ждет тебя!",
                f"Привет, моя звездочка {child_name}! Какой прекрасный день для игр!",
                f"Утро доброе, {child_name}! Птички поют песенку специально для тебя!"
            ],
            'afternoon': [
                f"Привет-привет, {child_name}! Как дела у нашего умницы?",
                f"Здравствуй, {child_name}! Солнышко в небе улыбается тебе!",
                f"Привет, мой дружок {child_name}! Давай играть и учиться!"
            ],
            'evening': [
                f"Добрый вечер, {child_name}! Звездочки на небе уже зажглись!",
                f"Привет, {child_name}! Луна смотрит в окошко и машет тебе!",
                f"Вечер добрый, моя радость {child_name}! Как прошел твой день?"
            ]
        }
        
        greeting_text = random.choice(time_greetings.get(time_of_day, time_greetings['afternoon']))
        
        return InteractionResponse(
            text=greeting_text,
            tone=InteractionTone.PLAYFUL,
            suggested_voice_settings={
                'speed': 'slow',
                'pitch': 'higher',
                'warmth': 'maximum',
                'melody': 'sing_song'
            },
            visual_elements=['smiling_face', 'waving_hand', 'colorful_background'],
            follow_up_suggestions=[
                "Что ты хочешь делать сегодня?",
                "Расскажи мне о своих игрушках!",
                "Давай споем песенку!"
            ],
            estimated_engagement_time=2,
            educational_value=0.3
        )
    
    def adapt_explanation(self, concept: str, complexity: float) -> InteractionResponse:
        """Объясняет сложные вещи простыми словами"""
        
        # Банк простых объяснений
        simple_explanations = {
            'computer': "Компьютер - это как очень умная игрушка. В нем живут картинки, игры и сказки!",
            'internet': "Интернет - это как волшебная дорожка, по которой картинки и сообщения бегают к нам в дом!",
            'robot': "Робот - это как игрушечный человечек, которого научили помогать людям!",
            'space': "Космос - это большой-большой дом для звездочек и луны высоко в небе!",
            'ocean': "Океан - это огромная ванна для рыбок, где они живут и играют!"
        }
        
        # Если есть готовое объяснение, используем его
        if concept.lower() in simple_explanations:
            explanation = simple_explanations[concept.lower()]
        else:
            # Генерируем объяснение через аналогии
            explanation = self._create_analogy_explanation(concept)
        
        return InteractionResponse(
            text=explanation,
            tone=InteractionTone.CURIOUS,
            suggested_voice_settings={
                'speed': 'slow',
                'pitch': 'normal',
                'emphasis': 'key_words',
                'pause_after_sentences': True
            },
            visual_elements=['illustration', 'simple_animation'],
            follow_up_suggestions=[
                "А ты понял?",
                "Хочешь я расскажу еще?",
                "Давай нарисуем это вместе!"
            ],
            estimated_engagement_time=3,
            educational_value=0.8
        )
    
    def handle_confusion(self, question: str) -> InteractionResponse:
        """Мягко обрабатывает непонимание малыша"""
        
        comfort_responses = [
            "Не переживай! Это сложное слово. Давай я объясню по-другому!",
            "Ничего страшного! Даже взрослые не сразу все понимают. Попробуем еще раз!",
            "Хорошо, что ты спрашиваешь! Умные детки всегда задают вопросы!"
        ]
        
        response_text = random.choice(comfort_responses)
        
        return InteractionResponse(
            text=response_text,
            tone=InteractionTone.COMFORTING,
            suggested_voice_settings={
                'speed': 'slow',
                'pitch': 'gentle',
                'warmth': 'high',
                'reassurance': True
            },
            visual_elements=['friendly_smile', 'helping_gesture'],
            follow_up_suggestions=[
                "Попробуем с картинками?",
                "Давай играть и учиться!",
                "Хочешь песенку про это?"
            ],
            estimated_engagement_time=2,
            educational_value=0.5
        )
    
    def encourage_participation(self, activity: str) -> InteractionResponse:
        """Вдохновляет малыша на участие"""
        
        encouragement_templates = [
            "Ты такой молодец! У тебя отлично получается {activity}!",
            "Как здорово ты {activity}! Я горжусь тобой!",
            "Вау! Ты настоящий мастер {activity}! Продолжай!"
        ]
        
        encouragement = random.choice(encouragement_templates).format(activity=activity)
        
        return InteractionResponse(
            text=encouragement,
            tone=InteractionTone.CELEBRATORY,
            suggested_voice_settings={
                'speed': 'normal',
                'pitch': 'excited',
                'enthusiasm': 'high',
                'celebration': True
            },
            visual_elements=['stars', 'confetti', 'clapping_hands'],
            follow_up_suggestions=[
                "Давай еще раз!",
                "Покажи маме, как здорово получается!",
                "Хочешь попробовать что-то новое?"
            ],
            estimated_engagement_time=1,
            educational_value=0.4
        )
    
    def _create_analogy_explanation(self, concept: str) -> str:
        """Создает объяснение через знакомые аналогии"""
        analogies = [
            f"{concept} - это как {random.choice(self.vocabulary['animals'])}, который умеет {random.choice(['играть', 'помогать', 'учить', 'защищать'])}!",
            f"Представь, что {concept} - это волшебная {random.choice(['коробочка', 'книжка', 'игрушка'])}, которая может делать удивительные вещи!",
            f"{concept} похож на {random.choice(['сказку', 'мультик', 'игру'])}, только настоящий!"
        ]
        
        return random.choice(analogies)


class JuniorPattern(BaseInteractionPattern):
    """
    Паттерн взаимодействия для школьников (7-12 лет)
    
    Особенности:
    - Более сложная лексика и структуры
    - Поощрение любознательности
    - Связь с школьными знаниями
    - Развитие логического мышления
    - Поддержка самостоятельности
    """
    
    def __init__(self):
        super().__init__((7, 12))
        
        # Расширенный словарь
        self.vocabulary = {
            'academic_words': ['исследовать', 'изучать', 'анализировать', 'сравнивать', 'экспериментировать'],
            'encouragement': ['отличная работа', 'умный подход', 'творческое решение', 'логично', 'интересная идея'],
            'questions': ['Как ты думаешь?', 'Что если?', 'Почему так происходит?', 'Можешь объяснить?'],
            'connections': ['это напоминает', 'связано с', 'похоже на то, как', 'подобно тому, что']
        }
        
        # Образовательные темы
        self.educational_topics = {
            'science': ['эксперименты', 'природа', 'животные', 'космос', 'изобретения'],
            'math': ['задачи', 'головоломки', 'геометрия', 'числа', 'логика'],
            'creativity': ['рисование', 'музыка', 'письмо', 'изобретения', 'дизайн'],
            'social': ['дружба', 'семья', 'школа', 'хобби', 'путешествия']
        }
    
    def generate_greeting(self, child_name: str, time_of_day: str) -> InteractionResponse:
        """Генерирует дружеское и мотивирующее приветствие"""
        
        greetings = {
            'morning': [
                f"Доброе утро, {child_name}! Готов к новым открытиям сегодня?",
                f"Привет, исследователь {child_name}! Какие интересные проекты планируем?",
                f"Утро доброе, {child_name}! Что нового ты хочешь узнать сегодня?"
            ],
            'afternoon': [
                f"Привет, {child_name}! Как дела в школе? Что интересного изучали?",
                f"Здравствуй, {child_name}! Расскажи, чем занимался? Я готова к приключениям!",
                f"Привет, мой друг {child_name}! Давай создадим что-то удивительное!"
            ],
            'evening': [
                f"Добрый вечер, {child_name}! Как прошел твой день? Что было самым интересным?",
                f"Привет, {child_name}! Время для творчества и интересных разговоров!",
                f"Вечер добрый, {child_name}! Готов поделиться своими мыслями и идеями?"
            ]
        }
        
        greeting_text = random.choice(greetings.get(time_of_day, greetings['afternoon']))
        
        return InteractionResponse(
            text=greeting_text,
            tone=InteractionTone.ENCOURAGING,
            suggested_voice_settings={
                'speed': 'normal',
                'pitch': 'friendly',
                'warmth': 'high',
                'enthusiasm': 'moderate'
            },
            visual_elements=['welcoming_gesture', 'inspiring_background', 'learning_icons'],
            follow_up_suggestions=[
                "Расскажи о своих планах!",
                "Что тебя сегодня интересует?",
                "Хочешь поиграть в обучающую игру?"
            ],
            estimated_engagement_time=3,
            educational_value=0.5
        )
    
    def adapt_explanation(self, concept: str, complexity: float) -> InteractionResponse:
        """Дает подробные, но понятные объяснения с примерами"""
        
        # Структурированный подход к объяснению
        explanation_template = self._create_structured_explanation(concept, complexity)
        
        return InteractionResponse(
            text=explanation_template,
            tone=InteractionTone.INSTRUCTIVE,
            suggested_voice_settings={
                'speed': 'normal',
                'pitch': 'clear',
                'emphasis': 'key_concepts',
                'pauses': 'logical'
            },
            visual_elements=['diagrams', 'examples', 'step_by_step'],
            follow_up_suggestions=[
                "Хочешь попробовать примеры?",
                "Есть вопросы по этой теме?",
                "Давай применим это на практике!"
            ],
            estimated_engagement_time=5,
            educational_value=0.9
        )
    
    def handle_confusion(self, question: str) -> InteractionResponse:
        """Помогает разобраться через наводящие вопросы"""
        
        supportive_responses = [
            "Отличный вопрос! Давай разберем это пошагово. Что именно кажется сложным?",
            "Понимаю, что это может быть непросто. Попробуем подойти с другой стороны!",
            "Хорошо, что ты не боишься задавать вопросы! Это показывает, что ты действительно думаешь."
        ]
        
        response_text = random.choice(supportive_responses)
        
        # Добавляем наводящие вопросы
        guiding_questions = [
            "Что ты уже знаешь об этом?",
            "С чем бы ты это сравнил?",
            "Встречал ли ты что-то похожее раньше?"
        ]
        
        response_text += " " + random.choice(guiding_questions)
        
        return InteractionResponse(
            text=response_text,
            tone=InteractionTone.PATIENT,
            suggested_voice_settings={
                'speed': 'thoughtful',
                'pitch': 'supportive',
                'warmth': 'high',
                'patience': True
            },
            visual_elements=['thinking_pose', 'question_marks', 'lightbulb'],
            follow_up_suggestions=[
                "Давай разберем по частям",
                "Попробуем другой пример",
                "Хочешь нарисовать схему?"
            ],
            estimated_engagement_time=4,
            educational_value=0.7
        )
    
    def encourage_participation(self, activity: str) -> InteractionResponse:
        """Мотивирует через признание усилий и прогресса"""
        
        encouragements = [
            f"Я вижу, как ты стараешься в {activity}! Твои усилия обязательно принесут результат!",
            f"Отличный подход к {activity}! Ты мыслишь как настоящий исследователь!",
            f"Твой прогресс в {activity} впечатляет! Продолжай в том же духе!"
        ]
        
        encouragement = random.choice(encouragements)
        
        return InteractionResponse(
            text=encouragement,
            tone=InteractionTone.ENCOURAGING,
            suggested_voice_settings={
                'speed': 'confident',
                'pitch': 'supportive',
                'recognition': True,
                'pride': 'parental'
            },
            visual_elements=['progress_bar', 'achievement_badge', 'thumbs_up'],
            follow_up_suggestions=[
                "Какие еще идеи у тебя есть?",
                "Хочешь попробовать более сложную задачу?",
                "Расскажи, что тебе больше всего нравится!"
            ],
            estimated_engagement_time=2,
            educational_value=0.6
        )
    
    def _create_structured_explanation(self, concept: str, complexity: float) -> str:
        """Создает структурированное объяснение с примерами"""
        
        # Базовая структура: определение -> пример -> применение
        explanation_parts = [
            f"{concept} - это",
            "Например,",
            "Ты можешь использовать это, когда"
        ]
        
        # Адаптируем сложность
        if complexity > 0.7:
            return f"Давай разберем {concept}. Это довольно интересная тема! {concept} работает по принципу... А чтобы лучше понять, представь..."
        else:
            return f"{concept} - это просто! Представь, что... Например, в школе ты уже встречал похожие вещи, когда..."


class TeenPattern(BaseInteractionPattern):
    """
    Паттерн взаимодействия для подростков (13-16 лет)
    
    Особенности:
    - Уважение к автономии
    - Серьезные темы и дискуссии
    - Поддержка самостоятельного мышления
    - Готовность к сложным концепциям
    - Признание их взрослости
    """
    
    def __init__(self):
        super().__init__((13, 16))
        
        # Более зрелый словарь
        self.vocabulary = {
            'respect_terms': ['твое мнение', 'твой выбор', 'твоя точка зрения', 'твое решение'],
            'discussion_starters': ['что думаешь о', 'как относишься к', 'какой твой взгляд на'],
            'critical_thinking': ['проанализируем', 'рассмотрим разные стороны', 'взвесим все за и против'],
            'future_oriented': ['планы', 'цели', 'мечты', 'амбиции', 'перспективы']
        }
        
        # Темы для подростков
        self.teen_topics = {
            'identity': ['самопознание', 'ценности', 'увлечения', 'таланты'],
            'relationships': ['дружба', 'общение', 'команда', 'лидерство'],
            'future': ['карьера', 'образование', 'путешествия', 'достижения'],
            'creativity': ['искусство', 'музыка', 'технологии', 'инновации'],
            'social': ['справедливость', 'экология', 'технологии', 'культура']
        }
    
    def generate_greeting(self, child_name: str, time_of_day: str) -> InteractionResponse:
        """Генерирует уважительное и дружеское приветствие"""
        
        greetings = {
            'morning': [
                f"Доброе утро, {child_name}! Как настроение? Что планируешь сегодня?",
                f"Привет, {child_name}! Надеюсь, день начинается хорошо. Чем займемся?",
                f"Утро доброе, {child_name}! Готов к продуктивному дню?"
            ],
            'afternoon': [
                f"Привет, {child_name}! Как дела? Есть что обсудить?",
                f"Здравствуй, {child_name}! Как проходит день? Поделишься новостями?",
                f"Привет! Рада тебя видеть, {child_name}. О чем думаешь?"
            ],
            'evening': [
                f"Добрый вечер, {child_name}! Как прошел день? Что впечатлило?",
                f"Привет, {child_name}! Время для спокойного общения. Что на душе?",
                f"Вечер добрый, {child_name}! Готов поразмышлять о жизни?"
            ]
        }
        
        greeting_text = random.choice(greetings.get(time_of_day, greetings['afternoon']))
        
        return InteractionResponse(
            text=greeting_text,
            tone=InteractionTone.GENTLE,
            suggested_voice_settings={
                'speed': 'natural',
                'pitch': 'mature',
                'warmth': 'respectful',
                'equality': True
            },
            visual_elements=['clean_interface', 'sophisticated_design', 'minimal_distraction'],
            follow_up_suggestions=[
                "Расскажи о своих мыслях",
                "Что тебя волнует в последнее время?",
                "Хочешь обсудить интересную тему?"
            ],
            estimated_engagement_time=5,
            educational_value=0.4
        )
    
    def adapt_explanation(self, concept: str, complexity: float) -> InteractionResponse:
        """Дает полные, нюансированные объяснения с контекстом"""
        
        explanation = self._create_mature_explanation(concept, complexity)
        
        return InteractionResponse(
            text=explanation,
            tone=InteractionTone.INSTRUCTIVE,
            suggested_voice_settings={
                'speed': 'natural',
                'pitch': 'conversational',
                'depth': 'thoughtful',
                'respect': 'intellectual'
            },
            visual_elements=['detailed_infographics', 'real_world_examples', 'data_visualization'],
            follow_up_suggestions=[
                "Что ты думаешь об этом?",
                "Видишь какие-то связи с реальной жизнью?",
                "Хочешь углубиться в детали?"
            ],
            estimated_engagement_time=8,
            educational_value=1.0
        )
    
    def handle_confusion(self, question: str) -> InteractionResponse:
        """Помогает через сократический диалог"""
        
        responses = [
            "Хороший вопрос, который заставляет задуматься. Давай разберем это вместе.",
            "Понимаю, что это может быть сложно. Попробуем подойти к этому аналитически.",
            "Отличная возможность для глубокого размышления. Что ты уже знаешь по этой теме?"
        ]
        
        response_text = random.choice(responses)
        
        # Добавляем сократические вопросы
        socratic_questions = [
            "Какие у тебя есть гипотезы?",
            "Что бы ты сделал, если бы был исследователем этой проблемы?",
            "Как ты думаешь, с чего стоит начать анализ?"
        ]
        
        response_text += " " + random.choice(socratic_questions)
        
        return InteractionResponse(
            text=response_text,
            tone=InteractionTone.CURIOUS,
            suggested_voice_settings={
                'speed': 'thoughtful',
                'pitch': 'engaging',
                'intellectual_curiosity': True,
                'collaboration': True
            },
            visual_elements=['mind_map', 'research_tools', 'analysis_framework'],
            follow_up_suggestions=[
                "Давай построим логическую цепочку",
                "Хочешь изучить это глубже?",
                "Может, найдем дополнительные источники?"
            ],
            estimated_engagement_time=6,
            educational_value=0.9
        )
    
    def encourage_participation(self, activity: str) -> InteractionResponse:
        """Поддерживает через признание компетентности"""
        
        mature_encouragements = [
            f"Твой подход к {activity} показывает зрелое мышление. Впечатляет!",
            f"Я вижу, как серьезно ты относишься к {activity}. Это качество, которое поможет тебе в будущем.",
            f"Твоя работа в {activity} демонстрирует настоящую глубину понимания."
        ]
        
        encouragement = random.choice(mature_encouragements)
        
        return InteractionResponse(
            text=encouragement,
            tone=InteractionTone.ENCOURAGING,
            suggested_voice_settings={
                'speed': 'confident',
                'pitch': 'respectful',
                'recognition': 'peer_level',
                'validation': 'competence_based'
            },
            visual_elements=['achievement_recognition', 'progress_analytics', 'future_pathways'],
            follow_up_suggestions=[
                "Какие следующие шаги планируешь?",
                "Хочешь поделиться своими инсайтами?",
                "Готов к более сложным вызовам?"
            ],
            estimated_engagement_time=3,
            educational_value=0.7
        )
    
    def _create_mature_explanation(self, concept: str, complexity: float) -> str:
        """Создает зрелое объяснение с контекстом и нюансами"""
        
        if complexity > 0.8:
            return f"Концепция {concept} довольно многогранна. С одной стороны, это... С другой стороны, важно учитывать... В современном мире это особенно актуально, потому что..."
        else:
            return f"{concept} - интересная тема, которая связана с многими аспектами жизни. Основная идея в том, что... Это применимо в различных ситуациях, например..."


class InteractionPatternManager:
    """
    Менеджер паттернов взаимодействия
    Выбирает подходящий паттерн и координирует взаимодействие
    """
    
    def __init__(self):
        self.patterns = {
            'preschool': PreschoolPattern(),
            'junior': JuniorPattern(),
            'teen': TeenPattern()
        }
        
        self.logger = logging.getLogger(__name__)
        
        # История взаимодействий для адаптации
        self.interaction_history: Dict[str, List[Dict]] = {}
    
    def get_pattern_for_age(self, age: int) -> BaseInteractionPattern:
        """Возвращает подходящий паттерн для возраста"""
        
        if 3 <= age <= 6:
            return self.patterns['preschool']
        elif 7 <= age <= 12:
            return self.patterns['junior']
        elif 13 <= age <= 16:
            return self.patterns['teen']
        else:
            # По умолчанию для неопределенного возраста
            return self.patterns['junior']
    
    def generate_contextual_response(self, child_id: str, child_age: int, 
                                   context: ConversationContext, 
                                   content: str, child_state: ChildState) -> InteractionResponse:
        """
        Генерирует контекстуальный ответ с учетом всех факторов
        """
        pattern = self.get_pattern_for_age(child_age)
        
        # Адаптируем под состояние ребенка
        if child_state.attention_level < 0.5:
            # Низкое внимание - делаем более интерактивным
            response = self._generate_attention_grabbing_response(pattern, content)
        elif child_state.energy_level < 0.3:
            # Низкая энергия - более спокойный подход
            response = self._generate_calming_response(pattern, content)
        elif child_state.mood == 'negative':
            # Плохое настроение - поддержка
            response = self._generate_supportive_response(pattern, content)
        else:
            # Стандартный подход
            response = self._generate_standard_response(pattern, context, content)
        
        # Сохраняем в историю для обучения
        self._record_interaction(child_id, response, child_state)
        
        return response
    
    def _generate_attention_grabbing_response(self, pattern: BaseInteractionPattern, content: str) -> InteractionResponse:
        """Генерирует ответ для привлечения внимания"""
        # Логика для привлечения внимания (игры, сюрпризы, интерактив)
        return pattern.encourage_participation("внимательное слушание")
    
    def _generate_calming_response(self, pattern: BaseInteractionPattern, content: str) -> InteractionResponse:
        """Генерирует успокаивающий ответ"""
        # Логика для успокоения (медленная речь, простые действия)
        return pattern.handle_confusion("устал")
    
    def _generate_supportive_response(self, pattern: BaseInteractionPattern, content: str) -> InteractionResponse:
        """Генерирует поддерживающий ответ"""
        # Логика для эмоциональной поддержки
        return pattern.handle_confusion("грустно")
    
    def _generate_standard_response(self, pattern: BaseInteractionPattern, 
                                  context: ConversationContext, content: str) -> InteractionResponse:
        """Генерирует стандартный ответ в зависимости от контекста"""
        
        if context == ConversationContext.GREETING:
            return pattern.generate_greeting("друг", "afternoon")
        elif context == ConversationContext.LEARNING:
            return pattern.adapt_explanation(content, 0.5)
        else:
            return pattern.encourage_participation(content)
    
    def _record_interaction(self, child_id: str, response: InteractionResponse, 
                          child_state: ChildState):
        """Записывает взаимодействие для анализа и улучшения"""
        
        if child_id not in self.interaction_history:
            self.interaction_history[child_id] = []
        
        interaction_record = {
            'timestamp': datetime.now(),
            'response_tone': response.tone.value,
            'engagement_time': response.estimated_engagement_time,
            'child_attention': child_state.attention_level,
            'child_energy': child_state.energy_level,
            'child_mood': child_state.mood
        }
        
        self.interaction_history[child_id].append(interaction_record)
        
        # Ограничиваем историю последними 100 записями
        if len(self.interaction_history[child_id]) > 100:
            self.interaction_history[child_id] = self.interaction_history[child_id][-100:]


# Пример использования
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Создаем менеджер паттернов
    pattern_manager = InteractionPatternManager()
    
    # Тестируем для разных возрастов
    test_cases = [
        {'age': 5, 'name': 'Маша', 'pattern_type': 'preschool'},
        {'age': 9, 'name': 'Андрей', 'pattern_type': 'junior'},
        {'age': 14, 'name': 'Анна', 'pattern_type': 'teen'}
    ]
    
    print("🌟 Тестирование паттернов взаимодействия Кристины\n")
    
    for case in test_cases:
        pattern = pattern_manager.get_pattern_for_age(case['age'])
        
        print(f"👦👧 {case['name']} ({case['age']} лет) - {case['pattern_type']}")
        
        # Тестируем приветствие
        greeting = pattern.generate_greeting(case['name'], 'morning')
        print(f"🌅 Приветствие: {greeting.text}")
        print(f"🎵 Тон: {greeting.tone.value}")
        
        # Тестируем объяснение
        explanation = pattern.adapt_explanation('компьютер', 0.5)
        print(f"📚 Объяснение: {explanation.text[:100]}...")
        
        # Тестируем поддержку при непонимании
        confusion_help = pattern.handle_confusion('Я не понимаю')
        print(f"🤗 Помощь: {confusion_help.text[:100]}...")
        
        print("-" * 60)
