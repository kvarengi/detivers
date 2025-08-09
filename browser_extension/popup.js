/**
 * Kristina Safe - Popup Script
 * Интерфейс управления расширением
 */

document.addEventListener('DOMContentLoaded', function() {
    // Элементы интерфейса
    const enableToggle = document.getElementById('enableToggle');
    const statusBar = document.getElementById('statusBar');
    const statusText = document.getElementById('statusText');
    const protectionLevel = document.getElementById('protectionLevel');
    const blockedToday = document.getElementById('blockedToday');
    const blockedTotal = document.getElementById('blockedTotal');
    const profileOptions = document.querySelectorAll('.profile-option');
    const askKristinaBtn = document.getElementById('askKristina');
    const parentModeBtn = document.getElementById('parentMode');
    const kristinaChat = document.getElementById('kristinaChat');
    const closeChat = document.getElementById('closeChat');
    const chatInput = document.getElementById('chatInput');
    const sendMessage = document.getElementById('sendMessage');
    const chatMessages = document.getElementById('chatMessages');

    // Загрузка настроек и статистики
    loadSettings();
    loadStats();

    // Обработчики событий
    enableToggle.addEventListener('change', toggleProtection);
    profileOptions.forEach(option => {
        option.addEventListener('click', () => selectProfile(option.dataset.profile));
    });
    askKristinaBtn.addEventListener('click', openKristinaChat);
    parentModeBtn.addEventListener('click', openParentMode);
    closeChat.addEventListener('click', closeKristinaChat);
    sendMessage.addEventListener('click', sendKristinaMessage);
    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendKristinaMessage();
    });

    function loadSettings() {
        chrome.runtime.sendMessage({ action: 'getSettings' }, (settings) => {
            if (settings) {
                enableToggle.checked = settings.isEnabled;
                updateUI(settings);
            }
        });
    }

    function loadStats() {
        chrome.runtime.sendMessage({ action: 'getStats' }, (stats) => {
            if (stats) {
                blockedToday.textContent = stats.blockedToday || 0;
                blockedTotal.textContent = stats.blockedTotal || 0;
            }
        });
    }

    function updateUI(settings) {
        // Обновление статуса
        if (settings.isEnabled) {
            statusBar.classList.remove('disabled');
            statusText.textContent = 'Защита активна';
        } else {
            statusBar.classList.add('disabled');
            statusText.textContent = 'Защита отключена';
        }

        // Обновление уровня защиты
        const levelNames = {
            preschool: 'Дошкольник (3-6 лет)',
            junior: 'Школьник (7-12 лет)',
            teen: 'Подросток (13-16 лет)',
            family: 'Семейный режим'
        };
        protectionLevel.textContent = levelNames[settings.protectionLevel] || 'Семейный режим';

        // Обновление активного профиля
        profileOptions.forEach(option => {
            option.classList.remove('active');
            if (option.dataset.profile === settings.protectionLevel) {
                option.classList.add('active');
            }
        });
    }

    function toggleProtection() {
        const isEnabled = enableToggle.checked;
        
        chrome.runtime.sendMessage({
            action: 'saveSettings',
            settings: { isEnabled: isEnabled }
        }, (response) => {
            if (response.success) {
                loadSettings(); // Перезагружаем UI
                
                // Показываем уведомление
                showNotification(
                    isEnabled ? 'Защита включена! 🛡️' : 'Защита отключена ⚠️',
                    isEnabled ? 'Kristina следит за безопасностью' : 'Ребенок не защищен'
                );
            }
        });
    }

    function selectProfile(profileName) {
        chrome.runtime.sendMessage({
            action: 'saveSettings',
            settings: { protectionLevel: profileName }
        }, (response) => {
            if (response.success) {
                loadSettings(); // Перезагружаем UI
                
                const profileNames = {
                    preschool: 'Дошкольник',
                    junior: 'Школьник',
                    teen: 'Подросток',
                    family: 'Семейный'
                };
                
                showNotification(
                    `Профиль изменен на "${profileNames[profileName]}"`,
                    'Уровень защиты обновлен'
                );
            }
        });
    }

    function openKristinaChat() {
        kristinaChat.style.display = 'flex';
        chatInput.focus();
    }

    function closeKristinaChat() {
        kristinaChat.style.display = 'none';
    }

    function sendKristinaMessage() {
        const message = chatInput.value.trim();
        if (!message) return;

        // Добавляем сообщение пользователя
        addMessage(message, 'user');
        chatInput.value = '';

        // Отправляем запрос к Kristina AI
        chrome.runtime.sendMessage({
            action: 'kristinaAdvice',
            question: message
        }, (response) => {
            if (response && response.advice) {
                addMessage(response.advice, 'kristina');
            } else {
                addMessage('Извини, я не смогла понять твой вопрос. Попробуй спросить о безопасности в интернете! 💙', 'kristina');
            }
        });
    }

    function addMessage(text, sender) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        messageDiv.textContent = text;
        
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function openParentMode() {
        // Простая проверка пароля (в реальной версии - более безопасная)
        const password = prompt('Введите родительский пароль:');
        
        if (password === 'parent123' || password === '') { // По умолчанию пустой пароль
            // Открываем страницу настроек
            chrome.tabs.create({ url: chrome.extension.getURL('options.html') });
        } else {
            alert('Неверный пароль!');
        }
    }

    function showNotification(title, message) {
        // Создаем временное уведомление в интерфейсе
        const notification = document.createElement('div');
        notification.style.cssText = `
            position: fixed;
            top: 10px;
            left: 10px;
            right: 10px;
            background: #4CAF50;
            color: white;
            padding: 10px;
            border-radius: 8px;
            font-size: 12px;
            z-index: 1001;
            text-align: center;
        `;
        notification.innerHTML = `<strong>${title}</strong><br>${message}`;
        
        document.body.appendChild(notification);
        
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 3000);
    }

    // Обновление статистики каждые 5 секунд
    setInterval(loadStats, 5000);
});
