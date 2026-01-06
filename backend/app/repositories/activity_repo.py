from sqlalchemy import select, func
from backend.app.database.db import AsyncSessionLocal
from backend.app.models.activity import Activity


class ActivityRepository:
    def __init__(self, db: AsyncSessionLocal):
        self.db = db

    async def create(self, activity: Activity) -> Activity:
        self.db.add(activity)
        await self.db.commit()
        await self.db.refresh(activity)
        return activity

    async def get_by_user(self, user_id: int, skip: int = 0, limit: int = 100) -> list[Activity]:
        result = await self.db.execute(
            select(Activity)
            .where(Activity.user_id == user_id)
            .order_by(Activity.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Activity]:
        result = await self.db.execute(
            select(Activity)
            .order_by(Activity.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def count_by_user(self, user_id: int) -> int:
        result = await self.db.execute(
            select(func.count()).where(Activity.user_id == user_id)
        )
        return result.scalar()

    async def get_user_activities_aggregated(self, user_id: int) -> dict:
        """Get aggregated statistics for a user's activities"""
        result = await self.db.execute(
            select(
                func.count(Activity.id).label('total_activities'),
                func.avg(Activity.session_duration).label('avg_session_duration'),
                func.sum(Activity.page_views).label('total_page_views'),
                func.avg(Activity.risk_score).label('avg_risk_score')
            ).where(Activity.user_id == user_id)
        )
        row = result.one()
        return {
            "total_activities": row.total_activities or 0,
            "avg_session_duration": float(row.avg_session_duration) if row.avg_session_duration else 0,
            "total_page_views": row.total_page_views or 0,
            "avg_risk_score": float(row.avg_risk_score) if row.avg_risk_score else 0
        }
