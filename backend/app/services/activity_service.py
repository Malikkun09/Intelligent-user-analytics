from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from backend.app.models.activity import Activity
from backend.app.repositories.activity_repo import ActivityRepository


class ActivityService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.activity_repo = ActivityRepository(db)

    async def create_activity(self, user_id: int, **kwargs) -> Activity:
        activity = Activity(user_id=user_id, **kwargs)
        return await self.activity_repo.create(activity)

    async def get_user_activities(self, user_id: int, skip: int = 0, limit: int = 100):
        return await self.activity_repo.get_by_user(user_id, skip=skip, limit=limit)

    async def get_all_activities(self, skip: int = 0, limit: int = 100):
        return await self.activity_repo.get_all(skip=skip, limit=limit)

    async def get_user_stats(self, user_id: int) -> dict:
        return await self.activity_repo.get_user_activities_aggregated(user_id)

    async def calculate_risk_score(self, activity: Activity) -> float:
        """Calculate risk score based on activity features"""
        score = 0.0

        # Session duration analysis
        if activity.session_duration:
            if activity.session_duration > 3600:  # > 1 hour
                score += 0.2
            elif activity.session_duration < 60:  # < 1 minute
                score += 0.3

        # Page views analysis
        if activity.page_views:
            if activity.page_views > 100:
                score += 0.2
            elif activity.page_views < 3:
                score += 0.1

        # Activity type risk
        high_risk_activities = ['purchase', 'transfer', 'withdraw']
        if activity.activity_type in high_risk_activities:
            score += 0.3

        return min(score, 1.0)  # Cap at 1.0
