from flask import Flask, request, jsonify, send_from_directory, session
from flask_cors import CORS
import os
import time
import uuid
import threading
import json
from datetime import timedelta
import redis

# 导入配置
from config import APP_CONFIG, DB_CONFIG, USER_CONFIG, REDIS_CONFIG
from db_utils import UserStorage

app = Flask(__name__, static_folder='.')
CORS(app, supports_credentials=True)

# 配置应用
app.config['SECRET_KEY'] = APP_CONFIG['SECRET_KEY']
app.config['DEBUG'] = APP_CONFIG['DEBUG']
# 设置会话过期时间为70分钟
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(minutes=APP_CONFIG['SESSION_LIFETIME'])

# 初始化Redis连接
redis_client = redis.Redis(
    host=REDIS_CONFIG['HOST'],
    port=REDIS_CONFIG['PORT'],
    db=REDIS_CONFIG['DB'],
    password=REDIS_CONFIG['PASSWORD'],
    decode_responses=True  # 自动将响应解码为字符串
)

# 会话刷新间隔（秒）
SESSION_REFRESH_INTERVAL = 5

# 初始化用户存储
user_storage = UserStorage(app)

# 注释: 原代码
# 用户数据存储路径
# USERS_FILE = 'users.json'
# 
# # 初始化用户数据文件
# def init_users_file():
#     if not os.path.exists(USERS_FILE):
#         with open(USERS_FILE, 'w') as f:
#             json.dump([], f)
# 
# # 读取用户数据
# def read_users():
#     with open(USERS_FILE, 'r') as f:
#         return json.load(f)
# 
# # 写入用户数据
# def write_users(users):
#     with open(USERS_FILE, 'w') as f:
#         json.dump(users, f, indent=4)
# 
# # 初始化用户数据
# init_users_file()

# 静态文件路由
@app.route('/')
def index():
    return send_from_directory('.', 'login.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('.', path)

# 用户注册API
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    
    # 验证请求数据
    if not data or not data.get('username') or not data.get('password') or not data.get('email'):
        return jsonify({'error': '请提供完整的注册信息'}), 400
    
    # 验证密码长度
    if len(data['password']) < USER_CONFIG['PASSWORD_MIN_LENGTH']:
        return jsonify({'error': f"密码长度不能少于{USER_CONFIG['PASSWORD_MIN_LENGTH']}个字符"}), 400
    
    # 验证用户名长度
    if len(data['username']) < USER_CONFIG['USERNAME_MIN_LENGTH']:
        return jsonify({'error': f"用户名长度不能少于{USER_CONFIG['USERNAME_MIN_LENGTH']}个字符"}), 400
    
    # 注册用户
    success, message = user_storage.register_user(
        username=data['username'],
        email=data['email'],
        password=data['password']
    )
    
    if success:
        return jsonify({'message': message}), 201
    else:
        return jsonify({'error': message}), 400

# 会话管理函数
def create_session_in_redis(session_id, username, user_id):
    """在Redis中创建新的会话"""
    # 从配置文件读取过期时间
    from config import APP_CONFIG
    expire_minutes = APP_CONFIG.get('SESSION_LIFETIME', 70)
    expire_seconds = expire_minutes * 60
    
    # 当前时间
    current_time = int(time.time())
    
    # 存储会话信息
    redis_client.hset(f"session:{session_id}", mapping={
        "username": username,
        "user_id": user_id,
        "login_time": current_time,
        "expire_time": current_time + expire_seconds,
        "last_update": current_time
    })
    
    # 设置过期时间
    redis_client.expire(f"session:{session_id}", expire_seconds)
    
    return {
        "username": username,
        "user_id": user_id,
        "login_time": current_time,
        "expire_time": current_time + expire_seconds,
        "last_update": current_time,
        "remaining_seconds": expire_seconds
    }

def get_session_from_redis(session_id):
    """从Redis获取会话信息"""
    if not session_id:
        return None
        
    # 获取会话信息
    session_data = redis_client.hgetall(f"session:{session_id}")
    
    # 如果会话不存在
    if not session_data:
        return None
        
    # 转换数据类型
    try:
        session_data = {k.decode('utf-8'): v.decode('utf-8') for k, v in session_data.items()}
        session_data["user_id"] = int(session_data["user_id"])
        session_data["login_time"] = int(session_data["login_time"])
        session_data["expire_time"] = int(session_data["expire_time"])
        session_data["last_update"] = int(session_data["last_update"])
    except (ValueError, KeyError) as e:
        print(f"会话数据格式错误: {e}")
        return None
        
    # 计算剩余时间
    current_time = int(time.time())
    remaining_seconds = session_data["expire_time"] - current_time
    
    # 如果会话已过期
    if remaining_seconds <= 0:
        # 删除过期会话
        redis_client.delete(f"session:{session_id}")
        print(f"会话已过期: {session_id}")
        return None
    
    print(f"会话有效，剩余时间: {remaining_seconds}秒")
        
    # 添加剩余时间到返回数据
    session_data["remaining_seconds"] = remaining_seconds
    
    return session_data

# 用户登录API
@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    
    # 验证请求数据
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': '请提供用户名和密码'}), 400
    
    # 验证用户
    success, result = user_storage.authenticate_user(
        username=data['username'],
        password=data['password']
    )
    
    if success:
        # 设置会话为永久性，将根据PERMANENT_SESSION_LIFETIME配置过期
        session.permanent = True
        # 生成唯一会话ID
        session_id = str(uuid.uuid4())
        # 存储用户信息到会话
        session['user_id'] = result.get('id')
        session['username'] = result.get('username')
        session['logged_in'] = True
        session['session_id'] = session_id
        
        # 将会话信息存储到Redis
        session_data = create_session_in_redis(
            session_id=session_id,
            username=result.get('username'),
            user_id=result.get('id')
        )
        
        return jsonify({
            'message': '登录成功', 
            'user': result,
            'session_id': session_id
        }), 200
    else:
        return jsonify({'error': result}), 401

# 会话刷新线程
def session_refresh_thread():
    """后台线程，每5秒刷新一次会话剩余时间"""
    while True:
        try:
            # 获取所有会话键
            session_keys = redis_client.keys("session:*")
            current_time = int(time.time())
            
            for key in session_keys:
                try:
                    key_str = key.decode('utf-8') if isinstance(key, bytes) else key
                    # 获取会话数据
                    session_data = redis_client.hgetall(key)
                    if session_data:
                        # 计算剩余时间（秒）
                        expire_time = int(session_data.get(b'expire_time', 0))
                        remaining_seconds = max(0, expire_time - current_time)
                        
                        print(f"刷新会话: {key_str}, 剩余时间: {remaining_seconds}秒")
                        
                        # 不再更新last_update，避免干扰过期逻辑
                except Exception as e:
                    print(f"处理会话 {key} 时出错: {e}")
        except Exception as e:
            print(f"会话刷新错误: {e}")
        
        # 等待5秒
        time.sleep(SESSION_REFRESH_INTERVAL)

# 启动会话刷新线程
refresh_thread = threading.Thread(target=session_refresh_thread, daemon=True)
refresh_thread.start()

# 用户登出API
@app.route('/api/logout', methods=['POST'])
def logout():
    # 从Redis中删除会话
    if session.get('session_id'):
        redis_client.delete(f"session:{session.get('session_id')}")
    
    # 清除会话
    session.clear()
    return jsonify({'message': '已成功登出'}), 200

# 会话信息API
@app.route('/api/session', methods=['GET'])
def get_session():
    """获取当前会话信息"""
    # 检查用户是否已登录
    if not session.get('logged_in'):
        return jsonify({'error': '未登录'}), 401
    
    # 获取会话ID
    session_id = session.get('session_id')
    if not session_id:
        return jsonify({'error': '无效会话'}), 401
    
    # 从Redis获取会话信息
    session_data = get_session_from_redis(session_id)
    
    # 如果会话不存在或已过期
    if not session_data:
        # 清除会话
        session.clear()
        return jsonify({'error': '会话已过期'}), 401
    
    # 添加登录状态
    session_data['logged_in'] = True
    
    return jsonify(session_data)

# 获取Redis中所有会话信息API
@app.route('/api/sessions', methods=['GET'])
def get_all_sessions():
    try:
        # 获取所有会话键
        session_keys = redis_client.keys("session:*")
        sessions = []
        
        for key in session_keys:
            session_data = redis_client.hgetall(key)
            if session_data:
                # 提取会话ID
                session_id = key.split(":")[-1]
                session_data['session_id'] = session_id
                sessions.append(session_data)
        
        return jsonify({
            'sessions': sessions,
            'count': len(sessions)
        }), 200
    except Exception as e:
        return jsonify({'error': f'获取会话信息失败: {str(e)}'}), 500

# 测试用户创建API
@app.route('/api/create_test_user', methods=['GET'])
def create_test_user():
    try:
        # 读取现有用户
        with open('users.json', 'r') as f:
            users_data = json.load(f)
            
        # 创建测试用户
        test_user = {
            "id": len(users_data) + 1,
            "username": "test",
            "email": "test@example.com",
            "password": generate_password_hash("test123")
        }
        users_data.append(test_user)
        
        # 保存到文件
        with open('users.json', 'w') as f:
            json.dump(users_data, f, indent=4)
            
        # 更新用户存储
        user_store.load_users()
            
        return jsonify({'message': '测试用户创建成功', 'username': 'test', 'password': 'test123'}), 200
    except Exception as e:
        return jsonify({'error': f'创建测试用户失败: {str(e)}'}), 500

if __name__ == '__main__':
    # 从配置文件获取主机和端口
    host = APP_CONFIG['HOST']
    port = APP_CONFIG['PORT']
    app.run(host=host, port=port, debug=APP_CONFIG['DEBUG'])