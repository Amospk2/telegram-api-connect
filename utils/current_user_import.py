
import logging
import random

from telethon.tl.functions.contacts import ImportContactsRequest
from telethon.tl.types import InputPhoneContact
from telethon.tl.functions.contacts import GetContactsRequest


async def get_or_import(
    phone,
    client
):
    contacts = await client(GetContactsRequest(hash=0))
    
    user = next(
        (u for u in contacts.users if hasattr(u, 'phone') and u.phone == phone.strip("+")),
        None
    )

    if not user:
        logging.error("Contato não encontrado, importando...")

        result = await client(ImportContactsRequest(
            contacts=[InputPhoneContact(
                client_id=random.randrange(-2**63, 2**63),
                phone=phone,
                first_name='teste',
                last_name=''
            )]
        ))
        user = result.users[0] if result.users else None

    return user