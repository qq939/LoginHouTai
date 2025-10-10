"""
数据库工具 - 处理数据库和JSON文件的用户数据存储
"""
import os
import json
from werkzeug.security import generate_password_hash, check_password_hash
from config import get_db_config, get_file_config

class UserStorage:
    """用户数据存储类，支持数据库和JSON文件"""
    
    def __init__(self, app=None):
        self.app = app
        self.db = None
        self.User = None
        
        # 根据配置决定使用数据库还是JSON文件
        self.use_database = get_db_config('USE_DATABASE')
        
        if self.use_database and app:
            self.init_db(app)
    
    def init_db(self, app):
        """初始化数据库"""
        from models import db, User
        
        # 配置SQLAlchemy
        db_type = get_db_config('TYPE')
        if db_type == 'sqlite':
            app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{get_db_config('NAME')}"
        else:
            # 其他数据库类型配置
            db_user = get_db_config('USER')
            db_pass = get_db_config('PASSWORD')
            db_host = get_db_config('HOST')
            db_port = get_db_config('PORT')
            db_name = get_db_config('NAME')
            
            if db_type == 'mysql':
                app.config['SQLALCHEMY_DATABASE_URI'] = f"mysql+pymysql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
            elif db_type == 'postgresql':
                app.config['SQLALCHEMY_DATABASE_URI'] = f"postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
        
        app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        
        # 初始化数据库
        db.init_app(app)
        with app.app_context():
            db.create_all()
        
        self.db = db
        self.User = User
    
    def get_users_file_path(self):
        """获取用户JSON文件路径"""
        return get_file_config('USERS_FILE')
    
    def _load_users_from_json(self):
        """从JSON文件加载用户数据"""
        file_path = self.get_users_file_path()
        if not os.path.exists(file_path):
            return {}
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}
    
    def _save_users_to_json(self, users):
        """保存用户数据到JSON文件"""
        file_path = self.get_users_file_path()
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(users, f, indent=4)
    
    def register_user(self, username, email, password):
        """注册新用户"""
        if self.use_database:
            # 使用数据库
            if self.User.query.filter_by(username=username).first():
                return False, "用户名已存在"
            
            if self.User.query.filter_by(email=email).first():
                return False, "邮箱已存在"
            
            new_user = self.User(username=username, email=email, password=password)
            self.db.session.add(new_user)
            self.db.session.commit()
            return True, "注册成功"
        else:
            # 使用JSON文件
            users = self._load_users_from_json()
            
            # 检查用户名是否存在
            if any(user['username'] == username for user in users.values()):
                return False, "用户名已存在"
            
            # 检查邮箱是否存在
            if any(user['email'] == email for user in users.values()):
                return False, "邮箱已存在"
            
            # 生成用户ID
            user_id = str(len(users) + 1)
            
            # 创建新用户
            users[user_id] = {
                'id': user_id,
                'username': username,
                'email': email,
                'password_hash': generate_password_hash(password)
            }
            
            # 保存到JSON文件
            self._save_users_to_json(users)
            return True, "注册成功"
    
    def authenticate_user(self, username, password):
        """验证用户登录"""
        if self.use_database:
            # 使用数据库
            user = self.User.query.filter_by(username=username).first()
            if user and user.check_password(password):
                return True, user.to_dict()
            return False, "用户名或密码错误"
        else:
            # 使用JSON文件
            users = self._load_users_from_json()
            
            # 查找用户
            user_id = None
            user_data = None
            
            for uid, user in users.items():
                if user['username'] == username:
                    user_id = uid
                    user_data = user
                    break
            
            if not user_id:
                return False, "用户名或密码错误"
            
            # 验证密码
            if check_password_hash(user_data['password_hash'], password):
                # 返回用户信息（不包含密码）
                user_info = {k: v for k, v in user_data.items() if k != 'password_hash'}
                return True, user_info
            
            return False, "用户名或密码错误"