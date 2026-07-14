-- 1. 既存の同名テーブルがあれば削除
DROP TABLE IF EXISTS order_details;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS users;

-- 2. テーブル作成
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    premium_member INTEGER DEFAULT 0
);

CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    price INTEGER NOT NULL
);

CREATE TABLE order_details (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    FOREIGN KEY(user_id) REFERENCES users(id),
    FOREIGN KEY(product_id) REFERENCES products(id)
);

-- 3. テストデータの挿入
INSERT INTO users (id, name, premium_member) VALUES 
(1, 'Alice', 1),
(2, 'Bob', 0),
(3, 'Charlie', 1);

INSERT INTO products (id, title, price) VALUES 
(101, 'Python大百科', 3200),
(102, 'SQLite極意', 2400),
(103, 'デザインの基本', 1800);

INSERT INTO order_details (id, user_id, product_id, quantity) VALUES 
(1, 1, 101, 1),
(2, 1, 102, 2),
(3, 2, 102, 1),
(4, 3, 103, 3);

-- ====================================================================
-- 4. マクロを展開させて完成させる集計クエリ
-- ====================================================================
SELECT 
    u.name AS 顧客名,
    CASE u.premium_member WHEN 1 THEN '🌟プレミアム' ELSE '一般' END AS 会員区分,
    p.title AS 商品名,
    p.price AS 定価,
    @APPLY_DISCOUNT() AS 会員単価,
    o.quantity AS 数量,
    (@APPLY_DISCOUNT() * o.quantity) AS 会員小計,
    t.tax_rate AS 税率,
    t.tax_type AS 税区分,
    CAST((@APPLY_DISCOUNT() * o.quantity) * (1 + t.tax_rate) AS INTEGER) AS 税込総額
FROM order_details o
JOIN users u ON o.user_id = u.id
JOIN products p ON o.product_id = p.id
-- マクロ自身が名付けられたサブクエリを展開するため、直球の結合が可能
JOIN @TAX_CHART() AS t ON p.id = t.product_id;