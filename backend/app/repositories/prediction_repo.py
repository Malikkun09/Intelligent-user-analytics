from sqlalchemy import select
from backend.app.database.db import AsyncSessionLocal
from backend.app.models.prediction import Prediction


class PredictionRepository:
    def __init__(self, db: AsyncSessionLocal):
        self.db = db

    async def create(self, prediction: Prediction) -> Prediction:
        self.db.add(prediction)
        await self.db.commit()
        await self.db.refresh(prediction)
        return prediction

    async def get_by_user(self, user_id: int, limit: int = 10) -> list[Prediction]:
        result = await self.db.execute(
            select(Prediction)
            .where(Prediction.user_id == user_id)
            .order_by(Prediction.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_latest_by_user(self, user_id: int) -> Prediction:
        result = await self.db.execute(
            select(Prediction)
            .where(Prediction.user_id == user_id)
            .order_by(Prediction.created_at.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()
