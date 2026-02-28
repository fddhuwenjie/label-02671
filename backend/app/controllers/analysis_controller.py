import logging

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.controllers.deps import get_current_user_id, require_admin, CurrentUser
from app.schemas.analysis import AnalysisCreateRequest, AnalysisTaskDTO, AnalysisDetailDTO
from app.schemas.common import ApiResponse, PageResponse
from app.services.analysis_service import AnalysisService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/analyses", tags=["Analysis"])


@router.get("", response_model=ApiResponse[PageResponse[AnalysisTaskDTO]])
async def list_analyses(
    page: int = 1,
    page_size: int = 20,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    service = AnalysisService(db)
    result = await service.list_analyses(page, page_size)
    return ApiResponse(data=result)


@router.post("", response_model=ApiResponse[AnalysisDetailDTO])
async def create_analysis(
    req: AnalysisCreateRequest,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    service = AnalysisService(db)
    result = await service.create_and_run(req, user_id)
    logger.info("Analysis created by user %d: %s", user_id, req.name)
    return ApiResponse(data=result)


@router.get("/{task_id}", response_model=ApiResponse[AnalysisDetailDTO])
async def get_analysis(
    task_id: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    service = AnalysisService(db)
    result = await service.get_analysis_detail(task_id)
    return ApiResponse(data=result)


@router.get("/{task_id}/report")
async def get_report(
    task_id: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    service = AnalysisService(db)
    report = await service.get_report_json(task_id)
    return JSONResponse(content=report)


@router.delete("/{task_id}", response_model=ApiResponse)
async def delete_analysis(
    task_id: int,
    admin: CurrentUser = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    service = AnalysisService(db)
    deleted = await service.delete_analysis(task_id)
    if not deleted:
        return ApiResponse(code=404, message="Analysis not found")
    logger.info("Analysis deleted by admin %s: id=%d", admin.username, task_id)
    return ApiResponse(message="Deleted successfully")
