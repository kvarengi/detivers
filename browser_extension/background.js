/**
 * Kristina Safe - Background script
 * Основной модуль защиты для Яндекс Браузера
 */

// Настройки по умолчанию
const DEFAULT_SETTINGS = {
  isEnabled: true,
  protectionLevel: 'family', // preschool, junior, teen, family
  blockAds: true,
  blockMalware: true,
  blockAdult: true,
  safeSearch: true,
  timeRestrictions: false,
  parentPassword: '',
  childAge: 8,
  allowedSites: [],
  blockedSites: []
};

// Списки заблокированных доменов по категориям
const BLOCKED_DOMAINS = {
  adult: [
    'pornhub.com', 'xhamster.com', 'xvideos.com', 'youporn.com',
    'redtube.com', 'tube8.com', 'spankbang.com', 'eporner.com'
  ],
  gambling: [
    'casino.com', 'bet365.com', 'pokerstars.com', 'vulkan.com',
    'parimatch.com', 'fonbet.com', 'leon.ru', '1xbet.com'
  ],
  malware: [
    'malware-site.com', 'phishing-bank.com', 'fake-antivirus.com',
    'scam-site.org', 'virus-download.net'
  ],
  social_risky: [
    'chatroulette.com', 'omegle.com', 'anonymous-chat.com'
  ],
  drugs: [
    'drug-market.com', 'illegal-substances.org'
  ]
};

// Возрастные профили
const AGE_PROFILES = {
  preschool: { // 3-6 лет
    blockAll: ['adult', 'gambling', 'malware', 'social_risky', 'drugs'],
    allowedDomains: ['youtube.com/kids', 'детский-сайт.рф', 'raskraska.com'],
    searchRestriction: 'strict'
  },
  junior: { // 7-12 лет  
    blockAll: ['adult', 'gambling', 'malware', 'drugs'],
    allowedDomains: ['youtube.com', 'википедия.рф', 'scratch.mit.edu'],
    searchRestriction: 'moderate'
  },
  teen: { // 13-16 лет
    blockAll: ['adult', 'gambling', 'malware'],
    allowedDomains: ['*'],
    searchRestriction: 'basic'
  },
  family: { // семейный
    blockAll: ['malware'],
    allowedDomains: ['*'],
    searchRestriction: 'basic'
  }
};

// Статистика
let stats = {
  blockedToday: 0,
  blockedTotal: 0,
  lastBlocked: null,
  sessionsToday: 0
};

// Инициализация расширения
chrome.runtime.onInstalled.addListener(() => {
  console.log('🛡️ Kristina Safe установлена!');
  
  // Загружаем настройки
  chrome.storage.sync.get(DEFAULT_SETTINGS, (settings) => {
    console.log('Настройки загружены:', settings);
    
    // Показываем приветственное уведомление
    chrome.notifications.create({
      type: 'basic',
      iconUrl: 'icons/kristina-48.png',
      title: 'Kristina Safe активирована!',
      message: 'Ваш ребенок теперь защищен в интернете 💙'
    });
  });
});

// Проверка URL на безопасность
function isUrlBlocked(url, settings) {
  try {
    const domain = new URL(url).hostname.toLowerCase();
    const profile = AGE_PROFILES[settings.protectionLevel];
    
    // Проверяем пользовательские заблокированные сайты
    if (settings.blockedSites.some(site => domain.includes(site.toLowerCase()))) {
      return { blocked: true, reason: 'Заблокировано родителями', category: 'custom' };
    }
    
    // Проверяем пользовательские разрешенные сайты
    if (settings.allowedSites.some(site => domain.includes(site.toLowerCase()))) {
      return { blocked: false, reason: 'Разрешено родителями' };
    }
    
    // Проверяем категории по возрастному профилю
    for (const category of profile.blockAll) {
      if (BLOCKED_DOMAINS[category] && BLOCKED_DOMAINS[category].some(blocked => domain.includes(blocked))) {
        return { 
          blocked: true, 
          reason: getCategoryReason(category), 
          category: category 
        };
      }
    }
    
    return { blocked: false, reason: 'Сайт безопасен' };
    
  } catch (e) {
    console.error('Ошибка проверки URL:', e);
    return { blocked: false, reason: 'Ошибка проверки' };
  }
}

function getCategoryReason(category) {
  const reasons = {
    adult: 'Контент для взрослых',
    gambling: 'Азартные игры',
    malware: 'Вредоносный сайт',
    social_risky: 'Опасные знакомства',
    drugs: 'Наркотические вещества'
  };
  return reasons[category] || 'Небезопасный контент';
}

// Блокировка запросов
chrome.webRequest.onBeforeRequest.addListener(
  (details) => {
    chrome.storage.sync.get(DEFAULT_SETTINGS, (settings) => {
      if (!settings.isEnabled) return;
      
      const result = isUrlBlocked(details.url, settings);
      
      if (result.blocked) {
        console.log('🚫 Заблокирован:', details.url, 'Причина:', result.reason);
        
        // Обновляем статистику
        stats.blockedToday++;
        stats.blockedTotal++;
        stats.lastBlocked = new Date().toISOString();
        
        // Перенаправляем на страницу блокировки
        return {
          redirectUrl: chrome.extension.getURL('blocked.html') + 
                      '?url=' + encodeURIComponent(details.url) +
                      '&reason=' + encodeURIComponent(result.reason) +
                      '&category=' + encodeURIComponent(result.category || 'unknown')
        };
      }
    });
  },
  { urls: ['<all_urls>'] },
  ['blocking']
);

// Модификация поисковых запросов для безопасного поиска
chrome.webRequest.onBeforeRequest.addListener(
  (details) => {
    chrome.storage.sync.get(DEFAULT_SETTINGS, (settings) => {
      if (!settings.isEnabled || !settings.safeSearch) return;
      
      const url = new URL(details.url);
      
      // Яндекс
      if (url.hostname.includes('yandex.ru') && url.pathname.includes('/search/')) {
        url.searchParams.set('family', 'yes');
        return { redirectUrl: url.toString() };
      }
      
      // Google
      if (url.hostname.includes('google.com') && url.pathname.includes('/search')) {
        url.searchParams.set('safe', 'strict');
        return { redirectUrl: url.toString() };
      }
      
      // Bing
      if (url.hostname.includes('bing.com') && url.pathname.includes('/search')) {
        url.searchParams.set('adlt', 'strict');
        return { redirectUrl: url.toString() };
      }
    });
  },
  { 
    urls: [
      '*://*.yandex.ru/search/*',
      '*://*.google.com/search*',
      '*://*.bing.com/search*'
    ] 
  },
  ['blocking']
);

// Обработка сообщений от popup и content scripts
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  switch (request.action) {
    case 'getStats':
      sendResponse(stats);
      break;
      
    case 'getSettings':
      chrome.storage.sync.get(DEFAULT_SETTINGS, sendResponse);
      break;
      
    case 'saveSettings':
      chrome.storage.sync.set(request.settings, () => {
        sendResponse({ success: true });
      });
      break;
      
    case 'checkUrl':
      chrome.storage.sync.get(DEFAULT_SETTINGS, (settings) => {
        const result = isUrlBlocked(request.url, settings);
        sendResponse(result);
      });
      break;
      
    case 'kristinaAdvice':
      // Интеграция с Kristina AI
      getKristinaAdvice(request.question, sendResponse);
      return true; // Асинхронный ответ
      
    default:
      sendResponse({ error: 'Unknown action' });
  }
});

// Kristina AI советы (упрощенная версия)
function getKristinaAdvice(question, callback) {
  const responses = {
    'безопасность': 'Помни: никогда не делись личной информацией с незнакомцами в интернете! 🛡️',
    'кибербуллинг': 'Если кто-то обижает тебя в интернете, обязательно расскажи взрослому. Ты не один! 💙',
    'пароли': 'Используй сложные пароли и никому их не говори. Это как ключ от твоего дома! 🔑',
    'вирусы': 'Не скачивай файлы с подозрительных сайтов. Я тебя защищу! ✨',
    'время': 'Помни про отдых! Экран — это хорошо, но глазкам нужен перерыв 👀'
  };
  
  // Простой поиск по ключевым словам
  let response = 'Привет! Я Кристина, твоя цифровая помощница. Задай мне вопрос о безопасности в интернете! 💙';
  
  for (const [keyword, answer] of Object.entries(responses)) {
    if (question.toLowerCase().includes(keyword)) {
      response = answer;
      break;
    }
  }
  
  setTimeout(() => callback({ advice: response }), 500);
}

// Обновление статистики каждый час
setInterval(() => {
  chrome.storage.local.set({ stats: stats });
}, 3600000);

console.log('🤖 Kristina Safe background script загружен!');
