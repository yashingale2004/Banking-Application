def split_text(text, chunk_size=1000, overlap=200):
    chunks = []
    step = chunk_size - overlap

    for start in range(0, len(text), step):
        chunk = text[start : start + chunk_size].strip()

        if chunk:
            chunks.append(chunk)

    return chunks
