"""Криптографические функции учебного блокчейн-проекта."""

import hashlib
import json
from typing import Any, Tuple

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature


def sha256(data: bytes) -> bytes:
    """Возвращает SHA-256-хеш переданных байтов (32 байта)."""
    if not isinstance(data, bytes):
        raise TypeError("sha256 ожидает данные типа bytes")
    return hashlib.sha256(data).digest()


def canonical_json(data: Any) -> bytes:
    """Сериализует объект в однозначный JSON: ключи отсортированы."""
    text = json.dumps(
        data,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return text.encode("utf-8")


def hash_data(data: Any) -> str:
    """Хеширует произвольную JSON-сериализуемую структуру и возвращает hex."""
    return sha256(canonical_json(data)).hex()


def generate_key_pair() -> Tuple[ec.EllipticCurvePrivateKey,
                                 ec.EllipticCurvePublicKey]:
    """Создаёт пару ключей ECDSA на кривой NIST P-256 (secp256r1)."""
    private_key = ec.generate_private_key(ec.SECP256R1())
    public_key = private_key.public_key()
    return private_key, public_key


def public_key_bytes(public_key: ec.EllipticCurvePublicKey) -> bytes:
    """Представляет открытый ключ в компактном формате X9.62."""
    return public_key.public_bytes(
        encoding=serialization.Encoding.X962,
        format=serialization.PublicFormat.CompressedPoint,
    )


def sign(private_key: ec.EllipticCurvePrivateKey, msg: bytes) -> bytes:
    """Подписывает сообщение алгоритмом ECDSA с хешированием SHA-256."""
    if not isinstance(msg, bytes):
        raise TypeError("Сообщение для sign должно иметь тип bytes")
    return private_key.sign(msg, ec.ECDSA(hashes.SHA256()))


def verify(public_key: ec.EllipticCurvePublicKey,
           msg: bytes,
           sig: bytes) -> bool:
    """Проверяет ECDSA-подпись. При неверной подписи возвращает False."""
    try:
        public_key.verify(sig, msg, ec.ECDSA(hashes.SHA256()))
        return True
    except (InvalidSignature, ValueError, TypeError):
        return False


def address_from_public_key(public_key: ec.EllipticCurvePublicKey) -> str:
    """Строит учебный адрес: RIPEMD160(SHA256(сжатый открытый ключ))."""
    key_bytes = public_key_bytes(public_key)
    sha_digest = sha256(key_bytes)
    try:
        ripemd = hashlib.new("ripemd160")
    except ValueError as exc:
        raise RuntimeError(
            "В этой сборке OpenSSL/Python недоступен RIPEMD-160. "
            "Используйте сборку с поддержкой RIPEMD-160."
        ) from exc
    ripemd.update(sha_digest)
    return ripemd.hexdigest()


def signature_components(signature: bytes) -> Tuple[int, int]:
    """Возвращает компоненты r и s подписи (вспомогательно для анализа)."""
    return decode_dss_signature(signature)
