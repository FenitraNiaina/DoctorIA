from app.models import User, Conversation, Message

models = [User, Conversation, Message]

for model in models:
    print(f"\n========== TABLE : {model.__table__.name} ==========")

    for column in model.__table__.columns:
        print(
            f"Nom : {column.name} | "
            f"Type : {column.type} | "
            f"Nullable : {column.nullable} | "
            f"Défaut : {column.default}"
        )