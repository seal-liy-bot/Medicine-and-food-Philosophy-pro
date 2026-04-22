# backend/main.py
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import models, schemas, crud
from database import SessionLocal, engine
from fastapi.middleware.cors import CORSMiddleware
from fastapi import File, UploadFile
import asyncio

# 初始化时在数据库中生成所有表结构 (如果表已存在则不会覆盖)
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="My Backend System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # 允许所有前端地址访问，开发阶段方便测试
    allow_credentials=True,
    allow_methods=["*"], # 允许所有方法 (GET, POST, PUT, 等)
    allow_headers=["*"],
)

# 依赖注入：每个请求获取一个独立的数据库 Session，请求结束后自动关闭
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/elements/", response_model=schemas.ElementOut, tags=["Elements"])
def create_element(element: schemas.ElementCreate, db: Session = Depends(get_db)):
    return crud.create_element(db=db, element=element)

@app.get("/elements/", response_model=list[schemas.ElementOut], tags=["Elements"])
def read_elements(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_elements(db, skip=skip, limit=limit)

@app.put("/users/{user_id}/preferences", response_model=schemas.UserOut, tags=["Users"])
def update_preferences(user_id: int, prefs: schemas.UserUpdatePreferences, db: Session = Depends(get_db)):
    db_user = crud.update_user_preferences(db, user_id, prefs)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user

# ... 保持原有的 main.py 代码不变，新增以下路由 ...

@app.post("/users/register", response_model=schemas.UserOut, tags=["Users"])
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # 检查用户名是否已存在
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    return crud.create_user(db=db, user=user)

@app.post("/users/login", response_model=schemas.UserOut, tags=["Users"])
def login_user(user: schemas.UserLogin, db: Session = Depends(get_db)):
    db_user = crud.authenticate_user(db, user)
    if not db_user:
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    return db_user


@app.post("/ai/analyze-tongue", response_model=schemas.AIAnalysisResult, tags=["AI Features"])
async def analyze_tongue(file: UploadFile = File(...)):
    """
    【预留接口】接收前端上传的舌苔照片，调用大模型视觉接口进行分析。
    目前返回模拟的占位数据。
    """
    # 1. 验证文件类型
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="请上传图片文件")

    # 2. 模拟 AI 思考的延迟 (比如大模型需要 2 秒钟处理)
    await asyncio.sleep(2)

    # 3. TODO: 未来这里将替换为调用 智谱GLM-4V、GPT-4o 或文心一言视觉大模型的代码
    # image_bytes = await file.read()
    # ai_result = call_llm_vision_api(image_bytes)

    # 4. 返回模拟数据，供前端提前对接 UI
    return {
        "constitution": "痰湿体质",
        "description": "检测到舌苔白腻，舌体边缘有齿痕。提示近期脾胃运化不佳，体内湿气较重。",
        "recommended_tags": ["祛湿气", "养脾胃", "温性"]
    }


@app.get("/users/{user_id}/recommendations", response_model=list[schemas.ElementOut], tags=["Recommendations"])
def get_personalized_recommendations(user_id: int, limit: int = 5, db: Session = Depends(get_db)):
    """
    【预留接口】根据用户的健康标签、历史收藏等数据，推荐食谱和药材。
    """
    # 1. 获取用户信息和偏好
    db_user = crud.get_user(db, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    user_prefs = db_user.preferences or {}

    # TODO: 未来这里可以接入协同过滤算法，或者把 user_prefs 发给大模型让它做推荐决策

    # 2. 当前的“伪推荐”逻辑：根据用户设定的“调理目标(goal)”做简单的文本匹配
    goals_str = user_prefs.get("goal", "")  # 例如："养脾胃、祛湿气"

    # 查出所有食谱和药材
    all_elements = db.query(models.Element).all()

    recommended = []
    for el in all_elements:
        # 如果食谱的描述里包含了用户的调理目标关键词，就加进推荐列表
        if any(keyword in (el.description or "") for keyword in goals_str.split('、')):
            recommended.append(el)

    # 如果没匹配到，就随机返回几个兜底
    if not recommended:
        recommended = all_elements[:limit]

    return recommended[:limit]