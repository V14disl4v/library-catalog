from typing import Generic, TypeVar
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from sqlalchemy import select, inspect

T = TypeVar("T")

class BaseRepository(Generic[T]):
    def __init__(self, session: AsyncSession, model: type[T]):
        self.session = session
        self.model = model

    async def get_by_id(self, id: UUID) -> T | None:
        return await self.session.get(self.model, id)

    async def create(self, **kwargs) -> T:
        obj = self.model(**kwargs)
        self.session.add(obj)
        await self.session.commit()
        await self.session.refresh(obj)
        return obj

    async def update(self, id: UUID, **kwargs) -> T | None:
        obj = await self.get_by_id(id)
        if obj is not None:
            for key, value in kwargs.items():
                setattr(obj, key, value)
            await self.session.commit()
            await self.session.refresh(obj)
        return obj

    async def delete(self, id: UUID) -> bool:
        obj = await self.get_by_id(id)
        if obj is not None:
            await self.session.delete(obj)
            await self.session.commit()
            return True
        return False

    async def get_all(self, limit: int = 0, offset: int = 100) -> list[T]:
        stmt = select(self.model).order_by(*inspect(self.model).primary_key).limit(limit).offset(offset)
        result = await self.session.scalars(stmt)
        return list(result.all())