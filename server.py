from flask import Flask, request, jsonify, send_from_directory, session
from flask_cors import CORS
import os
from datetime import timedelta

# 导入配置
from config import APP_CONFIG, DB_CONFIG, USER_CONFIG
from db_utils import UserStorage

app = Flask(__name__, static_folder='.')
CORS(app, supports_credentials=True)

# 配置应用
app.config['SECRET_KEY'] = APP_CONFIG['SECRET_KEY']
app.config['DEBUG'] = APP_CONFIG['DEBUG']
# 设置会话过期时间为70分钟
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(minutes=70)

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
        # 存储用户信息到会话
        session['user_id'] = result.get('id')
        session['username'] = result.get('username')
        session['logged_in'] = True
        return jsonify({'message': '登录成功', 'user': result}), 200
    else:
        return jsonify({'error': result}), 401

# 用户登出API
@app.route('/api/logout', methods=['POST'])
def logout():
    # 清除会话
    session.clear()
    return jsonify({'message': '已成功登出'}), 200

# 会话状态检查API
@app.route('/api/session', methods=['GET'])
def check_session():
    if session.get('logged_in'):
        return jsonify({
            'logged_in': True,
            'username': session.get('username'),
            'user_id': session.get('user_id')
        }), 200
    else:
        return jsonify({'logged_in': False}), 401

if __name__ == '__main__':
    # 从配置文件获取主机和端口
    host = APP_CONFIG['HOST']
    port = APP_CONFIG['PORT']
    app.run(host=host, port=port, debug=APP_CONFIG['DEBUG'])