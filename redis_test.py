import redis
import time
from config import REDIS_CONFIG

# 连接Redis
redis_client = redis.Redis(
    host=REDIS_CONFIG['HOST'],
    port=REDIS_CONFIG['PORT'],
    db=REDIS_CONFIG['DB'],
    password=REDIS_CONFIG['PASSWORD']
)

# 测试会话ID和剩余时间
def test_redis_session():
    # 创建测试会话
    session_id = "test_session_" + str(int(time.time()))
    expire_time = int(time.time()) + 4200  # 70分钟
    
    # 存储会话数据
    redis_client.hset(f"session:{session_id}", "username", "test_user")
    redis_client.hset(f"session:{session_id}", "user_id", "123")
    redis_client.hset(f"session:{session_id}", "login_time", int(time.time()))
    redis_client.hset(f"session:{session_id}", "expire_time", expire_time)
    redis_client.hset(f"session:{session_id}", "remaining_seconds", 4200)
    redis_client.hset(f"session:{session_id}", "last_update", int(time.time()))
    
    # 设置过期时间
    redis_client.expire(f"session:{session_id}", 4200)
    
    print(f"已创建测试会话: session:{session_id}")
    
    # 循环查询会话信息
    for i in range(3):
        # 获取会话数据
        session_data = redis_client.hgetall(f"session:{session_id}")
        
        # 打印会话信息
        print(f"\n第{i+1}次查询会话信息:")
        for key, value in session_data.items():
            print(f"{key.decode('utf-8')}: {value.decode('utf-8')}")
        
        # 更新剩余时间
        current_time = int(time.time())
        remaining_seconds = max(0, expire_time - current_time)
        redis_client.hset(f"session:{session_id}", "remaining_seconds", remaining_seconds)
        redis_client.hset(f"session:{session_id}", "last_update", current_time)
        
        # 等待5秒
        print("\n等待5秒...")
        time.sleep(5)

if __name__ == "__main__":
    test_redis_session()