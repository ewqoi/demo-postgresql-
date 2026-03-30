import sqlite3
import jwt
import datetime
from passlib.hash import bcrypt

class CRUD:
    def __init__(self, db_path='crud_demo.db', secret_key='your-secret-key'):
        self.conn = sqlite3.connect(db_path)
        self.cur = self.conn.cursor()
        self.secret_key = secret_key
        self._init_tables()
    
    def __del__(self):
        if hasattr(self, 'cur'):
            self.cur.close()
        if hasattr(self, 'conn'):
            self.conn.close()
    
    def _init_tables(self):
        # 创建用户表
        self.cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            age INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        # 创建产品表
        self.cur.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        # 插入示例数据
        self.cur.execute('SELECT COUNT(*) FROM users')
        if self.cur.fetchone()[0] == 0:
            hashed_password1 = bcrypt.hash('password123')
            hashed_password2 = bcrypt.hash('password456')
            hashed_password3 = bcrypt.hash('password789')
            
            self.cur.execute('''
            INSERT INTO users (name, email, password, age) VALUES
            (?, ?, ?, ?),
            (?, ?, ?, ?),
            (?, ?, ?, ?)
            ''', ('张三', 'zhangsan@example.com', hashed_password1, 25,
                  '李四', 'lisi@example.com', hashed_password2, 30,
                  '王五', 'wangwu@example.com', hashed_password3, 28))
        
        self.cur.execute('SELECT COUNT(*) FROM products')
        if self.cur.fetchone()[0] == 0:
            self.cur.executemany('''
            INSERT INTO products (name, price, description) VALUES
            (?, ?, ?)
            ''', [('产品1', 100.00, '这是产品1的描述'),
                  ('产品2', 200.00, '这是产品2的描述'),
                  ('产品3', 300.00, '这是产品3的描述'),
                  ('产品4', 400.00, '这是产品4的描述'),
                  ('产品5', 500.00, '这是产品5的描述'),
                  ('产品6', 600.00, '这是产品6的描述'),
                  ('产品7', 700.00, '这是产品7的描述'),
                  ('产品8', 800.00, '这是产品8的描述'),
                  ('产品9', 900.00, '这是产品9的描述'),
                  ('产品10', 1000.00, '这是产品10的描述')])
        
        self.conn.commit()
    
    # 用户注册
    def register_user(self, name, email, password, age=None):
        try:
            # 哈希密码
            hashed_password = bcrypt.hash(password)
            
            self.cur.execute(
                "INSERT INTO users (name, email, password, age) VALUES (?, ?, ?, ?)",
                (name, email, hashed_password, age)
            )
            user_id = self.cur.lastrowid
            self.conn.commit()
            print(f"用户注册成功，ID: {user_id}")
            return user_id
        except Exception as e:
            self.conn.rollback()
            print(f"注册失败: {e}")
            return None
    
    # 用户登录
    def login_user(self, email, password):
        try:
            self.cur.execute(
                "SELECT id, name, email, password FROM users WHERE email = ?",
                (email,)
            )
            user = self.cur.fetchone()
            
            if user and bcrypt.verify(password, user[3]):
                # 生成JWT令牌
                token = jwt.encode(
                    {'user_id': user[0], 'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)},
                    self.secret_key,
                    algorithm='HS256'
                )
                print(f"登录成功，令牌: {token}")
                return token
            else:
                print("邮箱或密码错误")
                return None
        except Exception as e:
            print(f"登录失败: {e}")
            return None
    
    # 验证JWT令牌
    def verify_token(self, token):
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=['HS256'])
            return payload['user_id']
        except Exception as e:
            print(f"令牌验证失败: {e}")
            return None
    
    # 获取用户信息
    def get_user_by_id(self, user_id):
        try:
            self.cur.execute(
                "SELECT id, name, email, age, created_at FROM users WHERE id = ?",
                (user_id,)
            )
            user = self.cur.fetchone()
            if user:
                print(f"用户详情:")
                print(f"ID: {user[0]}, 姓名: {user[1]}, 邮箱: {user[2]}, 年龄: {user[3]}, 创建时间: {user[4]}")
                return user
            else:
                print(f"未找到ID为{user_id}的用户")
                return None
        except Exception as e:
            print(f"获取用户失败: {e}")
            return None
    
    # 产品CRUD操作
    # 创建产品
    def create_product(self, name, price, description=None):
        try:
            self.cur.execute(
                "INSERT INTO products (name, price, description) VALUES (?, ?, ?)",
                (name, price, description)
            )
            product_id = self.cur.lastrowid
            self.conn.commit()
            print(f"产品创建成功，ID: {product_id}")
            return product_id
        except Exception as e:
            self.conn.rollback()
            print(f"创建产品失败: {e}")
            return None
    
    # 获取所有产品（分页）
    def get_products(self, page=1, page_size=5):
        try:
            offset = (page - 1) * page_size
            self.cur.execute(
                "SELECT * FROM products ORDER BY id LIMIT ? OFFSET ?",
                (page_size, offset)
            )
            products = self.cur.fetchall()
            
            # 获取总数
            self.cur.execute("SELECT COUNT(*) FROM products")
            total = self.cur.fetchone()[0]
            
            print(f"第{page}页产品 (每页{page_size}条，共{total}条):")
            for product in products:
                print(f"ID: {product[0]}, 名称: {product[1]}, 价格: {product[2]}, 描述: {product[3]}, 创建时间: {product[4]}")
            
            return products, total
        except Exception as e:
            print(f"获取产品失败: {e}")
            return [], 0
    
    # 根据ID获取产品
    def get_product_by_id(self, product_id):
        try:
            self.cur.execute(
                "SELECT * FROM products WHERE id = ?",
                (product_id,)
            )
            product = self.cur.fetchone()
            if product:
                print(f"产品详情:")
                print(f"ID: {product[0]}, 名称: {product[1]}, 价格: {product[2]}, 描述: {product[3]}, 创建时间: {product[4]}")
                return product
            else:
                print(f"未找到ID为{product_id}的产品")
                return None
        except Exception as e:
            print(f"获取产品失败: {e}")
            return None
    
    # 更新产品
    def update_product(self, product_id, name=None, price=None, description=None):
        try:
            set_clauses = []
            params = []
            
            if name:
                set_clauses.append("name = ?")
                params.append(name)
            if price:
                set_clauses.append("price = ?")
                params.append(price)
            if description is not None:
                set_clauses.append("description = ?")
                params.append(description)
            
            if not set_clauses:
                print("没有要更新的字段")
                return False
            
            params.append(product_id)
            query = f"UPDATE products SET {', '.join(set_clauses)} WHERE id = ?"
            self.cur.execute(query, params)
            
            if self.cur.rowcount > 0:
                self.conn.commit()
                print(f"产品ID {product_id} 更新成功")
                return True
            else:
                print(f"未找到ID为{product_id}的产品")
                return False
        except Exception as e:
            self.conn.rollback()
            print(f"更新产品失败: {e}")
            return False
    
    # 删除产品
    def delete_product(self, product_id):
        try:
            self.cur.execute(
                "DELETE FROM products WHERE id = ?",
                (product_id,)
            )
            
            if self.cur.rowcount > 0:
                self.conn.commit()
                print(f"产品ID {product_id} 删除成功")
                return True
            else:
                print(f"未找到ID为{product_id}的产品")
                return False
        except Exception as e:
            self.conn.rollback()
            print(f"删除产品失败: {e}")
            return False

# 测试代码
if __name__ == "__main__":
    crud = CRUD()
    
    print("=== 测试用户注册登录 ===")
    
    # 测试用户注册
    print("\n1. 注册新用户:")
    crud.register_user("赵六", "zhaoliu@example.com", "password123", 35)
    
    # 测试用户登录
    print("\n2. 用户登录:")
    token = crud.login_user("zhangsan@example.com", "password123")
    
    # 测试令牌验证
    if token:
        print("\n3. 验证令牌:")
        user_id = crud.verify_token(token)
        if user_id:
            crud.get_user_by_id(user_id)
    
    print("\n=== 测试产品CRUD操作 ===")
    
    # 测试创建产品
    print("\n4. 创建新产品:")
    crud.create_product("产品11", 1100.00, "这是产品11的描述")
    
    # 测试分页查询产品
    print("\n5. 分页查询产品:")
    crud.get_products(page=1, page_size=3)
    crud.get_products(page=2, page_size=3)
    
    # 测试根据ID获取产品
    print("\n6. 根据ID获取产品:")
    crud.get_product_by_id(1)
    
    # 测试更新产品
    print("\n7. 更新产品:")
    crud.update_product(1, name="更新后的产品1", price=150.00)
    
    # 测试删除产品
    print("\n8. 删除产品:")
    crud.delete_product(11)
    
    # 测试最终结果
    print("\n9. 最终产品列表:")
    crud.get_products(page=1, page_size=10)