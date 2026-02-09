import random
import threading
import time
import uuid
from abc import ABC, abstractmethod
from queue import Queue

# =========================================================
# LOGGER SYSTEM
# =========================================================

class Logger(ABC):
    @abstractmethod
    def log(self, msg):
        pass


class ConsoleLogger(Logger):
    def log(self, msg):
        print(f"[LOG] {msg}")


class AsyncLogger(Logger):
    def __init__(self):
        self.queue = Queue()
        thread = threading.Thread(target=self.worker, daemon=True)
        thread.start()

    def worker(self):
        while True:
            msg = self.queue.get()
            print(f"[ASYNC LOG] {msg}")
            time.sleep(0.2)

    def log(self, msg):
        self.queue.put(msg)


logger = AsyncLogger()

# =========================================================
# MINI ORM
# =========================================================

DATABASE = {}


class BaseModel:
    table = None

    def __init__(self, **kwargs):
        self.id = str(uuid.uuid4())
        for k, v in kwargs.items():
            setattr(self, k, v)

    def save(self):
        if self.table not in DATABASE:
            DATABASE[self.table] = {}
        DATABASE[self.table][self.id] = self
        logger.log(f"{self.table} saved {self.id}")

    def delete(self):
        del DATABASE[self.table][self.id]
        logger.log(f"{self.table} deleted {self.id}")

    @classmethod
    def all(cls):
        return list(DATABASE.get(cls.table, {}).values())


class UserModel(BaseModel):
    table = "users"


class ProductModel(BaseModel):
    table = "products"

# =========================================================
# BANK SYSTEM
# =========================================================

class Account:
    def __init__(self, owner, balance):
        self.owner = owner
        self.balance = balance

    def deposit(self, amount):
        self.balance += amount
        logger.log(f"{self.owner} deposit {amount}")

    def withdraw(self, amount):
        self.balance -= amount
        logger.log(f"{self.owner} withdraw {amount}")


class SavingsAccount(Account):
    def add_interest(self):
        self.balance *= 1.1
        logger.log("Interest added")


class CreditAccount(Account):
    def withdraw(self, amount):
        self.balance -= amount * 1.05
        logger.log("Credit used")

# =========================================================
# PERMISSION SYSTEM
# =========================================================

def require_admin(func):
    def wrapper(self, *args, **kwargs):
        if not isinstance(self, Admin):
            raise Exception("Permission denied")
        return func(self, *args, **kwargs)
    return wrapper


class BaseUser:
    def __init__(self, name):
        self.name = name


class Admin(BaseUser):
    @require_admin
    def delete_user(self):
        logger.log("Admin deleted user")

# =========================================================
# GAME ENGINE
# =========================================================

class Entity(ABC):
    def __init__(self, name, hp, dmg):
        self.name = name
        self.hp = hp
        self.dmg = dmg

    def is_alive(self):
        return self.hp > 0

    def take_damage(self, d):
        self.hp -= d
        logger.log(f"{self.name} took {d} dmg HP={self.hp}")

    @abstractmethod
    def attack(self, other):
        pass


class Player(Entity):
    def attack(self, other):
        dmg = self.dmg * 2 if random.random() < 0.3 else self.dmg
        other.take_damage(dmg)


class Enemy(Entity):
    def attack(self, other):
        other.take_damage(self.dmg)


class Boss(Enemy):
    def attack(self, other):
        dmg = self.dmg * 3 if random.random() < 0.2 else self.dmg
        other.take_damage(dmg)


class GameEngine:
    def fight(self, a, b):
        while a.is_alive() and b.is_alive():
            a.attack(b)
            if b.is_alive():
                b.attack(a)
        winner = a if a.is_alive() else b
        logger.log(f"Winner {winner.name}")

# =========================================================
# MAIN TEST
# =========================================================

if __name__ == "__main__":

    # ORM test
    u = UserModel(name="Ali")
    u.save()

    p = ProductModel(title="Laptop", price=1000)
    p.save()

    # Bank test
    acc = SavingsAccount("Ali", 100)
    acc.deposit(50)
    acc.add_interest()

    # Permission
    admin = Admin("Boss")
    admin.delete_user()

    # Game
    hero = Player("Hero", 120, 20)
    boss = Boss("Dragon", 200, 25)
    game = GameEngine()
    game.fight(hero, boss)

    time.sleep(1)
