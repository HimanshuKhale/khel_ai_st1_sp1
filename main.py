from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from schemas import InningsPayload, BattingFormPayload
from services import (
    build_match_scoreboard,
    build_innings_summary,
    build_batter_scorecard,
    get_top_batter,
    build_batting_form,
)

app = FastAPI(
    title="Student 1 Batting Intelligence API",
    description="Batting-focused analytics API for Khel AI MVP integration.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "status": "running",
        "api": "Student 1 Batting Intelligence API",
        "endpoints": [
            "/student1/match-scoreboard",
            "/student1/innings-summary",
            "/student1/batter-scorecard",
            "/student1/top-batter",
            "/student1/batting-form",
        ],
    }


@app.post("/student1/match-scoreboard")
def match_scoreboard(payload: InningsPayload):
    try:
        return build_match_scoreboard(payload)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/student1/innings-summary")
def innings_summary(payload: InningsPayload):
    try:
        return build_innings_summary(payload)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/student1/batter-scorecard")
def batter_scorecard(payload: InningsPayload):
    try:
        return build_batter_scorecard(payload)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/student1/top-batter")
def top_batter(payload: InningsPayload):
    try:
        return get_top_batter(payload)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/student1/batting-form")
def batting_form(payload: BattingFormPayload):
    try:
        return build_batting_form(payload)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))