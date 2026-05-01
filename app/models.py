from sqlalchemy import  String, BigInteger, select, update
from sqlalchemy.orm import mapped_column
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import BigInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class URL(Base):
    __tablename__ = "urls"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    original_url: Mapped[str] = mapped_column(String(1000), nullable=False)
    short_key: Mapped[str] = mapped_column(String(20), unique=True, index=True, nullable=False)
    click_count: Mapped[int] = mapped_column(default=0)

    
async def create_url_in_db(session: AsyncSession, url: URL) -> URL:
    session.add(url)
    await session.commit()
    await session.refresh(url)
    return url


async def get_url_by_key(session: AsyncSession, short_key: str) -> URL | None:
    result = await session.scalar(select(URL).where(URL.short_key == short_key))
    return result


async def increment_click(session: AsyncSession, short_key: str) -> int:
    result = await session.scalar(
        update(URL)
        .where(URL.short_key == short_key)
        .values(click_count=URL.click_count + 1)
        .returning(URL.click_count)
    )
    await session.commit()
    return result
