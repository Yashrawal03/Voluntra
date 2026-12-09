import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select, func
from app.models.user import User
from app.models.event import Event

engine = create_async_engine("sqlite+aiosqlite:///./voluntra.db")
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def check():
    async with async_session() as db:
        users = (await db.execute(select(func.count(User.id)))).scalar()
        test_users = (await db.execute(select(func.count(User.id)).where(User.email.like('%test%')))).scalar()
        events = (await db.execute(select(func.count(Event.id)))).scalar()
        test_events = (await db.execute(select(func.count(Event.id)).where(Event.title.like('%test%')))).scalar()
        print(f"Users: {users}, Test Users: {test_users}")
        print(f"Events: {events}, Test Events: {test_events}")

asyncio.run(check())
