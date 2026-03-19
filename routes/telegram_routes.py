from fastapi import APIRouter

from api.models.request_models import (
    CheckRepliesRequest,
    ConfirmationRequest,
    LogoutRequest,
    StartRequest,
    SendRequest,
    VerifyRequest
)

from api.domain import telegram_handle

router = APIRouter(
    prefix="",
    dependencies=[],
    responses={400: {"description": "Not found"}},
)

@router.post("/start")
async def start(req: StartRequest):
    return await telegram_handle.start(req=req)


@router.post("/verify")
async def verify(req: VerifyRequest):
    return await telegram_handle.verify(req=req)


@router.post("/send")
async def send(req: SendRequest):
    return await telegram_handle.send(req=req)


@router.post("/logout")
async def logout(req: LogoutRequest):
    return await telegram_handle.logout(req=req)

@router.post("/check-replies")
async def check_replies(req: CheckRepliesRequest):
    return await telegram_handle.check_replies(req=req)

@router.post("/send-confirmation")
async def send_confirmation(req: ConfirmationRequest):
    return await telegram_handle.send_confirmation(req=req)


