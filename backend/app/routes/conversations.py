
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models import User, Conversation, Message
from app.routes.auth import get_current_user


router = APIRouter(tags=["Conversations"])


# 1. Récupérer toutes les conversations de l'utilisateur
@router.get("/conversations")
def get_conversations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversations = (
        db.query(Conversation)
        .filter(Conversation.user_id == current_user.id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )

    return {
        "success": True,
        "conversations": [
            {
                "id": str(conversation.id),
                "title": conversation.title,
                "conversation_type": conversation.conversation_type,
                "created_at": conversation.created_at,
                "updated_at": conversation.updated_at
            }
            for conversation in conversations
        ]
    }


# 2. Récupérer les messages d'une conversation
@router.get("/conversations/{conversation_id}/messages")
def get_messages(
    conversation_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.id == conversation_id,
            Conversation.user_id == current_user.id
        )
        .first()
    )

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation introuvable."
        )

    messages = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc())
        .all()
    )

    return {
        "success": True,
        "conversation_id": str(conversation.id),
        "messages": [
            {
                "id": str(message.id),
                "role": message.role,
                "content": message.content,
                "model_name": message.model_name,
                "sources": message.sources,
                "created_at": message.created_at
            }
            for message in messages
        ]
    }
