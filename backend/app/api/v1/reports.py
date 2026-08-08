"""PDF Reports and email notification endpoints."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import HTMLResponse, JSONResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_auth
from app.services.pdf_service import PDFService
from app.services.email_service import EmailService
from app.services.opportunity_service import OpportunityEngine
from app.services.export_service import ExportService

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/opportunities/pdf")
async def download_opportunities_pdf(
    limit: int = Query(20, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Download opportunities report as PDF-ready HTML."""
    engine = OpportunityEngine(db)
    opps = await engine.generate_opportunities(limit=limit)

    opportunities_data = [
        {
            "rank": o.rank_position,
            "match": f"{o.home_team} vs {o.away_team}",
            "market": o.market_slug,
            "selection": o.selection_name,
            "odd": o.best_odd,
            "score": o.betvision_score,
            "ev": round(o.expected_value_pct, 1),
        }
        for o in opps
    ]

    metrics = [
        {"label": "Oportunidades", "value": str(len(opps))},
        {"label": "Score Médio", "value": f"{sum(o.betvision_score for o in opps) / len(opps):.0f}" if opps else "0"},
        {"label": "EV Médio", "value": f"{sum(o.expected_value_pct for o in opps) / len(opps):.1f}%" if opps else "0%"},
        {"label": "Melhor Score", "value": f"{max((o.betvision_score for o in opps), default=0):.0f}"},
    ]

    pdf_service = PDFService()
    html = pdf_service.generate_opportunity_report(opportunities_data, metrics)
    return HTMLResponse(content=html.decode("utf-8"), media_type="text/html")


@router.get("/performance/pdf")
async def download_performance_pdf(
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Download user performance report as PDF-ready HTML."""
    export_service = ExportService(db)
    perf = await export_service.export_performance_summary(user_id)

    pdf_service = PDFService()
    html = pdf_service.generate_performance_report(
        user_name="Usuário",
        performance_data=perf.get("summary", {}),
    )
    return HTMLResponse(content=html.decode("utf-8"), media_type="text/html")


@router.post("/email/welcome")
async def send_welcome_email(
    email: str = Query(...),
    name: str = Query("Usuário"),
):
    """Send welcome email (dev mode: prints to console)."""
    service = EmailService()
    success = service.send_welcome(email, name)
    return {"sent": success, "email": email}


@router.post("/email/reset-password")
async def send_reset_email(
    email: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """Send password reset email."""
    from app.models.user import User
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if user:
        reset_link = f"http://localhost:3100/recuperar-senha?token=demo-token"
        service = EmailService()
        service.send_password_reset(email, reset_link)

    return {"message": "If the email exists, a reset link has been sent"}
