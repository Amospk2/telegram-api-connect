import asyncio
from datetime import timezone
import random

from telethon import TelegramClient
from telethon.sessions import StringSession

from api.models.request_models import (
    CheckRepliesRequest,
    ConfirmationRequest,
    LogoutRequest,
    StartRequest,
    SendRequest,
    VerifyRequest
)
from api.utils.current_user_import import get_or_import
from api.utils.auth_cache import SessionCache
from telethon.tl.functions.messages import GetHistoryRequest, SendMediaRequest
from telethon.tl.types import InputMediaPoll, MessageMediaPoll, Poll, PollAnswer, TextWithEntities

API_ID = 123456
API_HASH = ""


async def start(req: StartRequest):
    client = TelegramClient(StringSession(), API_ID, API_HASH)
    await client.connect()

    await client.send_code_request(req.phone)
    SessionCache.pending_clients[req.phone] = client

    return {"status": "code_sent", "phone": req.phone}



async def verify(req: VerifyRequest):
    client = SessionCache.pending_clients.get(req.phone)
    if not client:
        return {"error": "Sessão não encontrada, reinicie o fluxo."}

    await client.sign_in(req.phone, req.code)
    session_string = client.session.save()

    await client.disconnect()
    del SessionCache.pending_clients[req.phone]

    return {"status": "authenticated", "session": session_string}


async def send(req: SendRequest):

    client = TelegramClient(StringSession(req.session_string), API_ID, API_HASH)

    await client.connect()

    await client.send_message(
        entity=await get_or_import(
            phone=req.to, 
            client=client,
        ),
        message=req.message
    )


    await client.disconnect()

    return {"status": "sent"}


async def logout(req: LogoutRequest):
    client = TelegramClient(StringSession(req.session_string), API_ID, API_HASH)
    await client.connect()

    await client.log_out()
    await client.disconnect()

    return {"status": "logged_out"}



def handle_media_pool(
    msg: list,
    messages: list
):
    media_pool: MessageMediaPoll = msg.media.results
    for result in media_pool.results:
        print(f"Opção {result.option}: {result.voters} votos — chosen: {result.chosen}")
        
        if result.chosen:
            messages.append({
                "id": msg.id,
                "text": msg.message,
                "date": msg.date.isoformat(),
                "result": result
            })

def handle_msg(
    history,
    results,
    after,
    phone
):
    messages = []
    for msg in history.messages:
        
        if not msg.message and not msg.media:
            continue
        
        if after and msg.date <= after:
            continue


        if msg.media and isinstance(msg.media, MessageMediaPoll):
            handle_media_pool(msg=msg, messages=messages)
        else:
            messages.append({
                "id": msg.id,
                "text": msg.message,
                "date": msg.date.isoformat(),
            })

    results.append({
        "phone": phone,
        "status": "ok",
        "has_reply": len(messages) > 0,
        "messages": messages
    })


async def check_replies(req: CheckRepliesRequest):

    client = TelegramClient(
        StringSession(req.session_string), 
        API_ID, 
        API_HASH
    )

    await client.connect()

    after = req.after_date
    if after and after.tzinfo is None:
        after = after.replace(tzinfo=timezone.utc)

    results = []

    for phone in req.phones:
        try:
            user = await get_or_import(
                phone=phone, 
                client=client,
            )

            history = await client(
                GetHistoryRequest(
                    peer=user,
                    limit=req.limit,
                    offset_date=None,
                    offset_id=0,
                    max_id=0,
                    min_id=0,
                    add_offset=0,
                    hash=0
                )
            )

            handle_msg(
                history=history,
                after=after,
                phone=phone,
                results=results
            )

        except Exception as e:
            results.append({"phone": phone, "status": "error", "error": str(e)})

    await client.disconnect()
    return {"results": results}



async def send_confirmation(req: ConfirmationRequest):
    client = TelegramClient(StringSession(req.session_string), API_ID, API_HASH)
    await client.connect()

    results = []

    for phone in req.phones:
        try:
            user = await get_or_import(
                phone=phone, 
                client=client,
            )

            await client(SendMediaRequest(
                peer=user,
                media=InputMediaPoll(
                    poll=Poll(
                        id=random.randrange(-2**63, 2**63),
                        question=TextWithEntities(
                            text="Deseja continuar recebendo mensagens?",
                            entities=[]
                        ),
                        answers=[
                            PollAnswer(
                                text=TextWithEntities(text="✅ Sim, continuar", entities=[]),
                                option=b"1"
                            ),
                            PollAnswer(
                                text=TextWithEntities(text="❌ Não, cancelar", entities=[]),
                                option=b"2"
                            ),
                        ],
                        closed=False,
                        public_voters=False,

                    )
                ),
                message=""
            ))

            results.append({"phone": phone, "status": "sent"})

        except Exception as e:
            results.append({"phone": phone, "status": "error", "error": str(e)})

        await asyncio.sleep(3)

    await client.disconnect()
    return {"results": results}