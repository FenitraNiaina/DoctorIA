
import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models import User, Conversation, Message


def current_datetime():
    """Retourne la date UTC sans fuseau horaire."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def create_conversation(
    db: Session,
    user_id: uuid.UUID,
    title: str = None,
    conversation_type: str = "medical"
):
    """Créer une conversation pour un utilisateur."""

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise ValueError("Utilisateur introuvable.")

    now = current_datetime()

    conversation = Conversation(
        id=uuid.uuid4(),
        user_id=user_id,
        title=title,
        conversation_type=conversation_type,
        created_at=now,
        updated_at=now
    )

    try:
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        return conversation

    except Exception:
        db.rollback()
        raise


def save_message(
    db: Session,
    conversation_id: uuid.UUID,
    role: str,
    content: str,
    model_name: str = None,
    sources: list = None,
    metadata: dict = None
):
    """Enregistrer un message dans une conversation."""

    conversation = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id)
        .first()
    )

    if not conversation:
        raise ValueError("Conversation introuvable.")

    message = Message(
        id=uuid.uuid4(),
        conversation_id=conversation_id,
        role=role,
        content=content,
        model_name=model_name,
        sources=sources,
        metadata=metadata,
        created_at=current_datetime()
    )

    try:
        db.add(message)
        conversation.updated_at = current_datetime()

        db.commit()
        db.refresh(message)

        return message

    except Exception:
        db.rollback()
        raise


def get_user_conversations(db: Session, user_id: uuid.UUID):
    """Récupérer les conversations d'un utilisateur."""

    return (
        db.query(Conversation)
        .filter(Conversation.user_id == user_id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )


def get_conversation_messages(
    db: Session,
    conversation_id: uuid.UUID
):
    """Récupérer les messages d'une conversation."""

    return (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc())
        .all()
    )
