from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.dependencies import get_db
from app.core.errors import BadRequestError
from app.db import Database
from app.db.models import get_dataset

router = APIRouter(prefix="/charts", tags=["charts"])


@router.get("/{dataset_id}/available")
def available_charts(dataset_id: str, db: Database = Depends(get_db)) -> dict:
    """
    Simple endpoint to show chart types supported.
    Actual chart generation will be implemented in app/services/charts/.
    """
    ds = get_dataset(db, dataset_id)
    if not ds:
        raise BadRequestError("Dataset not found.", details={"dataset_id": dataset_id})

    return {
        "dataset_id": dataset_id,
        "supported_chart_types": ["line", "bar", "scatter", "histogram", "box"],
        "note": "Chart rendering will be added after analytics + LLM tool planning.",
    }
