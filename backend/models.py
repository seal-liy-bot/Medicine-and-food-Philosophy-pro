# backend/models.py
from sqlalchemy import Column, Integer, String, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

# 1. 用户表 (Users)
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password = Column(String(100), nullable=False) # 新增：密码字段
    preferences = Column(JSON, default={})

# 2. 元素表 (Elements) - 用于检索
class Element(Base):
    __tablename__ = "elements"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True, nullable=False) # 元素名称
    category = Column(String(50)) # 元素分类，方便前端筛选
    description = Column(String(255)) # 元素描述
    tags = Column(JSON, default=list)

# 3. 组合规则表 (Combinations) - 记录 A + B = C
class Combination(Base):
    __tablename__ = "combinations"

    id = Column(Integer, primary_key=True, index=True)
    # 这里为了简单，我们假设是两个元素组合成一个新元素
    element1_id = Column(Integer, ForeignKey("elements.id"), nullable=False)
    element2_id = Column(Integer, ForeignKey("elements.id"), nullable=False)
    # result_element_id 指向组合出的新元素
    result_element_id = Column(Integer, ForeignKey("elements.id"), nullable=False)