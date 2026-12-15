from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    HTTPException
)

from routes.customer_routes import get_current_customer

from rag.document_loader import extract_document
from rag.text_splitter import split_text
from rag.vector_store import store_documents


router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"]
)


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    customer_id: int = Depends(get_current_customer)
):

    filename = file.filename or "document.txt"

    if not filename.lower().endswith((".pdf", ".txt")):
        raise HTTPException(
            415,
            "Only PDF and TXT files are supported"
        )

    content = await file.read(2_000_001)

    if len(content) > 2_000_000:
        raise HTTPException(
            413,
            "Maximum file size is 2 MB"
        )

    try:
        text = extract_document(filename, content)

        chunks = split_text(text)

        return store_documents(chunks, filename)

    except (ValueError, UnicodeDecodeError) as error:
        raise HTTPException(422, str(error))    