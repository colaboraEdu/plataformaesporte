"""Data Pipeline and Anomaly Detection API."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_role
from app.services.data_pipeline import DataPipeline

router = APIRouter(prefix="/pipeline", tags=["Data Pipeline"])
admin_required = require_role("admin")


@router.post("/ingest-odds")
async def trigger_odds_ingestion(
    provider: str = Query("simulated"),
    user_id: str = Depends(admin_required),
    db: AsyncSession = Depends(get_db),
):
    """Trigger odds data ingestion from provider."""
    pipeline = DataPipeline(db)
    stats = await pipeline.ingest_odds_from_provider()
    return {"provider": provider, "stats": stats}


@router.get("/anomalies")
async def detect_anomalies(
    user_id: str = Depends(admin_required),
    db: AsyncSession = Depends(get_db),
):
    """Detect anomalies in odds data."""
    pipeline = DataPipeline(db)
    anomalies = await pipeline.detect_anomalies()
    return {"total": len(anomalies), "anomalies": anomalies}


@router.get("/data-quality")
async def data_quality(
    db: AsyncSession = Depends(get_db),
):
    """Check data quality metrics."""
    pipeline = DataPipeline(db)
    quality = await pipeline.check_data_quality()
    return quality


@router.get("/model-drift")
async def model_drift(
    user_id: str = Depends(admin_required),
    db: AsyncSession = Depends(get_db),
):
    """Check for model drift indicators."""
    from sqlalchemy import select, func
    from app.models.prediction import Prediction, ModelVersion

    # Get active model versions
    versions_result = await db.execute(
        select(ModelVersion).where(ModelVersion.status.in_(["production", "champion"]))
    )
    versions = list(versions_result.scalars().all())

    drift_checks = []
    for version in versions:
        # Check recent predictions accuracy
        preds_result = await db.execute(
            select(Prediction)
            .where(Prediction.model_version_id == version.id, Prediction.was_correct != None)
            .order_by(Prediction.generated_at.desc())
            .limit(100)
        )
        predictions = list(preds_result.scalars().all())

        if predictions:
            accuracy = sum(1 for p in predictions if p.was_correct) / len(predictions)
            drift_checks.append({
                "model": version.model_id,
                "version": version.version,
                "recent_accuracy": round(accuracy, 3),
                "training_accuracy": version.accuracy,
                "samples": len(predictions),
                "drift_detected": abs(accuracy - (version.accuracy or 0.5)) > 0.1 if version.accuracy else False,
            })

    return {"models_checked": len(drift_checks), "drift_checks": drift_checks}
