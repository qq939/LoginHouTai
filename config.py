"""
配置文件 - 存储应用程序配置和数据库设置
"""
import os
from crypto_utils import encrypt_value, decrypt_value, is_encrypted, generate_key, save_key, load_key

# 密钥管理
KEY_FILE = 'config.key'

def get_encryption_key():
    """获取或创建加密密钥"""
    # 使用默认密码生成密钥，在生产环境中应使用更安全的方式
    default_password = "secure_config_password"
    try:
        return load_key(default_password)
    except FileNotFoundError:
        key, salt = generate_key(default_password)
        save_key(key, salt)
        return key

# 加密密钥
ENCRYPTION_KEY = get_encryption_key()

# 应用配置
APP_CONFIG = {
    'SECRET_KEY': 'ENC:gAAAAABo6KT7RAtwg4nZt0noplnNKF0g7iUwLgfa7itfeR_XQd-DC4rB5eKT6dih3BQ3J3cZCis5FS-eWIx___4dddjfFSxt8j-_bqh__DCRUKvW7xrTD3g=',
    'DEBUG': True,
    'HOST': '127.0.0.1',
    'PORT': 5000,
    'SESSION_LIFETIME': 1  # 会话生存时间（分钟）
}

# 数据库配置
DB_CONFIG = {
    'USE_DATABASE': True,  # 设置为True启用数据库，False使用JSON文件
    'TYPE': 'mysql',  # 数据库类型: sqlite, mysql, postgresql
    'NAME': 'logindatabase',  # 数据库名称
    'USER': 'ENC:gAAAAABo6KMrnre4xPJZFHb9UASY9cVyzmwmSM5V8vfE1VnKfjF0uvkbTPFnIL8XSG0LqSqhNLe6myPB9j9N4-PpY-NNR1kFPA==',  # 加密的数据库用户名
    'PASSWORD': 'ENC:gAAAAABo6KMr1YNeMX-OvnBkCtaWOGq9Imoa1FLOkKPY4P_c9GgkHYpUcIo9-dfGccRkNsasUWb3gtIqkIbaZAQ3xYvQWr8VYymKOatmCW8MISJxo3RnAlU=',  # 加密的数据库密码
    'HOST': 'ENC:gAAAAABo6KMrnC6Yj7jxcPxqlhwP7zco_QRZbCyZG7yE3jOBg2GwBLDyYyYlH7k7kjXzsdIk2NugqLaMiZQCL2AnP37N-rBcqQ==',  # 加密的数据库主机
    'PORT': '3306',  # 数据库端口
}

# redis 配置
REDIS_CONFIG = {
    'HOST': '8.130.124.108',
    'PORT': 6379,
    'DB': 0,
    'PASSWORD': None  # 如果有密码，设置为字符串
}

# 用户配置
USER_CONFIG = {
    'PASSWORD_MIN_LENGTH': 3,
    'USERNAME_MIN_LENGTH': 3,
    'SESSION_LIFETIME': 30  # 会话生存时间（分钟）
}

# JSON文件路径配置（当不使用数据库时）
FILE_CONFIG = {
    'USERS_FILE': 'users.json'
}

# 安全配置访问器
def get_db_config(key):
    """安全地获取数据库配置值，自动解密加密值"""
    value = DB_CONFIG.get(key)
    if value and key in ['USER', 'PASSWORD', 'HOST'] and is_encrypted(value):
        return decrypt_value(value, ENCRYPTION_KEY)
    return value

def get_app_config(key):
    """获取应用配置值"""
    return APP_CONFIG.get(key)

def get_user_config(key):
    """获取用户配置值"""
    return USER_CONFIG.get(key)

def get_file_config(key):
    """获取文件配置值"""
    return FILE_CONFIG.get(key)