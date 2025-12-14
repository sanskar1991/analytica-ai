from fastapi import APIRouter

router = APIRouter(tags=["root"])

@router.get("/")
def root():
    return {
        "name": "llm-conversational-analytics",
        "status": "ok",
        "paths": {
            "health": "/healthz",
            "docs": "/docs",
            "upload": "/datasets/upload",
            "datasets": "/datasets",
            "ask": "/chat/ask",
        },
    }
