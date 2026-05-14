from typing import List, Optional, Dict, Any
from pydantic import BaseModel

# --- 元素 (Element) 的 schemas ---
class ElementBase(BaseModel):
    name: str
    category: Optional[str] = None
    description: Optional[str] = None
    tags: List[str] = []

class ElementCreate(ElementBase):
    pass

class ElementOut(ElementBase):
    id: int
    model_config = {"from_attributes": True}

# --- 用户 (User) 的 schemas ---
class UserUpdatePreferences(BaseModel):
    # 前端更新喜好时传的结构，Dict[str, Any] 代表任意合法的 JSON 对象
    preferences: Dict[str, Any]

class UserOut(BaseModel):
    id: int
    username: str
    preferences: Dict[str, Any]
    model_config = {"from_attributes": True}

class UserCreate(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

# --- AI 与推荐功能预留的 schemas ---
class AIAnalysisResult(BaseModel):
    constitution: str  # 体质，例如："湿热体质"
    description: str   # 症状描述
    recommended_tags: List[str]  # 推荐标签