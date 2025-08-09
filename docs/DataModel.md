# Модель данных (черновик)

## Сущности
- Guardian { id, email, phone, 2fa_enabled }
- Child { id, guardian_id, nickname, age, avatar_url, policy_level }
- World { id, owner_child_id, title, desc, status: draft|review|published, metadata }
- WorldAsset { id, world_id, type: text|image|audio|mesh, url, moderation_status }
- ChatMessage { id, child_id, role: user|assistant|system, content, safety_flags }
- Consent { id, guardian_id, child_id, type, granted_at, expires_at }
- Token { id, kind, subject_id, scopes, ttl, attributes }

## Индексы
- Чувствительные поля хэшировать/шифровать, audit‑лог критических действий.




