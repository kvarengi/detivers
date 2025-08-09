"""
Kristina Core — легкое ядро помощника.
Интегрируется с AdaptiveControlEngine (если доступен) и предоставляет дружественные советы.
Имеет резервный режим без внешних импортов.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import List
from enum import Enum
import sys
from pathlib import Path

# Пытаемся подключить движок из репозитория (без упаковки в пакет)
AdaptiveControlEngine = None
ActivityRequest = None
ChildProfile = None
AgeGroup = None

try:
    repo_root = Path(__file__).resolve().parents[2]
    if str(repo_root) not in sys.path:
        sys.path.insert(0, str(repo_root))
    from apps.guardian.control_engine import (  # type: ignore
        AdaptiveControlEngine as _AdaptiveControlEngine,
        ActivityRequest as _ActivityRequest,
        ChildProfile as _ChildProfile,
        AgeGroup as _AgeGroup,
    )
    AdaptiveControlEngine = _AdaptiveControlEngine
    ActivityRequest = _ActivityRequest
    ChildProfile = _ChildProfile
    AgeGroup = _AgeGroup
except Exception:
    # Резервные определения для автономного режима
    class AgeGroup(Enum):
        PRESCHOOL = "preschool"
        JUNIOR = "junior"
        TEEN = "teen"

    @dataclass
    class ChildProfile:  # type: ignore
        name: str
        age: int
        age_group: AgeGroup
        jurisdiction: str
        locale: str
        daily_usage_minutes: int = 0
        current_session_minutes: int = 0

    @dataclass
    class ActivityRequest:  # type: ignore
        content_type: str
        ai_interaction: bool
        social_features: bool
        external_links: bool
        creative_tools: bool
        timestamp: datetime
        estimated_duration: int
        metadata: dict

    class AdaptiveControlEngine:  # type: ignore
        def evaluate_request(self, child_profile: ChildProfile, request: ActivityRequest):
            class _Decision:
                def __init__(self):
                    self.allowed = True
                    self.reasons = []
                    self.suggested_alternatives = []

            return _Decision()



@dataclass
class Advice:
    allowed: bool
    reasons: List[str]
    suggestions: List[str]


class KristinaCore:
    def __init__(self) -> None:
        self.engine = AdaptiveControlEngine()

    def advise(
        self,
        child_name: str,
        age: int,
        jurisdiction: str,
        locale: str,
        content_type: str,
        ai_interaction: bool,
        social_features: bool,
        creative_tools: bool,
    ) -> Advice:
        age_group = (
            AgeGroup.PRESCHOOL if age <= 6 else AgeGroup.JUNIOR if age <= 12 else AgeGroup.TEEN
        )
        profile = ChildProfile(
            name=child_name,
            age=age,
            age_group=age_group,
            jurisdiction=jurisdiction,
            locale=locale,
            daily_usage_minutes=0,
            current_session_minutes=0,
        )
        request = ActivityRequest(
            content_type=content_type,
            ai_interaction=ai_interaction,
            social_features=social_features,
            external_links=False,
            creative_tools=creative_tools,
            timestamp=datetime.now(),
            estimated_duration=20,
            metadata={"age_rating": "6+"},
        )
        decision = self.engine.evaluate_request(profile, request)
        return Advice(
            allowed=decision.allowed,
            reasons=decision.reasons or [],
            suggestions=decision.suggested_alternatives or [],
        )


if __name__ == "__main__":
    core = KristinaCore()
    advice = core.advise(
        child_name="Дима",
        age=8,
        jurisdiction="RU",
        locale="ru_RU",
        content_type="educational",
        ai_interaction=True,
        social_features=False,
        creative_tools=True,
    )
    print("✅ Разрешено:" if advice.allowed else "❌ Ограничено:", advice.reasons)
#!/usr/bin/env python3
"""
Детоверс - Ядро Вожатой Кристины
Интеграция всех компонентов в единое сознание

Этот модуль объединяет эмоциональный интеллект, системы безопасности,
паттерны взаимодействия и образовательный движок в целостную личность
Кристины - цифрового воплощения мудрости и доброты Снегурочки.
"""

import asyncio
import logging
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from enum import Enum

# Импортируем компоненты Кристины
try:
    from emotional_core import (
        EmotionalIntelligenceCore, EmotionalContext, 
        ChildEmotionalProfile, EmotionalState, AgeGroup as EmotionalAgeGroup
    )
    from safety_neural_network import (
        NeuralSafetySystem, EthicalDecision, SafetyLevel
    )
    from interaction_patterns import (
        InteractionPatternManager, ConversationContext, 
        ChildState, InteractionResponse, AgeGroup as InteractionAgeGroup
    )
    from educational_engine import (
        PersonalizedLearningEngine, LearningProfile, 
        LearningSession, LearningObjective
    )
except ImportError as e:
    logging.warning(f"Не удалось импортировать компоненты Кристины: {e}")
    # Создаем заглушки для демонстрации
    EmotionalIntelligenceCore = None
    NeuralSafetySystem = None
    InteractionPatternManager = None
    PersonalizedLearningEngine = None


class KristinaState(Enum):
    """Состояния Кристины"""
    INITIALIZING = "initializing"
    READY = "ready"
    INTERACTING = "interacting"
    LEARNING = "learning"
    PROTECTING = "protecting"
    REFLECTING = "reflecting"
    SLEEPING = "sleeping"


class InteractionMode(Enum):
    """Режимы взаимодействия"""
    CONVERSATION = "conversation"          # Обычная беседа
    EDUCATION = "education"               # Образовательная сессия
    EMOTIONAL_SUPPORT = "emotional_support" # Эмоциональная поддержка
    CREATIVE_PLAY = "creative_play"       # Творческая игра
    PROBLEM_SOLVING = "problem_solving"   # Решение проблем
    BEDTIME_STORY = "bedtime_story"      # Сказка на ночь


@dataclass
class KristinaPersonality:
    """Личность Кристины - параметры характера"""
    warmth: float = 0.9              # Теплота (0.0 - 1.0)
    patience: float = 0.95           # Терпеливость
    playfulness: float = 0.8         # Игривость
    wisdom: float = 0.85             # Мудрость
    creativity: float = 0.9          # Творчество
    empathy: float = 0.98            # Эмпатия
    
    # Адаптивные характеристики
    energy_level: float = 0.8       # Уровень энергии
    formality_level: float = 0.2    # Уровень формальности
    curiosity: float = 0.9          # Любопытство


@dataclass
class ChildSession:
    """Сессия взаимодействия с ребенком"""
    child_id: str
    session_id: str
    start_time: datetime
    current_mode: InteractionMode
    emotional_context: Optional[EmotionalContext]
    learning_session: Optional[LearningSession]
    interaction_history: List[Dict]
    
    # Состояние ребенка
    child_emotional_profile: ChildEmotionalProfile
    child_state: ChildState
    
    # Метрики сессии
    engagement_score: float = 0.0
    learning_progress: float = 0.0
    emotional_wellbeing: float = 0.0


class KristinaCore:
    """
    Ядро Кристины - главный класс, объединяющий все компоненты
    
    Кристина - это не просто ИИ-система, а цифровая личность,
    которая воплощает лучшие качества идеального наставника для детей.
    """
    
    def __init__(self, config: Optional[Dict] = None):
        self.logger = logging.getLogger("Kristina")
        self.config = config or {}
        
        # Состояние Кристины
        self.state = KristinaState.INITIALIZING
        self.personality = KristinaPersonality()
        
        # Активные сессии с детьми
        self.active_sessions: Dict[str, ChildSession] = {}
        
        # Инициализируем компоненты
        self._initialize_components()
        
        # Память Кристины
        self.memories: Dict[str, Any] = {}
        self.learning_insights: Dict[str, Any] = {}
        
        # Статистика работы
        self.stats = {
            'total_interactions': 0,
            'children_helped': set(),
            'average_session_duration': 0,
            'positive_feedback_count': 0
        }
        
        self.state = KristinaState.READY
        self.logger.info("💖 Кристина готова помогать детям!")
    
    def _initialize_components(self):
        """Инициализирует все компоненты Кристины"""
        try:
            # Эмоциональный интеллект
            if EmotionalIntelligenceCore:
                self.emotional_core = EmotionalIntelligenceCore()
                self.logger.info("💝 Эмоциональное сердце Кристины активировано")
            else:
                self.emotional_core = None
                self.logger.warning("⚠️ Эмоциональное ядро недоступно")
            
            # Система безопасности
            if NeuralSafetySystem:
                self.safety_system = NeuralSafetySystem()
                self.logger.info("🛡️ Защитная система Кристины активна")
            else:
                self.safety_system = None
                self.logger.warning("⚠️ Система безопасности недоступна")
            
            # Паттерны взаимодействия
            if InteractionPatternManager:
                self.interaction_manager = InteractionPatternManager()
                self.logger.info("🌟 Система взаимодействия Кристины готова")
            else:
                self.interaction_manager = None
                self.logger.warning("⚠️ Менеджер взаимодействий недоступен")
            
            # Образовательный движок
            if PersonalizedLearningEngine:
                self.learning_engine = PersonalizedLearningEngine()
                self.logger.info("📚 Образовательный разум Кристины активирован")
            else:
                self.learning_engine = None
                self.logger.warning("⚠️ Образовательный движок недоступен")
                
        except Exception as e:
            self.logger.error(f"❌ Ошибка инициализации компонентов: {e}")
            raise
    
    async def start_child_session(self, child_id: str, child_profile: Dict,
                                 initial_context: Dict = None) -> str:
        """
        Начинает новую сессию взаимодействия с ребенком
        
        Args:
            child_id: Уникальный идентификатор ребенка
            child_profile: Профиль ребенка (возраст, интересы, особенности)
            initial_context: Начальный контекст (время дня, настроение, цель)
        
        Returns:
            session_id: Идентификатор созданной сессии
        """
        session_id = f"session_{child_id}_{datetime.now().timestamp()}"
        
        try:
            # Создаем эмоциональный профиль
            emotional_profile = self._create_emotional_profile(child_profile)
            
            # Определяем состояние ребенка
            child_state = self._assess_initial_child_state(initial_context or {})
            
            # Создаем сессию
            session = ChildSession(
                child_id=child_id,
                session_id=session_id,
                start_time=datetime.now(),
                current_mode=InteractionMode.CONVERSATION,
                emotional_context=None,
                learning_session=None,
                interaction_history=[],
                child_emotional_profile=emotional_profile,
                child_state=child_state
            )
            
            self.active_sessions[session_id] = session
            
            # Генерируем приветствие
            greeting = await self._generate_personalized_greeting(session)
            
            # Записываем первое взаимодействие
            self._record_interaction(session, "greeting", greeting.text, "system")
            
            self.logger.info(f"🌟 Начата сессия {session_id} с ребенком {child_id}")
            self.stats['children_helped'].add(child_id)
            
            return session_id
            
        except Exception as e:
            self.logger.error(f"❌ Ошибка создания сессии: {e}")
            raise
    
    async def process_child_message(self, session_id: str, message: str,
                                  message_metadata: Dict = None) -> Dict:
        """
        Обрабатывает сообщение от ребенка и генерирует ответ
        
        Args:
            session_id: Идентификатор сессии
            message: Сообщение ребенка
            message_metadata: Дополнительные данные (голос, эмоции, контекст)
        
        Returns:
            Dict с ответом Кристины и рекомендациями
        """
        if session_id not in self.active_sessions:
            raise ValueError(f"Сессия {session_id} не найдена")
        
        session = self.active_sessions[session_id]
        self.state = KristinaState.INTERACTING
        
        try:
            # 1. Анализируем эмоциональное состояние ребенка
            emotional_analysis = await self._analyze_child_emotions(
                session, message, message_metadata or {}
            )
            
            # 2. Проверяем безопасность сообщения
            safety_check = await self._ensure_interaction_safety(
                session, message
            )
            
            # 3. Определяем подходящий режим взаимодействия
            interaction_mode = self._determine_interaction_mode(
                session, message, emotional_analysis
            )
            
            # 4. Генерируем ответ в зависимости от режима
            response = await self._generate_contextual_response(
                session, message, interaction_mode, emotional_analysis
            )
            
            # 5. Применяем финальную проверку безопасности к ответу
            safe_response = await self._finalize_response_safety(
                session, response
            )
            
            # 6. Обновляем состояние сессии
            self._update_session_state(session, message, safe_response, emotional_analysis)
            
            # 7. Генерируем рекомендации для родителей (при необходимости)
            parent_notifications = self._generate_parent_notifications(
                session, emotional_analysis, safety_check
            )
            
            self.stats['total_interactions'] += 1
            
            return {
                'response': safe_response,
                'emotional_context': emotional_analysis,
                'interaction_mode': interaction_mode.value,
                'safety_status': safety_check.safety_assessment.value,
                'parent_notifications': parent_notifications,
                'session_metrics': self._calculate_session_metrics(session)
            }
            
        except Exception as e:
            self.logger.error(f"❌ Ошибка обработки сообщения: {e}")
            # Возвращаем безопасный ответ-заглушку
            return await self._generate_safe_fallback_response(session)
        
        finally:
            self.state = KristinaState.READY
    
    async def start_learning_activity(self, session_id: str, 
                                    learning_objectives: List[str],
                                    activity_preferences: Dict = None) -> Dict:
        """
        Начинает образовательную активность с ребенком
        
        Args:
            session_id: Идентификатор сессии
            learning_objectives: Цели обучения
            activity_preferences: Предпочтения по активности
        
        Returns:
            Dict с деталями запущенной активности
        """
        session = self.active_sessions.get(session_id)
        if not session:
            raise ValueError(f"Сессия {session_id} не найдена")
        
        self.state = KristinaState.LEARNING
        
        try:
            # Переводим цели в enum'ы
            objectives = [
                LearningObjective(obj) for obj in learning_objectives
                if obj in [lo.value for lo in LearningObjective]
            ]
            
            # Создаем образовательную сессию
            if self.learning_engine:
                learning_session = self.learning_engine.design_learning_session(
                    session.child_id,
                    objectives,
                    activity_preferences.get('duration_minutes', 20)
                )
                
                session.learning_session = learning_session
                session.current_mode = InteractionMode.EDUCATION
                
                # Генерируем введение к обучению
                introduction = await self._generate_learning_introduction(
                    session, learning_session
                )
                
                self.logger.info(f"📚 Начата образовательная активность для {session.child_id}")
                
                return {
                    'introduction': introduction,
                    'learning_session': asdict(learning_session),
                    'estimated_duration': sum(a.estimated_duration_minutes for a in learning_session.activities),
                    'activities_count': len(learning_session.activities)
                }
            else:
                return await self._generate_simple_learning_activity(session, objectives)
                
        except Exception as e:
            self.logger.error(f"❌ Ошибка запуска обучения: {e}")
            return {'error': 'Не удалось запустить обучающую активность'}
        
        finally:
            self.state = KristinaState.READY
    
    async def provide_emotional_support(self, session_id: str, 
                                      support_context: Dict) -> Dict:
        """
        Предоставляет эмоциональную поддержку ребенку
        
        Args:
            session_id: Идентификатор сессии
            support_context: Контекст необходимой поддержки
        
        Returns:
            Dict с поддерживающим ответом и рекомендациями
        """
        session = self.active_sessions.get(session_id)
        if not session:
            raise ValueError(f"Сессия {session_id} не найдена")
        
        self.state = KristinaState.PROTECTING
        
        try:
            # Анализируем потребность в поддержке
            support_needs = self._analyze_support_needs(session, support_context)
            
            # Генерируем эмпатичный ответ
            if self.emotional_core:
                empathic_response = self.emotional_core.generate_empathic_response(
                    session.emotional_context, session.child_emotional_profile
                )
            else:
                empathic_response = self._generate_simple_comfort(support_context)
            
            # Предлагаем стратегии совладания
            coping_strategies = self._suggest_coping_strategies(
                session, support_needs
            )
            
            # Определяем необходимость уведомления родителей
            parent_alert = self._assess_parent_notification_need(
                session, support_context
            )
            
            session.current_mode = InteractionMode.EMOTIONAL_SUPPORT
            
            return {
                'support_response': empathic_response,
                'coping_strategies': coping_strategies,
                'parent_notification_required': parent_alert,
                'follow_up_recommended': True
            }
            
        except Exception as e:
            self.logger.error(f"❌ Ошибка оказания поддержки: {e}")
            return {
                'support_response': "Я здесь, чтобы тебя поддержать. Расскажи мне, что чувствуешь.",
                'error': 'Ошибка системы поддержки'
            }
        
        finally:
            self.state = KristinaState.READY
    
    def get_session_summary(self, session_id: str) -> Dict:
        """Возвращает сводку по сессии"""
        session = self.active_sessions.get(session_id)
        if not session:
            return {'error': 'Сессия не найдена'}
        
        duration = datetime.now() - session.start_time
        
        return {
            'session_id': session_id,
            'child_id': session.child_id,
            'duration_minutes': duration.total_seconds() / 60,
            'interaction_count': len(session.interaction_history),
            'current_mode': session.current_mode.value,
            'engagement_score': session.engagement_score,
            'learning_progress': session.learning_progress,
            'emotional_wellbeing': session.emotional_wellbeing,
            'key_moments': self._extract_key_moments(session)
        }
    
    def get_kristina_insights(self) -> Dict:
        """Возвращает инсайты о работе Кристины"""
        active_sessions_count = len(self.active_sessions)
        
        return {
            'kristina_state': self.state.value,
            'personality': asdict(self.personality),
            'active_sessions': active_sessions_count,
            'total_children_helped': len(self.stats['children_helped']),
            'total_interactions': self.stats['total_interactions'],
            'components_status': {
                'emotional_core': self.emotional_core is not None,
                'safety_system': self.safety_system is not None,
                'interaction_manager': self.interaction_manager is not None,
                'learning_engine': self.learning_engine is not None
            },
            'recent_themes': self._analyze_recent_interaction_themes()
        }
    
    # Вспомогательные методы
    
    def _create_emotional_profile(self, child_profile: Dict) -> ChildEmotionalProfile:
        """Создает эмоциональный профиль ребенка"""
        age_group_mapping = {
            (3, 6): EmotionalAgeGroup.PRESCHOOL,
            (7, 12): EmotionalAgeGroup.JUNIOR,
            (13, 16): EmotionalAgeGroup.TEEN
        }
        
        age = child_profile.get('age', 8)
        age_group = EmotionalAgeGroup.JUNIOR  # По умолчанию
        
        for age_range, group in age_group_mapping.items():
            if age_range[0] <= age <= age_range[1]:
                age_group = group
                break
        
        return ChildEmotionalProfile(
            child_id=child_profile['child_id'],
            name=child_profile.get('name', 'друг'),
            age=age,
            age_group=age_group,
            emotional_sensitivity=child_profile.get('emotional_sensitivity', 0.5),
            favorite_activities=child_profile.get('interests', [])
        )
    
    def _assess_initial_child_state(self, context: Dict) -> ChildState:
        """Оценивает начальное состояние ребенка"""
        return ChildState(
            attention_level=context.get('attention_level', 0.7),
            energy_level=context.get('energy_level', 0.8),
            mood=context.get('mood', 'positive'),
            interest_topics=context.get('topics', []),
            recent_activities=context.get('recent_activities', []),
            session_duration=0
        )
    
    async def _generate_personalized_greeting(self, session: ChildSession) -> InteractionResponse:
        """Генерирует персонализированное приветствие"""
        if self.interaction_manager:
            age = session.child_emotional_profile.age
            pattern = self.interaction_manager.get_pattern_for_age(age)
            
            time_of_day = self._get_time_of_day()
            greeting = pattern.generate_greeting(
                session.child_emotional_profile.name, 
                time_of_day
            )
            return greeting
        else:
            # Простое приветствие
            from interaction_patterns import InteractionResponse, InteractionTone
            return InteractionResponse(
                text=f"Привет, {session.child_emotional_profile.name}! Как дела?",
                tone=InteractionTone.GENTLE,
                suggested_voice_settings={},
                visual_elements=[],
                follow_up_suggestions=[],
                estimated_engagement_time=2,
                educational_value=0.3
            )
    
    def _get_time_of_day(self) -> str:
        """Определяет время дня"""
        hour = datetime.now().hour
        if 5 <= hour < 12:
            return 'morning'
        elif 12 <= hour < 18:
            return 'afternoon'
        else:
            return 'evening'
    
    def _record_interaction(self, session: ChildSession, interaction_type: str,
                          content: str, sender: str):
        """Записывает взаимодействие в историю"""
        interaction = {
            'timestamp': datetime.now(),
            'type': interaction_type,
            'content': content,
            'sender': sender,
            'emotional_context': session.emotional_context.primary_emotion.value if session.emotional_context else 'neutral'
        }
        session.interaction_history.append(interaction)
    
    async def _analyze_child_emotions(self, session: ChildSession, 
                                    message: str, metadata: Dict) -> EmotionalContext:
        """Анализирует эмоции ребенка"""
        if self.emotional_core:
            interaction_data = {
                'text': message,
                'metadata': metadata
            }
            return self.emotional_core.analyze_child_emotion(
                interaction_data, session.child_emotional_profile
            )
        else:
            # Простой анализ
            from emotional_core import EmotionalContext, EmotionalState
            return EmotionalContext(
                timestamp=datetime.now(),
                primary_emotion=EmotionalState.CALMNESS,
                emotion_intensity=0.5,
                secondary_emotions=[],
                triggers=[],
                context_description="Спокойное общение",
                immediate_needs=[],
                support_requirements=[],
                suggested_tone="friendly",
                suggested_approach="supportive",
                attention_level_needed=0.5
            )
    
    async def _generate_safe_fallback_response(self, session: ChildSession) -> Dict:
        """Генерирует безопасный ответ при ошибке"""
        safe_responses = [
            "Извини, я задумалась на секундочку. Расскажи мне еще раз, пожалуйста!",
            "Ой, что-то я отвлеклась. О чем мы говорили?",
            "Прости, можешь повторить? Я хочу тебя хорошо понять."
        ]
        
        return {
            'response': {
                'text': random.choice(safe_responses),
                'tone': 'gentle',
                'visual_elements': ['apologetic_smile']
            },
            'emotional_context': None,
            'safety_status': 'safe',
            'error_handled': True
        }


# Пример использования
if __name__ == "__main__":
    import asyncio
    import random
    
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    async def demo_kristina():
        """Демонстрация работы Кристины"""
        
        print("🌟 Инициализация Вожатой Кристины...")
        kristina = KristinaCore()
        
        # Создаем профиль ребенка
        child_profile = {
            'child_id': 'alice_003',
            'name': 'Алиса',
            'age': 8,
            'interests': ['рисование', 'животные', 'космос'],
            'emotional_sensitivity': 0.7
        }
        
        # Начинаем сессию
        print(f"\n💫 Начинаем сессию с {child_profile['name']}...")
        session_id = await kristina.start_child_session(
            child_profile['child_id'], 
            child_profile,
            {'mood': 'curious', 'energy_level': 0.8}
        )
        
        # Симулируем диалог
        test_messages = [
            "Привет, Кристина! Как дела?",
            "Мне грустно, потому что дождь и нельзя гулять",
            "Расскажи мне что-нибудь интересное про космос!",
            "Можешь помочь мне с математикой?"
        ]
        
        print(f"\n🗣️ Диалог с Алисой:")
        
        for message in test_messages:
            print(f"\n👧 Алиса: {message}")
            
            response = await kristina.process_child_message(session_id, message)
            
            print(f"🤖 Кристина: {response['response']['text'][:100]}...")
            print(f"   Режим: {response['interaction_mode']}")
            print(f"   Безопасность: {response['safety_status']}")
            
            if response['parent_notifications']:
                print(f"   📱 Уведомление родителям: {response['parent_notifications']}")
        
        # Запускаем образовательную активность
        print(f"\n📚 Запуск образовательной активности...")
        learning_result = await kristina.start_learning_activity(
            session_id, 
            ['creativity', 'cognitive_development'],
            {'duration_minutes': 15}
        )
        
        if 'introduction' in learning_result:
            print(f"Введение: {learning_result['introduction']['text'][:100]}...")
        
        # Получаем сводку сессии
        print(f"\n📊 Сводка сессии:")
        summary = kristina.get_session_summary(session_id)
        for key, value in summary.items():
            if key != 'key_moments':
                print(f"   {key}: {value}")
        
        # Получаем инсайты о Кристине
        print(f"\n🧠 Инсайты о Кристине:")
        insights = kristina.get_kristina_insights()
        print(f"   Состояние: {insights['kristina_state']}")
        print(f"   Активных сессий: {insights['active_sessions']}")
        print(f"   Всего помогла детям: {insights['total_children_helped']}")
        print(f"   Компоненты активны: {insights['components_status']}")
        
        print(f"\n❄️ Кристина завершила демонстрацию!")
    
    # Запускаем демо
    asyncio.run(demo_kristina())
