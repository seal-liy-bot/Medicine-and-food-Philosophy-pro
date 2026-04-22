# backend/database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# app_db 是你要在 MySQL 里提前建好的空数据库名
# 注意 root: 后面直接跟着 @，中间什么都不写，代表空密码
SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:@localhost:3306/app_db"

# 创建数据库引擎
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# 创建数据库会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 获取数据库会话的依赖函数 (后面写 API 时会用到)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()