-- PostgreSQL CRUD 完整实现脚本
-- 注意：在pgAdmin 4中执行时，请先创建crud_demo数据库并连接到该数据库
-- 然后执行以下SQL语句

-- ======================================
-- 1. 数据表设计
-- ======================================

-- 创建用户表
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,           -- 用户ID，自增主键
    name VARCHAR(100) NOT NULL,      -- 用户名
    email VARCHAR(100) UNIQUE NOT NULL, -- 邮箱，唯一约束，用于登录
    password VARCHAR(255) NOT NULL,  -- 密码，加密存储
    age INTEGER,                     -- 年龄
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP -- 创建时间
);

-- 创建产品表（用于测试CRUD和分页）
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,           -- 产品ID，自增主键
    name VARCHAR(100) NOT NULL,      -- 产品名称
    price DECIMAL(10, 2) NOT NULL,   -- 产品价格
    description TEXT,                -- 产品描述
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP -- 创建时间
);

-- ======================================
-- 2. 添加索引（提高查询性能）
-- ======================================

-- 为用户表的邮箱字段添加索引（提高登录查询速度）
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

-- 为产品表的价格字段添加索引（提高价格查询速度）
CREATE INDEX IF NOT EXISTS idx_products_price ON products(price);

-- ======================================
-- 3. 插入示例数据
-- ======================================

-- 插入一些示例用户数据（密码为明文，实际应用中会在应用层加密）
INSERT INTO users (name, email, password, age) VALUES
('张三', 'zhangsan@example.com', 'password123', 25),
('李四', 'lisi@example.com', 'password456', 30),
('王五', 'wangwu@example.com', 'password789', 28)
ON CONFLICT (email) DO NOTHING; -- 避免重复插入

-- 插入一些示例产品数据
INSERT INTO products (name, price, description) VALUES
('产品1', 100.00, '这是产品1的描述'),
('产品2', 200.00, '这是产品2的描述'),
('产品3', 300.00, '这是产品3的描述'),
('产品4', 400.00, '这是产品4的描述'),
('产品5', 500.00, '这是产品5的描述'),
('产品6', 600.00, '这是产品6的描述'),
('产品7', 700.00, '这是产品7的描述'),
('产品8', 800.00, '这是产品8的描述'),
('产品9', 900.00, '这是产品9的描述'),
('产品10', 1000.00, '这是产品10的描述')
ON CONFLICT DO NOTHING; -- 避免重复插入

-- ======================================
-- 4. 示例SQL语句（用于CRUD操作）
-- ======================================

-- 4.1 用户相关操作
-- 注册新用户
-- INSERT INTO users (name, email, password, age) VALUES ('新用户', 'newuser@example.com', '加密后的密码', 20);

-- 用户登录（根据邮箱查询）
-- SELECT * FROM users WHERE email = 'zhangsan@example.com';

-- 更新用户信息
-- UPDATE users SET name = '张三更新', age = 26 WHERE id = 1;

-- 删除用户
-- DELETE FROM users WHERE id = 4;

-- 4.2 产品相关操作
-- 创建新产品
-- INSERT INTO products (name, price, description) VALUES ('新产品', 999.99, '产品描述');

-- 查询产品（分页）
-- 第1页，每页3条
-- SELECT * FROM products ORDER BY id LIMIT 3 OFFSET 0;

-- 第2页，每页3条
-- SELECT * FROM products ORDER BY id LIMIT 3 OFFSET 3;

-- 根据ID查询产品
-- SELECT * FROM products WHERE id = 1;

-- 更新产品
-- UPDATE products SET name = '更新后的产品', price = 150.00 WHERE id = 1;

-- 删除产品
-- DELETE FROM products WHERE id = 11;

-- ======================================
-- 5. 查看数据
-- ======================================

-- 查看用户数据
SELECT * FROM users;

-- 查看产品数据
SELECT * FROM products;

-- 查看产品总数（用于分页计算）
SELECT COUNT(*) FROM products;