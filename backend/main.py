# backend/main.py
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import models, schemas, crud
from database import SessionLocal, engine
from fastapi.middleware.cors import CORSMiddleware
from fastapi import File, UploadFile
from typing import List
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


@app.get("/api/recommendations", response_model=List[schemas.ElementOut], tags=["Core Features"])
def get_hybrid_recommendations(
        constitution: str = Query("平和体质", description="用户的中医体质"),
        preferred_tags: Optional[List[str]] = Query(None, description="用户选中的偏好标签，如 ['茶饮', '甘味']"),
        db: Session = Depends(get_db)
):
    """
    V3.0 终极混合推荐引擎：中医禁忌规则 (安全底线) + Tag 偏好算法 (个性化)
    """
    # ==========================================
    # 第一层：知识规则层（老中医的“一票否决权”）
    # ==========================================
    # 1. 定义体质的【对症关键词】和【禁忌关键词】
    medical_rules = {
        "湿热体质": {"symptom": "清热", "taboo": ["温性", "热性", "大补"]},
        "阴虚体质": {"symptom": "滋阴", "taboo": ["温性", "热性", "辛味"]},
        "气虚体质": {"symptom": "补气", "taboo": ["寒性", "凉性", "破气"]},
        "痰湿体质": {"symptom": "化痰", "taboo": ["滋阴", "寒性"]},
        "阳虚体质": {"symptom": "温阳", "taboo": ["寒性", "凉性", "清热"]},
        "平和体质": {"symptom": "健脾", "taboo": ["大补", "大寒"]}
    }

    rule = medical_rules.get(constitution, medical_rules["平和体质"])
    taboo_tags = set(rule["taboo"])  # 拿到该体质的禁忌标签

    # 2. 从数据库拉取所有药材
    all_elements = db.query(models.Element).all()

    # 3. 执行“红线过滤”：只要药材的 tags 里包含了禁忌词，直接踢出候选池！
    safe_candidates = []
    for item in all_elements:
        item_tags = set(item.tags or [])
        # 如果该药材没有触碰禁忌红线，才允许进入安全池
        if not item_tags.intersection(taboo_tags):
            safe_candidates.append(item)

    # ==========================================
    # 第二层：内容推荐层（AI 的“精准投喂”）
    # ==========================================
    scored_candidates = []
    user_prefs = set(preferred_tags or [])

    for item in safe_candidates:
        item_tags = set(item.tags or [])
        score = 0

        # 加分项 A：如果药材符合该体质的【核心对症关键词】（如气虚吃补气），直接加 10 分的大权重！
        if rule["symptom"] in item_tags or rule["symptom"] in (item.description or ""):
            score += 10

        # 加分项 B：用户手动选中的偏好标签，命中一个加 2 分
        if user_prefs:
            match_count = len(user_prefs.intersection(item_tags))
            score += (match_count * 2)

        # 把药材和它的最终得分绑在一起
        scored_candidates.append((score, item))

    # 4. 根据总得分从高到低排序 (降序)
    scored_candidates.sort(key=lambda x: x[0], reverse=True)

    # 5. 提取排名前 5 的药食同源材料返回给前端
    final_recommendations = [item for score, item in scored_candidates]
    return final_recommendations[:5]