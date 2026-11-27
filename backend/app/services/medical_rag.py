
import asyncio
import hashlib

from pathlib import Path

import chromadb

from pypdf import PdfReader
from fastembed import TextEmbedding


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

DOCUMENTS_DIR = BASE_DIR / "knowledge" / "documents"
VECTOR_DB_DIR = BASE_DIR / "knowledge" / "vector_db"

# Modèle multilingue exécuté localement
EMBEDDING_MODEL = (
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)

# Nouvelle collection pour les embeddings locaux
COLLECTION_NAME = "medical_knowledge_local"

CHUNK_SIZE = 1200
CHUNK_OVERLAP = 200

BATCH_SIZE = 16


# ==========================================
# INITIALISATION DES DOSSIERS
# ==========================================

DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# INITIALISATION CHROMADB
# ==========================================

chroma_client = chromadb.PersistentClient(
    path=str(VECTOR_DB_DIR)
)

collection = chroma_client.get_or_create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}
)


# ==========================================
# INITIALISATION DU MODELE LOCAL
# ==========================================

embedding_model = None


def get_embedding_model():
    global embedding_model

    if embedding_model is None:
        print("Chargement du modèle d'embeddings local...")

        embedding_model = TextEmbedding(
            model_name=EMBEDDING_MODEL
        )

        print("Modèle FastEmbed chargé avec succès.")

    return embedding_model


# ==========================================
# GENERATION DES EMBEDDINGS
# ==========================================

def embed_texts(texts: list[str]) -> list[list[float]]:
    """
    Génère des embeddings localement avec FastEmbed.
    Aucun appel API externe.
    """

    model = get_embedding_model()

    vectors = list(model.embed(texts))

    if len(vectors) != len(texts):
        raise RuntimeError(
            "Le nombre d'embeddings générés est incorrect."
        )

    return [
        vector.tolist()
        for vector in vectors
    ]


async def generate_embeddings(
    texts: list[str],
    task_type: str = None
):
    """
    Version asynchrone pour conserver la compatibilité
    avec les fonctions existantes.

    task_type est conservé pour compatibilité,
    mais n'est pas utilisé par ce modèle.
    """

    if not texts:
        return []

    return await asyncio.to_thread(
        embed_texts,
        texts
    )


# ==========================================
# DECOUPAGE DES DOCUMENTS
# ==========================================

def split_text(text: str):

    text = " ".join(text.split())

    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):

        end = start + CHUNK_SIZE

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - CHUNK_OVERLAP

    return chunks


# ==========================================
# INDEXATION D'UN DOCUMENT PDF
# ==========================================

async def index_pdf(pdf_path: str):

    path = Path(pdf_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"Document introuvable : {path}"
        )

    if path.suffix.lower() != ".pdf":
        raise ValueError(
            "Seuls les fichiers PDF sont acceptés."
        )

    reader = PdfReader(str(path))

    chunks = []
    metadatas = []

    # Extraction et découpage des pages
    for page_number, page in enumerate(
        reader.pages,
        start=1
    ):

        text = page.extract_text() or ""

        page_chunks = split_text(text)

        for chunk in page_chunks:

            chunks.append(chunk)

            metadatas.append({
                "source": path.name,
                "page": page_number
            })

    if not chunks:
        raise ValueError(
            "Aucun texte extractible dans ce PDF. "
            "Le document est peut-être scanné."
        )

    # Génération locale des embeddings
    embeddings = []

    for start in range(0, len(chunks), BATCH_SIZE):

        batch = chunks[start:start + BATCH_SIZE]

        batch_embeddings = await generate_embeddings(
            batch,
            "RETRIEVAL_DOCUMENT"
        )

        embeddings.extend(batch_embeddings)

        print(
            f"Embeddings générés : "
            f"{min(start + BATCH_SIZE, len(chunks))}/{len(chunks)}"
        )

    # Identifiants déterministes
    ids = []

    for index, chunk in enumerate(chunks):

        unique_text = (
            f"{path.name}-"
            f"{metadatas[index]['page']}-"
            f"{index}-"
            f"{chunk}"
        )

        chunk_id = hashlib.sha256(
            unique_text.encode("utf-8")
        ).hexdigest()

        ids.append(chunk_id)

    # Remplacer les anciennes données du même document
    collection.delete(
        where={"source": path.name}
    )

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return {
        "success": True,
        "document": path.name,
        "pages": len(reader.pages),
        "chunks": len(chunks),
        "embedding_model": EMBEDDING_MODEL,
        "embedding_dimensions": 384
    }


# ==========================================
# RECHERCHE DES CONNAISSANCES MEDICALES
# ==========================================

async def search_medical_knowledge(
    question: str,
    top_k: int = 5
):

    if not question.strip():
        return []

    total_documents = collection.count()

    if total_documents == 0:
        return []

    # Embedding local de la question
    query_embeddings = await generate_embeddings(
        [question],
        "RETRIEVAL_QUERY"
    )

    results = collection.query(
        query_embeddings=query_embeddings,
        n_results=min(top_k, total_documents),
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    knowledge = []

    for document, metadata, distance in zip(
        documents,
        metadatas,
        distances
    ):

        knowledge.append({
            "content": document,
            "source": metadata["source"],
            "page": metadata["page"],
            "distance": distance
        })

    return knowledge


# ==========================================
# REINITIALISATION DE LA BASE LOCALE
# ==========================================

def reset_knowledge():

    global collection

    chroma_client.delete_collection(
        name=COLLECTION_NAME
    )

    collection = chroma_client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    return {
        "success": True,
        "message": "Collection locale réinitialisée."
    }


def get_indexed_documents():
    results = collection.get(include=["metadatas"])

    documents = {}

    for metadata in results["metadatas"]:
        source = metadata["source"]

        if source not in documents:
            documents[source] = {
                "source": source,
                "chunks": 0,
                "pages": set()
            }

        documents[source]["chunks"] += 1
        documents[source]["pages"].add(metadata["page"])

    return [
        {
            "source": item["source"],
            "chunks": item["chunks"],
            "pages": len(item["pages"])
        }
        for item in documents.values()
    ]