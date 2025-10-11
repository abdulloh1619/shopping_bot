Zamir Aka, [11.10.2025 13:59]
import sqlite3
from datetime import datetime
from pathlib import Path

class Database:
    def __init__(self, file_name: str = "bot.db"):
        self.path = Path(file_name)
        self._ensure_db()

    def _get_conn(self):
        return sqlite3.connect(self.path)

    def _ensure_db(self):
        with self._get_conn() as con:
            cur = con.cursor()
            # --- users (oldingi darslardan) ---
            cur.execute(
                '''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    full_name TEXT,
                    username TEXT,
                    phone TEXT,
                    language TEXT,
                    is_admin INTEGER DEFAULT 0,
                    created_at TEXT
                )
                '''
            )
            cur.execute("PRAGMA table_info(users)")
            cols = [r[1] for r in cur.fetchall()]
            if "language" not in cols:
                cur.execute("ALTER TABLE users ADD COLUMN language TEXT")

            # --- products ---
            cur.execute(
                '''
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    price REAL NOT NULL,
                    stock INTEGER DEFAULT 0,
                    description TEXT,
                    photo_url TEXT,
                    photo_file_id TEXT,   -- ⭐ yangi
                    is_active INTEGER DEFAULT 1,
                    created_at TEXT
                )
                '''
            )
            # Agar eski jadval bo'lsa, column bor-yo'qligini tekshirib qo'shamiz
            cur.execute("PRAGMA table_info(products)")
            pcols = [r[1] for r in cur.fetchall()]
            if "photo_file_id" not in pcols:
                cur.execute("ALTER TABLE products ADD COLUMN photo_file_id TEXT")

            # --- cart_items ---
            cur.execute(
                '''
                CREATE TABLE IF NOT EXISTS cart_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    product_id INTEGER NOT NULL,
                    qty INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT,
                    UNIQUE(user_id, product_id)
                )
                '''
            )
            con.commit()
            cur.execute(
                '''
                CREATE TABLE IF NOT EXISTS orders(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                customer_name TEXT,
                phene TEXT NOT NULL,
                note TEXT,
                total_price REAL NOT NULL DEFAULT 0,
                status DEFAULT 'new', -- new, paid, shipped, cancelled,
                created_at TEXT
                    )'''
            )
            cur.execute(
                '''
                CREATE TABLE IF NOT EXISTS order_items(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                prduct_id INTEGER NOT NULL,
                name_snapshot TEXT,
                price_snapshot REAL NOT NULL,
                qty INTEGER NOT NULL,
                line_total REAL NOT NULL,
                created_at TEXT)'''
            )

            con.commit()

Zamir Aka, [11.10.2025 13:59]
# ---------- Users ----------
    def upsert_user(self, user_id: int, full_name: str, username: str = None, phone: str = None, language: str = None, is_admin: bool = False):
        with self._get_conn() as con:
            cur = con.cursor()
            now = datetime.utcnow().isoformat()
            cur.execute(
                '''
                INSERT INTO users(user_id, full_name, username, phone, language, is_admin, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    full_name=excluded.full_name,
                    username=excluded.username,
                    phone=COALESCE(excluded.phone, phone),
                    language=COALESCE(excluded.language, language),
                    is_admin=excluded.is_admin
                ''',
                (user_id, full_name, username, phone, language, int(is_admin), now)
            )
            con.commit()

    def get_user(self, user_id: int):
        with self._get_conn() as con:
            cur = con.cursor()
            cur.execute("SELECT user_id, full_name, username, phone, language, is_admin, created_at FROM users WHERE user_id = ?", (user_id,))
            row = cur.fetchone()
            if not row:
                return None
            keys = ["user_id", "full_name", "username", "phone", "language", "is_admin", "created_at"]
            return dict(zip(keys, row))

    # ---------- Products ----------
    def add_product(self, name: str, price: float, stock: int = 0, description: str = None, photo_url: str = None, photo_file_id: str = None, is_active: bool = True):
        with self._get_conn() as con:
            cur = con.cursor()
            now = datetime.utcnow().isoformat()
            cur.execute(
                '''
                INSERT INTO products(name, price, stock, description, photo_url, photo_file_id, is_active, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''',
                (name, float(price), int(stock), description, photo_url, photo_file_id, int(is_active), now)
            )
            con.commit()
            return cur.lastrowid

    def list_products(self, offset: int = 0, limit: int = 5, only_active: bool = True):
        with self._get_conn() as con:
            cur = con.cursor()
            base = "SELECT id, name, price, stock, description, photo_url, photo_file_id, is_active, created_at FROM products"
            if only_active:
                cur.execute(base + " WHERE is_active=1 ORDER BY id DESC LIMIT ? OFFSET ?", (limit, offset))
            else:
                cur.execute(base + " ORDER BY id DESC LIMIT ? OFFSET ?", (limit, offset))
            rows = cur.fetchall()
            keys = ["id", "name", "price", "stock", "description", "photo_url", "photo_file_id", "is_active", "created_at"]
            return [dict(zip(keys, r)) for r in rows]

    def count_products(self, only_active: bool = True):
        with self._get_conn() as con:
            cur = con.cursor()
            if only_active:
                cur.execute("SELECT COUNT(*) FROM products WHERE is_active=1")
            else:
                cur.execute("SELECT COUNT(*) FROM products")
            return int(cur.fetchone()[0])

    def get_product(self, product_id: int):
        with self._get_conn() as con:
            cur = con.cursor()
            cur.execute("SELECT id, name, price, stock, description, photo_url, photo_file_id, is_active, created_at FROM products WHERE id=?", (product_id,))
            row = cur.fetchone()
            if not row:
                return None
            keys = ["id", "name", "price", "stock", "description", "photo_url", "photo_file_id", "is_active", "created_at"]
            return dict(zip(keys, row))

Zamir Aka, [11.10.2025 13:59]
# ---------- Cart ----------
    def add_to_cart(self, user_id: int, product_id: int, qty: int = 1):
        with self._get_conn() as con:
            cur = con.cursor()
            now = datetime.utcnow().isoformat()
            cur.execute(
                '''
                INSERT INTO cart_items(user_id, product_id, qty, created_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(user_id, product_id) DO UPDATE SET
                    qty = qty + excluded.qty
                ''',
                (user_id, product_id, int(qty), now)
            )
            con.commit()

    def set_cart_qty(self, user_id: int, product_id: int, qty: int):
        with self._get_conn() as con:
            cur = con.cursor()
            if qty <= 0:
                cur.execute("DELETE FROM cart_items WHERE user_id=? AND product_id=?", (user_id, product_id))
            else:
                cur.execute("UPDATE cart_items SET qty=? WHERE user_id=? AND product_id=?", (int(qty), user_id, product_id))
            con.commit()

    def clear_cart(self, user_id: int):
        with self._get_conn() as con:
            cur = con.cursor()
            cur.execute("DELETE FROM cart_items WHERE user_id=?", (user_id,))
            con.commit()

    def get_cart_items(self, user_id: int):
        with self._get_conn() as con:
            cur = con.cursor()
            cur.execute(
                '''
                SELECT p.id, p.name, p.price, ci.qty
                FROM cart_items ci
                JOIN products p ON p.id = ci.product_id
                WHERE ci.user_id=?
                ORDER BY ci.id DESC
                ''',
                (user_id,)
            )
            rows = cur.fetchall()
            keys = ["product_id", "name", "price", "qty"]
            return [dict(zip(keys, r)) for r in rows]

    def count_cart_items(self, user_id: int):
        with self._get_conn() as con:
            cur = con.cursor()
            cur.execute("SELECT COALESCE(SUM(qty),0) FROM cart_items WHERE user_id=?", (user_id,))
            return int(cur.fetchone()[0])
        
    def create_order_from_cart(self,user_id: int, customer_name: str, phone: str, note: str = None):
        with self._get_conn() as con:
            cur = con.cursor()
            now = datetime.utcnow().isoformat()

            # Savatchani o'qiymiz
            cur.execute(
                '''
                SELECT p.id, p.name, p.price, p.stock, ci.qty
                FROM cart_items ci
                JOIN products p ON p.id - ci.products_id
                WHERE ci.user_id=?
                ''',
                (user_id,)
            )
            items = cur.fetchall() 
            if not items:
                return None

            total = 0.0
            for pid , name, price, stock, qty in items:
                total += float(price) * int(qty) 

            #Order yaratish 
            cur.execute(
                '''
                INSERT INTO orders(user_id, customer_name, phone, note, total_price, status, created_at)
                VALUES (?, ?, ?, ?, ?, 'new', ?)
                ''',
                (user_id, customer_name, phone, note, float(total), now)
            )
            order_id = cur.lastrowid

            #Order_items yozish + sklad kamaytirsh 
            for pid, name, price, stock, qty in items:
                line_total = float(price) * int(qty)
                cur.execute(
                    '''
                    INSERT INTO order_items (order_id, product_id, name_snapshot, price_snapshot, qty, line_total, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''',
                    (order_id, pid, name, float(price), int(qty), line_total, now)
                )
                # Sklad kamaytirish (0 dan pastga tushmasin)
                new_stock = max (0, int(stock) - int(qty))
                cur.execute("UPDATE products SET stock=? WHERE id=?," (new_stock, pid))

        
        cur.execute("DELETE FROM cart_items WHERE user_id=?", (user_id))

        con.commit()
        return order_id, total

    def get_order(self, order_id: int):
        with self._get_conn()as con:
            cur = con.cursor()
            cur.execute("SELECT id, user_id, customer_name, phone, note, total_price, status, created_at FROM orders WHERE id=?", (order_id,))
            o = cur.fetchone()
            if not o:
                return None 
            okeys = ["id","user_id", "customer_name", "phone", "note", "total_price", "status", "crated_at" ]
            order = dict(zip(okeys, o))

            cur.execute("SELECT product_id, name_snapshot, price_snapshot, qty, line_total FROM order_items WHERE order_id=?", (order_id,))
            rows = cur.fetchall()
            ikeys = ["prodect_id", "name", "price", "qty", "line_total"]
            items = [dict(zip(ikeys, r))for r in rows]
            order['items'] = items
            return order
