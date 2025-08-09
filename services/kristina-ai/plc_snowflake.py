"""
Снежинка в Розетке — софтверный прототип PLC-коммуникации для Вожатой Кристины.

Цели на сейчас (R&D, без реального PLC PHY):
- Эмулировать базовый цикл: инициализация → рукопожатие → шифрование/дешифрование → псевдо-отправка.
- Использовать эллиптические кривые для согласования ключей (ECDH) и AES‑GCM для аутентифицированного шифрования.
- Балансировать псевдо‑нагрузку по нормальному распределению как заготовку для адаптивного MAC.
"""

import os
import logging
from typing import Optional

import numpy as np
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


class PLCSnowflake:
    def __init__(self) -> None:
        self.logger = logging.getLogger("PLCSnowflake")
        self.curve = ec.SECP384R1()
        self._private_key: Optional[ec.EllipticCurvePrivateKey] = None
        self._public_key_bytes: Optional[bytes] = None
        self._session_key: Optional[bytes] = None  # 32 bytes for AES‑GCM
        # Нормальное распределение для балансировки нагрузки (скользящая оценка канала)
        self.load_distribution = np.random.normal(loc=0.5, scale=0.1, size=2048)
        self.device_id: Optional[str] = None

    # --- Lifecycle ---
    def initialize_plc(self, device_id: str) -> bool:
        try:
            self.device_id = device_id
            self._generate_keypair()
            self.logger.info(f"PLC модуль инициализирован для устройства {device_id}")
            return True
        except Exception as error:
            self.logger.error(f"Ошибка инициализации PLC: {error}")
            return False

    # --- Crypto primitives ---
    def _generate_keypair(self) -> None:
        self._private_key = ec.generate_private_key(self.curve)
        public_key = self._private_key.public_key()
        self._public_key_bytes = public_key.public_bytes(
            encoding=serialization.Encoding.X962,
            format=serialization.PublicFormat.UncompressedPoint,
        )

    def get_public_key(self) -> bytes:
        if self._public_key_bytes is None:
            raise RuntimeError("Ключевая пара не инициализирована")
        return self._public_key_bytes

    def start_handshake(self, peer_public_key_bytes: bytes) -> bool:
        """ECDH + HKDF(SHA256) → 32‑байтный ключ AES‑GCM."""
        try:
            if self._private_key is None:
                raise RuntimeError("Приватный ключ отсутствует")

            peer_public_key = ec.EllipticCurvePublicKey.from_encoded_point(
                self.curve, peer_public_key_bytes
            )
            shared_secret = self._private_key.exchange(ec.ECDH(), peer_public_key)
            self._session_key = HKDF(
                algorithm=hashes.SHA256(),
                length=32,
                salt=None,
                info=b"plc-snowflake-session",
            ).derive(shared_secret)
            self.logger.info("Установлен сессионный ключ (AES‑GCM)")
            return True
        except Exception as error:
            self.logger.error(f"Ошибка рукопожатия: {error}")
            self._session_key = None
            return False

    # --- Channel adaptation ---
    def calculate_load_balance(self) -> float:
        current_load = float(np.random.choice(self.load_distribution))
        return max(0.0, min(1.0, current_load))

    # --- Secure messaging (no real PLC I/O yet) ---
    def encrypt_message(self, plaintext: bytes, aad: Optional[bytes] = None) -> bytes:
        if not self._session_key:
            raise RuntimeError("Сессионный ключ не установлен. Выполните рукопожатие")
        aesgcm = AESGCM(self._session_key)
        nonce = os.urandom(12)
        ciphertext = aesgcm.encrypt(nonce, plaintext, aad)
        return nonce + ciphertext  # [nonce|cipher]

    def decrypt_message(self, payload: bytes, aad: Optional[bytes] = None) -> bytes:
        if not self._session_key:
            raise RuntimeError("Сессионный ключ не установлен. Выполните рукопожатие")
        aesgcm = AESGCM(self._session_key)
        nonce, ciphertext = payload[:12], payload[12:]
        return aesgcm.decrypt(nonce, ciphertext, aad)

    def send_message(self, message: str, target_id: str) -> bool:
        try:
            if not self._session_key:
                self.logger.warning("Нет сессионного ключа — сообщение не отправлено")
                return False
            load = self.calculate_load_balance()
            _ = self.encrypt_message(message.encode("utf-8"), aad=target_id.encode("utf-8"))
            # TODO: Реализовать реальную отправку через PLC PHY/MAC
            self.logger.info(f"Отправка (эмуляция) → {target_id}, нагрузка {load:.2f}")
            return True
        except Exception as error:
            self.logger.error(f"Ошибка отправки: {error}")
            return False

    def receive_message(self) -> Optional[str]:
        try:
            # TODO: Реализовать реальный прием через PLC PHY/MAC
            return "Тестовое сообщение"
        except Exception as error:
            self.logger.error(f"Ошибка приема: {error}")
            return None

    def sync_with_grid(self) -> bool:
        try:
            load = self.calculate_load_balance()
            self.logger.info(f"Синхронизация (эмуляция), нагрузка: {load:.2f}")
            return True
        except Exception as error:
            self.logger.error(f"Ошибка синхронизации: {error}")
            return False


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    snowflake_a = PLCSnowflake()
    snowflake_b = PLCSnowflake()

    if snowflake_a.initialize_plc("KRISTINA_A") and snowflake_b.initialize_plc("KRISTINA_B"):
        # Обмен публичными ключами (эмуляция)
        pub_a = snowflake_a.get_public_key()
        pub_b = snowflake_b.get_public_key()
        assert snowflake_a.start_handshake(pub_b)
        assert snowflake_b.start_handshake(pub_a)

        snowflake_a.sync_with_grid()
        snowflake_b.sync_with_grid()

        ok = snowflake_a.send_message("Привет от Кристины!", target_id="HOME_B")
        print("🌟 Снежинка отправила сообщение:", "Да" if ok else "Нет")
