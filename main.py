import os, httpx
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select
from sqlalchemy.orm import Session
from db import engine, digest, Student

ORG = os.environ["SARVAM_ORG_ID"]
WS = os.environ["SARVAM_WORKSPACE_ID"]
APP_ID = os.environ["SARVAM_APP_ID"]
KEY = os.environ["SARVAM_API_KEY"]
VERSION = os.getenv("SARVAM_APP_VERSION")
VARS = [v.strip() for v in os.getenv("AGENT_VARIABLES", "").split(",") if v.strip()]
app = FastAPI()

def student(authorization: str = Header("")):
    with Session(engine) as s:
        row = s.scalar(select(Student).where(
            Student.token_hash == digest(authorization.removeprefix("Bearer "))))
        if not row:
            raise HTTPException(401, "Sign in again")
        yield row

@app.get("/api/me")
def me(u: Student = Depends(student)):
    skills = [k.name for k in u.skills]
    values = {"student_name": u.name, "skills": ", ".join(skills),
              "next_step": next((x.title for x in u.steps if not x.done), "")}
    return {"config": {"org_id": ORG, "workspace_id": WS, "app_id": APP_ID,
                       "user_identifier": str(u.id)},
            "agent_variables": {k: values[k] for k in VARS if k in values},
            "name": u.name, "skills": skills,
            "roadmap": [{"title": x.title, "done": x.done} for x in u.steps]}

@app.get("/api/sarvam/orgs/{org}/workspaces/{ws}/apps/{app_id}/url")
async def signed_url(org: str, ws: str, app_id: str, u: Student = Depends(student)):
    if (org, ws, app_id) != (ORG, WS, APP_ID):
        raise HTTPException(403, "Agent not allowed")
    params = {"interaction_type": "call", "user_identifier": str(u.id),
              "user_identifier_type": "custom"}
    if VERSION:
        params["version"] = VERSION
    url = f"https://apps.sarvam.ai/api/app-runtime/orgs/{ORG}/workspaces/{WS}/apps/{APP_ID}/url"
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(url, params=params, headers={"X-API-Key": KEY})
    if r.is_error:
        print("Sarvam error", r.status_code, r.text[:500])
        raise HTTPException(502, f"Voice service returned {r.status_code}")
    return r.json()

app.mount("/", StaticFiles(directory="static", html=True))
