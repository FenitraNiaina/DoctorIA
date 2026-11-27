
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from google.genai.errors import ServerError

from app.database.connection import get_db
from app.models import User, Conversation
from app.routes.auth import get_current_user
from app.services.ai_service import generate_response
from app.services.conversation_service import (
    create_conversation,
    save_message,
    get_conversation_messages
)

import traceback

router = APIRouter()


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)
    conversation_id: UUID | None = None


@router.post("/chat")
async def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Le message ne peut pas être vide."
        )

    try:
        # 1. Récupérer ou créer une conversation
        if request.conversation_id:
            conversation = (
                db.query(Conversation)
                .filter(
                    Conversation.id == request.conversation_id,
                    Conversation.user_id == current_user.id
                )
                .first()
            )

            if not conversation:
                raise HTTPException(
                    status_code=404,
                    detail="Conversation introuvable."
                )

        else:
            conversation = create_conversation(
                db=db,
                user_id=current_user.id,
                title=message[:80],
                conversation_type="medical"
            )

        # 2. Charger l'historique depuis PostgreSQL
        previous_messages = get_conversation_messages(
            db,
            conversation.id
        )

        history = [
            {
                "role": item.role,
                "content": item.content
            }
            for item in previous_messages
        ]

        # 3. Enregistrer la question
        save_message(
            db=db,
            conversation_id=conversation.id,
            role="user",
            content=message
        )

        # 4. Générer la réponse IA
        reply = await generate_response(message, history)

        # 5. Enregistrer la réponse IA
        save_message(
            db=db,
            conversation_id=conversation.id,
            role="assistant",
            content=reply
        )

        return {
            "success": True,
            "conversation_id": str(conversation.id),
            "reply": reply
        }

    except HTTPException:
        raise

    except ValueError as error:
        print("ERREUR CONFIGURATION :", repr(error))
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except ServerError as error:
        print("ERREUR SERVEUR GEMINI :", repr(error))
        raise HTTPException(
            status_code=503,
            detail="Le serveur Gemini est temporairement indisponible."
        )

    except Exception as error:
        db.rollback()

        print("\n========== TRACEBACK COMPLET ==========")
        traceback.print_exc()
        print("=======================================\n")

        raise HTTPException(
            status_code=500,
            detail="Impossible de traiter le message."
        )
