# backend/seed.py
from database import SessionLocal
import models


def seed_data():
    # 打开数据库会话
    db = SessionLocal()
    try:
        # ⚠️ 贴心保护：每次运行前先清空旧表里的数据，防止重复添加
        db.query(models.Element).delete()

        # 准备带有 tags 的全新种子数据
        elements_data = [
            models.Element(
                name="山药",
                category="药食同源",
                description="补脾养胃，生津益肺。适合气虚体质、脾虚者食用。",
                tags=["补气", "健脾", "平性", "甘味"]
            ),
            models.Element(
                name="赤小豆",
                category="药食同源",
                description="利水消肿，解毒排脓。适合湿热体质、水肿者食用。",
                tags=["祛湿", "清热", "平性", "酸味", "低热量"]
            ),
            models.Element(
                name="陈皮",
                category="药食同源",
                description="理气健脾，燥湿化痰。适合痰湿体质、气郁体质。",
                tags=["理气", "化痰", "温性", "苦味", "茶饮"]
            ),
            models.Element(
                name="枸杞子",
                category="药食同源",
                description="滋补肝肾，益精明目。适合阴虚体质、经常熬夜者。",
                tags=["滋阴", "平性", "甘味", "明目", "茶饮"]
            ),
            models.Element(
                name="薏苡仁 (薏米)",
                category="药食同源",
                description="利水渗透，健脾止泻。是中医祛湿的绝佳主食。",
                tags=["祛湿", "健脾", "凉性", "甘味", "主食"]
            ),
            models.Element(
                name="黄芪",
                category="中药材",
                description="补气固表，利尿托毒。气虚体质的首选核心药材。",
                tags=["补气", "温性", "甘味", "固表"]
            ),
            models.Element(
                name="当归",
                category="中药材",
                description="补血活血，调经止痛。适合血虚、血瘀体质。",
                tags=["活血", "补血", "温性", "甘味"]
            ),
            models.Element(
                name="菊花",
                category="药食同源",
                description="散风清热，平肝明目。适合湿热体质、容易上火者。",
                tags=["清热", "微寒", "苦味", "明目", "茶饮"]
            ),
            models.Element(
                name="茯苓",
                category="中药材",
                description="利水渗湿，健脾宁心。痰湿体质常用，药性非常温和。",
                tags=["祛湿", "健脾", "平性", "甘味", "安神"]
            )
        ]

        # 批量添加到数据库
        db.add_all(elements_data)
        db.commit()
        print("🌱 恭喜！包含 Tags 的中医种子数据已经成功种植到数据库中！")

    except Exception as e:
        print(f"❌ 种植失败，出现了小问题: {e}")
        db.rollback()
    finally:
        # 关闭会话
        db.close()


if __name__ == "__main__":
    seed_data()