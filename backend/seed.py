# backend/seed.py
from database import SessionLocal, engine
import models

# 确保所有数据库表都已经创建
models.Base.metadata.create_all(bind=engine)

def seed_data():
    db = SessionLocal()
    try:
        # 1. 检查是否已经存在数据，避免重复运行导致数据重复
        if db.query(models.Element).first():
            print("💡 数据库中已经存在数据，跳过初始化。如果想重新生成，请先清空数据库。")
            return

        print("⏳ 开始填充「药食之道」初始数据...")

        # ==========================================
        # 阶段一：创建基础元素 (食材与药材，用于商城或搜索)
        # ==========================================
        e_shanyao = models.Element(name="山药", category="食材", description="温性，健脾养胃，补肺益肾")
        e_xiaomi = models.Element(name="小米", category="食材", description="凉性，健脾和胃，除烦安眠")
        e_hongdou = models.Element(name="赤小豆", category="药材", description="平性，利水消肿，解毒排脓")
        e_yimi = models.Element(name="薏苡仁", category="药材", description="凉性，健脾渗湿，清热排脓")
        e_danggui = models.Element(name="当归", category="药材", description="温性，补血活血，调经止痛")
        e_huangqi = models.Element(name="黄芪", category="药材", description="微温，补气固表，利尿托毒")

        # ==========================================
        # 阶段二：创建结果元素 (成品食谱，用于食谱展示)
        # ==========================================
        r_shanyao_xiaomi = models.Element(
            name="山药小米粥",
            category="食谱",
            description="养胃健脾，适合早餐食用，做法简单易操作"
        )
        r_hongdou_yimi = models.Element(
            name="红豆薏米水",
            category="食谱",
            description="清热祛湿，夏季佳饮，坚持饮用身体更轻松"
        )
        r_danggui_huangqi = models.Element(
            name="当归黄芪茶",
            category="食谱",
            description="气血双补，适合熬夜及体虚人群日常饮用"
        )

        # 批量将上述元素添加到数据库
        elements = [
            e_shanyao, e_xiaomi, e_hongdou, e_yimi, e_danggui, e_huangqi,
            r_shanyao_xiaomi, r_hongdou_yimi, r_danggui_huangqi
        ]
        db.add_all(elements)
        # 必须先 commit 一次，这样上面的元素才会生成真正的数据库 ID，后面的组合表才能使用
        db.commit()

        print("✅ 元素创建完成，正在建立组合规则...")

        # ==========================================
        # 阶段三：建立组合规则 (A + B = C)
        # ==========================================
        combinations = [
            # 山药 + 小米 = 山药小米粥
            models.Combination(
                element1_id=e_shanyao.id,
                element2_id=e_xiaomi.id,
                result_element_id=r_shanyao_xiaomi.id
            ),
            # 赤小豆 + 薏苡仁 = 红豆薏米水
            models.Combination(
                element1_id=e_hongdou.id,
                element2_id=e_yimi.id,
                result_element_id=r_hongdou_yimi.id
            ),
            # 当归 + 黄芪 = 当归黄芪茶
            models.Combination(
                element1_id=e_danggui.id,
                element2_id=e_huangqi.id,
                result_element_id=r_danggui_huangqi.id
            )
        ]

        db.add_all(combinations)
        db.commit()

        print("🎉 初始数据填充完毕！请刷新前端页面查看效果。")

    except Exception as e:
        db.rollback() # 发生异常时回滚，保证数据一致性
        print(f"❌ 数据填充失败: {e}")
    finally:
        db.close() # 释放数据库连接

if __name__ == "__main__":
    seed_data()