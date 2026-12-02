from fastapi import APIRouter, Depends

from app.api.deps import get_current_admin_or_manager
from app.models import MetricsPlaceholder

router = APIRouter(
    prefix="/metrics",
    tags=["metrics"],
    dependencies=[Depends(get_current_admin_or_manager)],
)


@router.get("/", response_model=MetricsPlaceholder)
def read_metrics() -> MetricsPlaceholder:
    """Return the agreed placeholder without exposing fabricated metrics."""
    return MetricsPlaceholder()
