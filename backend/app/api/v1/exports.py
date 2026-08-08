"""Export API — CSV, JSON, XLSX reports."""

import uuid

from fastapi import APIRouter, Depends, Query
from fastapi.responses import PlainTextResponse, JSONResponse, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_auth
from app.services.export_service import ExportService
from app.services.xlsx_service import XLSXService
from app.services.opportunity_service import OpportunityEngine

router = APIRouter(prefix="/exports", tags=["Exports"])


@router.get("/opportunities/csv")
async def export_opportunities_csv(
    limit: int = Query(200, le=1000),
    db: AsyncSession = Depends(get_db),
):
    """Export opportunities as CSV file."""
    service = ExportService(db)
    csv_data = await service.export_opportunities_csv(limit)
    return PlainTextResponse(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=betvision-opportunities.csv"},
    )


@router.get("/backtest/{backtest_id}/report")
async def export_backtest_report(
    backtest_id: uuid.UUID,
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Export backtest report as JSON."""
    service = ExportService(db)
    report = await service.export_backtest_report(str(backtest_id))
    return JSONResponse(content=report)


@router.get("/performance/summary")
async def export_performance_summary(
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Export user performance summary."""
    service = ExportService(db)
    report = await service.export_performance_summary(user_id)
    return JSONResponse(content=report)


# ── XLSX Exports (§33) ──────────────────────────────────────────────────

@router.get("/opportunities/xlsx")
async def export_opportunities_xlsx(
    limit: int = Query(200, le=500),
    db: AsyncSession = Depends(get_db),
):
    """Export opportunities as XLSX spreadsheet."""
    engine = OpportunityEngine(db)
    opps = await engine.generate_opportunities(limit=limit)
    opportunities_data = [
        {
            "rank": o.rank_position, "betvision_score": o.betvision_score,
            "match": f"{o.home_team} vs {o.away_team}", "competition": o.competition,
            "market": o.market_slug, "selection": o.selection_name,
            "best_odd": o.best_odd, "best_bookmaker": o.best_bookmaker,
            "model_probability": o.model_probability, "implied_probability": o.implied_probability,
            "expected_value_pct": o.expected_value_pct, "confidence": o.confidence,
            "risk_level": o.risk_level, "data_quality_score": o.data_quality_score,
            "explanation": o.explanation,
        }
        for o in opps
    ]

    xlsx_service = XLSXService()
    data = xlsx_service.export_opportunities(opportunities_data)
    return Response(content=data, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": "attachment; filename=betvision-opportunities.xlsx"})


@router.get("/performance/xlsx")
async def export_performance_xlsx(
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Export user performance as XLSX."""
    service = ExportService(db)
    perf = await service.export_performance_summary(user_id)

    xlsx_service = XLSXService()
    data = xlsx_service.export_performance(perf)
    return Response(content=data, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": "attachment; filename=betvision-performance.xlsx"})
