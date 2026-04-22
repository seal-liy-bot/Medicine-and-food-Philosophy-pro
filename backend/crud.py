# backend/crud.py
from sqlalchemy.orm import Session
import models, schemas

# --- Element 相关的操作 ---
def create_element(db: Session, element: schemas.ElementCreate):
    # element.dict() 在 Pydantic v2 中推荐使用 element.model_dump()
    db_element = models.Element(**element.dict())
    db.add(db_element)
    db.commit()
    db.refresh(db_element)
    return db_element

def get_elements(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Element).offset(skip).limit(limit).all()

# --- User 相关的操作 ---
def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def update_user_preferences(db: Session, user_id: int, prefs: schemas.UserUpdatePreferences):
    db_user = get_user(db, user_id)
    if db_user:
        # 直接更新 JSON 字段
        db_user.preferences = prefs.preferences
        db.commit()
        db.refresh(db_user)
    return db_user

# ... 保持原有的 crud 操作不变，新增以下内容 ...

def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(username=user.username, password=user.password, preferences={})
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def authenticate_user(db: Session, user: schemas.UserLogin):
    # 查找用户名且密码匹配的记录
    return db.query(models.User).filter(
        models.User.username == user.username,
        models.User.password == user.password
    ).first()