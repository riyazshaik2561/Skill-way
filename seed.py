import secrets
from sqlalchemy.orm import Session
from db import engine, digest, Student, Skill, RoadmapStep

token = secrets.token_urlsafe(32)
with Session(engine) as s:
    s.add(Student(name="Test Student", token_hash=digest(token),
        skills=[Skill(name="Python basics")],
        steps=[RoadmapStep(position=1, title="Build a small API"),
               RoadmapStep(position=2, title="Learn SQL joins")]))
    s.commit()
print("Test session token:", token)
