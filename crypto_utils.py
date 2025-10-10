"""
加密工具 - 用于配置文件中敏感信息的加密和解密
"""
import os
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

# 密钥文件路径
KEY_FILE = '.env_key'

def generate_key(password, salt=None):
    """根据密码生成加密密钥"""
    if salt is None:
        salt = os.urandom(16)
    
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    
    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
    return key, salt

def save_key(key, salt):
    """保存密钥和盐值到文件"""
    with open(KEY_FILE, 'wb') as f:
        f.write(salt)
        f.write(key)

def load_key(password=None):
    """从文件加载密钥，如果提供了密码则重新生成密钥"""
    if not os.path.exists(KEY_FILE):
        if password is None:
            raise FileNotFoundError("密钥文件不存在，需要提供密码生成密钥")
        key, salt = generate_key(password)
        save_key(key, salt)
        return key
    
    with open(KEY_FILE, 'rb') as f:
        salt = f.read(16)
        if password:
            key, _ = generate_key(password, salt)
            return key
        else:
            key = f.read()
            return key

def encrypt_value(value, key=None):
    """加密字符串值"""
    if key is None:
        key = load_key()
    
    f = Fernet(key)
    encrypted_value = f.encrypt(value.encode()).decode()
    return f"ENC:{encrypted_value}"

def decrypt_value(encrypted_value, key=None):
    """解密字符串值"""
    if not encrypted_value.startswith("ENC:"):
        return encrypted_value
    
    if key is None:
        key = load_key()
    
    f = Fernet(key)
    value = f.decrypt(encrypted_value[4:].encode()).decode()
    return value

def is_encrypted(value):
    """检查值是否已加密"""
    return isinstance(value, str) and value.startswith("ENC:")