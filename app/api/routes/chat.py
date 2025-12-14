from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.dependencies import get_db
from app.core.errors import BadRequestError
from app.db import Database
from app.db.models import get_chat_history, get_dataset, insert_chat_message
from app.domain.schemas import AskRequest, AskResponse

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/ask", response_model=AskResponse)
def ask_question(req: AskRequest, db: Database = Depends(get_db)) -> AskResponse:
    ds = get_dataset(db, req.dataset_id)
    if not ds:
        raise BadRequestError("Dataset not found.", details={"dataset_id": req.dataset_id})

    # Save user message
    insert_chat_message(db, req.dataset_id, role="user", content=req.question)

    # MVP behavior (no LLM yet in routes):
    # We respond using only metadata columns/stats collected at upload time.
    md = ds.get("metadata", {}) or {}
    cols = md.get("columns", [])
    col_names = [c.get("name") for c in cols]

    answer = (
        "MVP response (LLM not wired yet).\n"
        f"- Dataset has {ds.get('n_rows')} rows and {ds.get('n_cols')} columns.\n"
        f"- Columns: {', '.join([str(x) for x in col_names])}"
    )

    # Save assistant message
    insert_chat_message(db, req.dataset_id, role="assistant", content=answer)

    return AskResponse(
        dataset_id=req.dataset_id,
        answer=answer,
        assumptions=["This is a metadata-only answer; LLM + analytics engine will be added next."],
        computed={"n_rows": ds.get("n_rows"), "n_cols": ds.get("n_cols")},
        chart_path=None,
        confidence=0.35,
        citations=[
            {
                "type": "dataset_metadata",
                "dataset_id": req.dataset_id,
                "fields_used": ["n_rows", "n_cols", "columns"],
            }
        ],
    )


@router.get("/history/{dataset_id}")
def chat_history(dataset_id: str, limit: int = 20, db: Database = Depends(get_db)) -> dict:
    ds = get_dataset(db, dataset_id)
    if not ds:
        raise BadRequestError("Dataset not found.", details={"dataset_id": dataset_id})
    return {"dataset_id": dataset_id, "messages": get_chat_history(db, dataset_id, limit=limit)}
