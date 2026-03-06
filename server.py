import asyncio
from typing import Annotated
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import select

# 1. Настройка базы (SQLite)
DATABASE_URL = "sqlite+aiosqlite:///./test.db"
engine = create_async_engine(DATABASE_URL)
async_session = async_sessionmaker(engine, expire_on_commit=False)

# 2. Модели БД
class Base(DeclarativeBase):
    pass

class Grade(Base):
    __tablename__ = "grades"
    id: Mapped[int] = mapped_column(primary_key=True)
    subject: Mapped[str] = mapped_column()
    grade: Mapped[int] = mapped_column()

# 3. Схемы Pydantic
class SchemaCreateAll(BaseModel):
    grade: int
    subject: str

# 4. Зависимость для сессии
async def get_session():
    async with async_session() as session:
        yield session

SessionDep = Annotated[AsyncSession, Depends(get_session)]

app = FastAPI()

# Создание таблиц при старте
@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

# 5. Эндпоинты
@app.post("/grades")
async def add_grade(data: SchemaCreateAll, session: SessionDep):
    try:
        new_grade = Grade(grade=data.grade, subject=data.subject)
        session.add(new_grade)
        await session.commit()
        await session.refresh(new_grade)
        return {"ok": True, "id": new_grade.id} # Кавычки исправлены
    except Exception as e:
        print(f"Ошибка при сохранении: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/grades")
async def get_grades(session: SessionDep):
    try:
        query = select(Grade)
        result = await session.execute(query)
        return result.scalars().all()
    except Exception as e:
        print(f"Ошибка при получении: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)







