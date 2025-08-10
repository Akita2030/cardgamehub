from fastapi import APIRouter, Depends
from app.models.player import Player
from app.schemas.player import PlayerCreate
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, Path

from app.db.dependencies import get_session
from app.schemas.player import PlayerOut
from typing import List

router = APIRouter()

@router.post("/players/")
async def create_player(player: PlayerCreate):
    return {"message": f"Player {player.username} with email {player.email} created!"}

@router.get("/players/", response_model=List[PlayerOut])
async def get_players(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Player))
    players = result.scalars().all()
    return players
     
@router.get("/players/{player.id}", response_model=PlayerOut)
async def get_player_by_id(
    player_id: int = Path(..., gt=0),
    session: AsyncSession = Depends(get_session)
):
    result = await session.execute(select(Player).where(Player.id == player_id))
    player = result.scalar_one_or_none()

    if player is None:
        raise HTTPException(status_code=404, detail="Player not found!")
    
    return player