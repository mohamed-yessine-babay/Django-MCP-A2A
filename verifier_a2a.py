"""Tests automatiques de l'agent, sans lancer de serveur ni de réseau.
 
Lancement : python verifier_a2a.py
"""
import asyncio
import logging
import httpx
from a2a.client import ClientConfig, create_client
from a2a.helpers import new_text_message
from a2a.types import Role, SendMessageRequest, TaskState
 
from agent_bibliothecaire import CARTE, app
 
 
async def envoyer(client, texte, tache=None):
    message = new_text_message(texte, role=Role.ROLE_USER)
    if tache:
        message.task_id = tache.id
        message.context_id = tache.context_id
    async for reponse in client.send_message(SendMessageRequest(message=message)):
        return reponse.task
 
 
async def main():
    logging.disable(logging.WARNING)   # masque les journaux techniques du SDK
    # L'application de l'agent est appelée directement, en mémoire
    http = httpx.AsyncClient(transport=httpx.ASGITransport(app=app))
    config = ClientConfig(streaming=False, httpx_client=http)
    client = await create_client(CARTE, client_config=config)
 
    tache = await envoyer(client, "cherche prince")
    assert tache.status.state == TaskState.TASK_STATE_COMPLETED
 
    tache = await envoyer(client, "emprunte LIV-003")
    assert tache.status.state == TaskState.TASK_STATE_INPUT_REQUIRED
    tache = await envoyer(client, "non", tache)
    assert tache.status.state == TaskState.TASK_STATE_CANCELED
 
    tache = await envoyer(client, "emprunte LIV-002")          # déjà emprunté
    tache = await envoyer(client, "oui", tache)
    assert tache.status.state == TaskState.TASK_STATE_FAILED
 
    tache = await envoyer(client, "bonjour")
    assert tache.status.state == TaskState.TASK_STATE_REJECTED
 
    await client.close()
    print("Tous les tests passent.")
 
 
asyncio.run(main())
# ou : uv run python verifier_a2a.py