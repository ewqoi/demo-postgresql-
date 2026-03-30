import psycopg2
import os

# 设置编码环境变量
os.environ['PGCLIENTENCODING'] = 'UTF8'
os.environ['LANG'] = 'en_US.UTF-8'
os.environ['LC_ALL'] = 'en_US.UTF-8'

print("测试数据库连接...")

try:
    # 尝试连接数据库
    conn = psycopg2.connect(
        host='localhost',
        database='crud_demo',
        user='postgres',
        password='postgres',
        port='5432'
    )
    print("连接成功！")
    
    # 测试查询
    cur = conn.cursor()
    cur.execute("SELECT version()")
    version = cur.fetchone()[0]
    print(f"PostgreSQL版本: {version}")
    
    cur.close()
    conn.close()
    print("连接关闭成功")
    
except Exception as e:
    print(f"连接失败: {e}")
    import traceback
    traceback.print_exc()