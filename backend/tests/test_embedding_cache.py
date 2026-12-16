
import unittest
from unittest.mock import patch
from uuid import uuid4

from app.db.session import SessionLocal
from app.models.skill_embedding import SkillEmbedding
from app.services.embedding_cache_service import (
    get_or_create_skill_embedding,
)


class TestEmbeddingCache(unittest.TestCase):

    def setUp(self):
        self.db = SessionLocal()

        # ใช้ชื่อเฉพาะสำหรับแต่ละ test เพื่อไม่ชนกับข้อมูลจริง
        self.skill_name = f"cache_test_{uuid4().hex}"
        self.category = "Test Category"

    def tearDown(self):
        # ลบข้อมูลทดสอบออกจาก Database
        self.db.query(SkillEmbedding).filter(
            SkillEmbedding.normalized_name == self.skill_name,
            SkillEmbedding.category == self.category.casefold(),
        ).delete(synchronize_session=False)

        self.db.commit()
        self.db.close()

    @patch(
        "app.services.embedding_cache_service.generate_embedding"
    )
    def test_embedding_is_generated_only_once(self, mock_generate):

        # จำลองผลลัพธ์จาก Gemini
        mock_generate.return_value = [0.1, 0.2, 0.3]

        # ครั้งแรก: Cache Miss จึงต้องเรียก Gemini
        first_embedding = get_or_create_skill_embedding(
            db=self.db,
            normalized_name=self.skill_name,
            category=self.category,
        )

        self.assertEqual(first_embedding, [0.1, 0.2, 0.3])
        self.assertEqual(mock_generate.call_count, 1)

        # ครั้งที่สอง: Cache Hit จึงไม่ควรเรียก Gemini เพิ่ม
        second_embedding = get_or_create_skill_embedding(
            db=self.db,
            normalized_name=self.skill_name,
            category=self.category,
        )

        self.assertEqual(second_embedding, first_embedding)

        # ยืนยันว่า Gemini ถูกเรียกเพียงครั้งเดียว
        self.assertEqual(mock_generate.call_count, 1)

        print("\n[PASS] Embedding Cache Test")
        print("[PASS] Gemini API called only once")
        print("[PASS] Second request reused cached embedding")


if __name__ == "__main__":
    unittest.main()
