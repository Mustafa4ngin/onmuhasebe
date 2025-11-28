"""
Şifre hashleme yardımcı fonksiyonları
Python tarafında SHA256 hashleme için kullanılır
"""
import hashlib


def hash_password(password: str) -> str:
    """
    Şifreyi SHA256 ile hash'le

    Args:
        password: Hash'lenecek şifre

    Returns:
        SHA256 hash'lenmiş şifre (hex formatında)
    """
    if not password:
        raise ValueError("Şifre boş olamaz")

    # SHA256 hash oluştur
    sha256_hash = hashlib.sha256()
    sha256_hash.update(password.encode('utf-8'))
    return sha256_hash.hexdigest()


def verify_password(password: str, password_hash: str) -> bool:
    """
    Şifrenin hash'lenmiş hali ile eşleşip eşleşmediğini kontrol et

    Args:
        password: Kontrol edilecek şifre
        password_hash: Veritabanındaki hash'lenmiş şifre

    Returns:
        True eğer şifre eşleşiyorsa, False değilse
    """
    if not password or not password_hash:
        return False

    # Şifreyi hash'le ve karşılaştır
    hashed_password = hash_password(password)
    return hashed_password.lower() == password_hash.lower()

