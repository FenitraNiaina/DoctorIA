from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.services.medical_rag import index_pdf



from pydantic import BaseModel, Field
from app.services.medical_rag import (
    index_pdf,
    search_medical_knowledge
)

router = APIRouter()

class MedicalSearchRequest(BaseModel):
    question: str = Field(
        min_length=2,
        max_length=1000
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=10
    )

DOCUMENTS_DIR = (
    Path(__file__).resolve().parents[1]
    / "knowledge"
    / "documents"
)

DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)

@router.post("/index")
async def upload_medical_document(
    file: UploadFile = File(...)
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Seuls les fichiers PDF sont acceptés."
        )
    # Limite de 15 Mo
    content = await file.read(15 * 1024 * 1024 + 1)

    if len(content) > 15 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Le document dépasse 15 Mo."
        )
    safe_name = Path(file.filename).name

    if not safe_name:
        raise HTTPException(
            status_code=400,
            detail="Nom de fichier invalide."
        )
    destination = DOCUMENTS_DIR / safe_name

    try:
        destination.write_bytes(content)

        result = await index_pdf(str(destination))

        return result
    except Exception as error:
        print("ERREUR INDEXATION :", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Impossible d'indexer ce document médical."
        )

    finally:
        await file.close()


@router.post("/search")
async def search_medical(request: MedicalSearchRequest):
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="La question ne peut pas être vide."
        )

    try:
        results = await search_medical_knowledge(
            question=question,
            top_k=request.top_k
        )

        return {
            "success": True,
            "question": question,
            "total": len(results),
            "results": results
        }

    except Exception as error:
        print("ERREUR RECHERCHE MEDICALE :", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Impossible d'effectuer la recherche médicale."
        )



# Dossier contenant les documents médicaux
DOCUMENTS_DIR = (
    Path(__file__).resolve().parents[1]
    / "knowledge"
    / "documents"
)


@router.post("/index-all")
async def index_all_medical_documents():

    # Vérifier que le dossier existe
    if not DOCUMENTS_DIR.exists():
        raise HTTPException(
            status_code=404,
            detail="Le dossier des documents médicaux est introuvable."
        )

    # Rechercher tous les PDF, même dans les sous-dossiers
    pdf_files = sorted(
        file for file in DOCUMENTS_DIR.rglob("*")
        if file.is_file() and file.suffix.lower() == ".pdf"
    )

    if not pdf_files:
        return {
            "success": True,
            "message": "Aucun fichier PDF trouvé.",
            "total": 0,
            "indexed": 0,
            "errors": []
        }

    indexed_files = []
    failed_files = []

    # Indexer chaque PDF
    for pdf_path in pdf_files:
        try:
            print(f"Indexation du document : {pdf_path.name}")

            await index_pdf(str(pdf_path))

            indexed_files.append({
                "filename": pdf_path.name,
                "folder": str(pdf_path.parent.relative_to(DOCUMENTS_DIR))
            })

            print(f"Document indexé : {pdf_path.name}")

        except Exception as error:
            print(
                f"Erreur d'indexation de {pdf_path.name} : {repr(error)}"
            )

            failed_files.append({
                "filename": pdf_path.name,
                "error": str(error)
            })

    return {
        "success": len(failed_files) == 0,
        "message": "Indexation terminée.",
        "total": len(pdf_files),
        "indexed": len(indexed_files),
        "failed": len(failed_files),
        "documents": indexed_files,
        "errors": failed_files
    }
