# backend/schemas.py
from pydantic import BaseModel
from typing import Optional, Dict, Any

# --- 元素 (Element) 的 schemas ---
class ElementBase(BaseModel):
    name: str
    category: Optional[str] = None
    description: Optional[str] = None

class ElementCreate(ElementBase):
    pass

class ElementOut(ElementBase):
    id: int
    # 删掉 Config 类，使用 model_config 字典
    model_config = {"from_attributes": True}

# --- 用户 (User) 的 schemas ---
class UserUpdatePreferences(BaseModel):
    # 前端更新喜好时传的结构，Dict[str, Any] 代表任意合法的 JSON 对象
    preferences: Dict[str, Any]

class UserOut(BaseModel):
    id: int
    username: str
    preferences: Dict[str, Any]
    # 删掉 Config 类，使用 model_config 字典
    model_config = {"from_attributes": True}
# ... 保持原有的 schemas 不变，新增以下内容 ...

class UserCreate(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str