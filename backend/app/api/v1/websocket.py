"""WebSocket endpoint for real-time odds and match updates."""

import asyncio
import json
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.database import async_session_factory
from app.models.sports import Match, Team, Season, Competition
from app.models.odds import OddsSnapshot, Bookmaker, Selection, Market

router = APIRouter(tags=["WebSocket"])


class ConnectionManager:
    """Manage WebSocket connections and broadcast updates."""

    def __init__(self):
        self.active_connections: list[WebSocket] = []
        self._running = False

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active_connections.append(ws)

    def disconnect(self, ws: WebSocket):
        if ws in self.active_connections:
            self.active_connections.remove(ws)

    async def broadcast(self, message: dict):
        dead = []
        for conn in self.active_connections:
            try:
                await conn.send_json(message)
            except Exception:
                dead.append(conn)
        for conn in dead:
            self.active_connections.remove(conn)

    async def start_live_updates(self):
        """Broadcast live match updates every 30 seconds."""
        self._running = True
        while self._running:
            try:
                if self.active_connections:
                    async with async_session_factory() as db:
                        # Get live matches
                        result = await db.execute(
                            select(Match)
                            .options(
                                joinedload(Match.home_team),
                                joinedload(Match.away_team),
                                joinedload(Match.season).joinedload(Season.competition),
                            )
                            .where(Match.status == "live")
                            .limit(10)
                        )
                        live_matches = list(result.unique().scalars().all())

                        # Get latest odds snapshots
                        odds_result = await db.execute(
                            select(OddsSnapshot)
                            .order_by(OddsSnapshot.captured_at.desc())
                            .limit(50)
                        )
                        latest_odds = list(odds_result.scalars().all())

                        if live_matches:
                            await self.broadcast({
                                "type": "live_update",
                                "timestamp": datetime.now(timezone.utc).isoformat(),
                                "matches": [
                                    {
                                        "id": str(m.id),
                                        "home": m.home_team.name,
                                        "away": m.away_team.name,
                                        "score": f"{m.home_score or 0}-{m.away_score or 0}",
                                        "elapsed": m.elapsed_minutes,
                                        "competition": m.season.competition.name if m.season and m.season.competition else "",
                                    }
                                    for m in live_matches
                                ],
                                "odds_updates": len(latest_odds),
                            })
            except Exception as e:
                print(f"WebSocket broadcast error: {e}")

            await asyncio.sleep(30)

    def stop(self):
        self._running = False


manager = ConnectionManager()


@router.websocket("/ws/live")
async def websocket_live(ws: WebSocket):
    """WebSocket for live match and odds updates."""
    await manager.connect(ws)
    try:
        # Send initial connection confirmation
        await ws.send_json({
            "type": "connected",
            "message": "Connected to BetVision live feed",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })

        # Keep connection alive, listening for client messages
        while True:
            data = await ws.receive_text()
            msg = json.loads(data)

            if msg.get("type") == "subscribe_match":
                match_id = msg.get("match_id")
                await ws.send_json({
                    "type": "subscribed",
                    "match_id": match_id,
                    "message": f"Subscribed to match {match_id}",
                })

            elif msg.get("type") == "ping":
                await ws.send_json({"type": "pong"})

    except WebSocketDisconnect:
        manager.disconnect(ws)
    except Exception:
        manager.disconnect(ws)
