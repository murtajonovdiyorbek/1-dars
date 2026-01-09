import sqlite3

db = "restaurant.db"


def connect():
    return sqlite3.connect(db)


def create_tables():
    with connect() as conn:
        cur = conn.cursor()

        cur.execute("""
        create table if not exists users (
            id integer primary key autoincrement,
            telegram_id integer unique not null,
            full_name text not null,
            phone text not null
        )
        """)

        cur.execute("""
        create table if not exists foods (
            id integer primary key autoincrement,
            name text not null,
            price integer not null
        )
        """)

        cur.execute("""
        create table if not exists orders (
            id integer primary key autoincrement,
            user_id integer not null,
            food_id integer not null,
            quantity integer not null,
            status text not null,
            foreign key (user_id) references users(telegram_id),
            foreign key (food_id) references foods(id)
        )
        """)

        cur.execute("select count(*) from foods")
        if cur.fetchone()[0] == 0:
            foods = [
                ("burger", 25000),
                ("pizza", 45000),
                ("lavash", 30000),
                ("hot-dog", 20000),
                ("cola", 10000)
            ]
            cur.executemany(
                "insert into foods (name, price) values (?, ?)", foods
            )


def add_user(tg_id, name, phone):
        with connect() as conn:
            conn.execute(
                "insert into users (telegram_id, full_name, phone) values (?, ?, ?)",
                (tg_id, name, phone)
            )
        return True



def user_exists(tg_id):
    with connect() as conn:
        return conn.execute(
            "select 1 from users where telegram_id = ?",
            (tg_id,)
        ).fetchone()


def get_user(tg_id):
    with connect() as conn:
        return conn.execute(
            "select full_name, phone from users where telegram_id = ?",
            (tg_id,)
        ).fetchone()


def get_foods():
    with connect() as conn:
        return conn.execute(
            "select id, name, price from foods"
        ).fetchall()


def get_food(name):
    with connect() as conn:
        return conn.execute(
            "select id, name, price from foods where name = ?",
            (name,)
        ).fetchone()


def add_order(user_id, food_id, qty, status="pending"):
    with connect() as conn:
        conn.execute(
            "insert into orders (user_id, food_id, quantity, status) values (?, ?, ?, ?)",
            (user_id, food_id, qty, status)
        )
    return True


def user_orders(tg_id, active=False):
    query = """
    select o.id, f.name, o.quantity, f.price, o.status from orders o join foods f on o.food_id = f.id where o.user_id = ?
    """
    if active:
        query += " and o.status = 'pending'"

    query += " order by o.id desc"

    with connect() as conn:
        return conn.execute(query, (tg_id,)).fetchall()


def cancel_order(order_id, user_id):
    with connect() as conn:
        cur = conn.execute(
            """
            update orders set status = 'cancelled' where id = ? and user_id = ? and status = 'pending'
            """,
            (order_id, user_id)
        )
        return cur.rowcount > 0


def order_count(tg_id):
    with connect() as conn:
        return conn.execute(
            "select count(*) from orders where user_id = ?",
            (tg_id,)
        ).fetchone()[0]


def get_user_orders(tg_id):
    return user_orders(tg_id)


def get_active_orders(tg_id):
    return user_orders(tg_id, active=True)


def get_user_info(tg_id):
    return get_user(tg_id)


def count_user_orders(tg_id):
    return order_count(tg_id)