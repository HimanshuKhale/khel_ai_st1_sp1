from typing import List, Optional
from pydantic import BaseModel, Field


class PlayerRef(BaseModel):
    id: Optional[int] = None
    name: str = "Unknown"


class MatchInfo(BaseModel):
    id: Optional[int] = None
    title: str = "Untitled Match"
    venue: Optional[str] = None


class InningsInfo(BaseModel):
    id: Optional[int] = None
    innings_number: int = 1
    batting_team: str
    bowling_team: str
    total_overs_limit: Optional[int] = 20


class BallEvent(BaseModel):
    over_number: int = Field(..., ge=0)
    ball_number: int = Field(..., ge=1)

    striker: PlayerRef
    non_striker: Optional[PlayerRef] = None
    bowler: Optional[PlayerRef] = None

    runs_off_bat: int = Field(0, ge=0)
    extras: int = Field(0, ge=0)
    extra_type: Optional[str] = ""

    is_legal_delivery: bool = True

    wicket_fell: bool = False
    wicket_type: Optional[str] = ""
    dismissed_player: Optional[PlayerRef] = None
    fielder_name: Optional[str] = None
    notes: Optional[str] = None


class InningsPayload(BaseModel):
    match: MatchInfo
    innings: InningsInfo
    balls: List[BallEvent] = []


class BattingFormPayload(BaseModel):
    player_id: int
    innings_payloads: List[InningsPayload]