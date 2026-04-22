# backend/reset_db.py
from database import engine
import models

print("⏳ 正在删除旧的数据表...")
models.Base.metadata.drop_all(bind=engine)

print("✨ 正在根据最新的 models.py 创建新表...")
models.Base.metadata.create_all(bind=engine)

print("✅ 数据库重置完成！现在表里有 password 字段了。")