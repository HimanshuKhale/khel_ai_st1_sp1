# Student 1 Batting Intelligence API

This FastAPI service provides five batting-focused endpoints for Khel AI MVP.

## Endpoints

- POST `/student1/match-scoreboard`
- POST `/student1/innings-summary`
- POST `/student1/batter-scorecard`
- POST `/student1/top-batter`
- POST `/student1/batting-form`

## Run locally

```bash
pip install -r requirements.txt
uvicorn main:app --reload