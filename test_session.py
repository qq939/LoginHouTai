import requests
import json
import time

# 服务器地址
BASE_URL = "http://127.0.0.1:5000"

def test_login():
    """测试登录并获取会话ID"""
    login_data = {
        "username": "jiang",
        "password": "123456"
    }
    
    response = requests.post(f"{BASE_URL}/api/login", json=login_data)
    print("登录响应:", response.status_code)
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    
    if response.status_code == 200:
        return response.json().get("session_id")
    return None

def test_sessions():
    """测试获取所有会话信息"""
    response = requests.get(f"{BASE_URL}/api/sessions")
    print("\n所有会话信息:")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))

def main():
    # 登录获取会话ID
    session_id = test_login()
    
    if session_id:
        print(f"\n成功获取会话ID: {session_id}")
        
        # 等待几秒，让会话刷新线程有时间更新
        print("\n等待10秒，让会话刷新线程更新剩余时间...")
        time.sleep(10)
        
        # 获取所有会话信息
        test_sessions()
        
        # 再次等待并检查更新
        print("\n再次等待5秒...")
        time.sleep(5)
        test_sessions()
    else:
        print("登录失败，无法获取会话ID")

if __name__ == "__main__":
    main()