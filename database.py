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



def add_user(self,telegram_id,full_name,phone_number):
        sql = """ insert into users(telegram_id,full_name,phone_number) values (?,?,?)"""
        self.manager(sql,(telegram_id,full_name,phone_number), commit=True)

def get_foods(self):
        sql = """ select * from users """ 
        self.manager(sql,commit=True)
        

        
def add_order(self,name,price):
        sql = """ insert into foods(name,price) values (?,?)"""
        self.manager(sql,(name,price), commit=True)

def food_selection(self):
        sql = """ select * from foods """
        self.manager(sql,commit=True)
        

def order_insert(self,user_id,food_id):
        sql = """ insert into orders(user_id,food_id) values (?,?)"""
        self.manager(sql,(user_id,food_id), commit=True)

def order_selection(self):
        sql = """ select * from orders """
        self.manager(sql,commit=True)
        
        
def get_user_orders(tg_id):
    return add_user(tg_id)


def get_active_orders(tg_id):
    return get_foods(tg_id, active=True)


def get_user_info(tg_id):
    return add_order(tg_id)


def count_user_orders(tg_id):
    return order_insert(tg_id)
