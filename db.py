import hashlib, os
from dotenv import load_dotenv
from sqlalchemy import ForeignKey, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///skillway.db"))

class Base(DeclarativeBase): pass

class Student(Base):
    __tablename__ = "students"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    token_hash: Mapped[str] = mapped_column(unique=True)
    skills: Mapped[list["Skill"]] = relationship()
    steps: Mapped[list["RoadmapStep"]] = relationship(order_by="RoadmapStep.position")

class Skill(Base):
    __tablename__ = "skills"
    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"))
    name: Mapped[str]

class RoadmapStep(Base):
    __tablename__ = "roadmap_steps"
    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"))
    position: Mapped[int]
    title: Mapped[str]
    done: Mapped[bool] = mapped_column(default=False)

def digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()

Base.metadata.create_all(engine)
