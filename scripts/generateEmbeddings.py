import os
import json
import glob
import hashlib

from tqdm import tqdm
from sentence_transformers import SentenceTransformer
import tiktoken

# ==================================================
# CONFIG
# ==================================================

# script used in google colab 
# saving the chunks + embeddings to a JSONL file 
# which will be used to upload to AstraDB in the next step

JSON_DIR = "/content/drive/MyDrive/data/extracted_json"

OUTPUT_FILE = "/content/drive/MyDrive/data/embedded_chunks.jsonl"

CHUNK_SIZE = 1200
CHUNK_OVERLAP = 200

EMBED_BATCH_SIZE = 128

# ==================================================
# LOAD EMBEDDING MODEL
# ==================================================

print("Loading BGE model...")

model = SentenceTransformer(
    "BAAI/bge-base-en-v1.5"
)

print("Model loaded")

# ==================================================
# TOKENIZER
# ==================================================

enc = tiktoken.get_encoding(
    "cl100k_base"
)

# ==================================================
# CHUNKING
# ==================================================

def split_into_chunks(
    text,
    url,
    title
):

    tokens = enc.encode(text)

    chunks = []

    start = 0

    while start < len(tokens):

        end = start + CHUNK_SIZE

        chunk_tokens = tokens[start:end]

        chunk_text = enc.decode(
            chunk_tokens
        )

        if len(
            chunk_text.strip()
        ) < 50:
            start += (
                CHUNK_SIZE
                - CHUNK_OVERLAP
            )
            continue

        chunk_id = hashlib.md5(
            f"{url}::{start}".encode()
        ).hexdigest()

        chunks.append({
            "_id": chunk_id,
            "url": url,
            "title": title,
            "text": chunk_text,
            "chunk_index": len(chunks)
        })

        start += (
            CHUNK_SIZE
            - CHUNK_OVERLAP
        )

    return chunks

# ==================================================
# FIND FILES
# ==================================================

files = glob.glob(
    os.path.join(
        JSON_DIR,
        "*.json"
    )
)

print(
    f"Found {len(files)} files"
)

# ==================================================
# GENERATE CHUNKS
# ==================================================

all_chunks = []

for file in tqdm(files):

    try:

        with open(
            file,
            "r",
            encoding="utf-8"
        ) as f:

            doc = json.load(f)

        chunks = split_into_chunks(
            text=doc.get(
                "text",
                ""
            ),
            url=doc.get(
                "url",
                ""
            ),
            title=doc.get(
                "title",
                "Untitled"
            )
        )

        all_chunks.extend(
            chunks
        )

    except Exception as e:

        print(
            f"Skipping {file}"
        )

        print(e)

print(
    f"Total chunks: {len(all_chunks)}"
)

# ==================================================
# EMBED + SAVE
# ==================================================

with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8"
) as out:

    for start in tqdm(
        range(
            0,
            len(all_chunks),
            EMBED_BATCH_SIZE
        )
    ):

        batch = all_chunks[
            start:
            start + EMBED_BATCH_SIZE
        ]

        texts = [
            chunk["text"]
            for chunk in batch
        ]

        vectors = model.encode(
            texts,
            batch_size=32,
            normalize_embeddings=True,
            show_progress_bar=False
        )

        for chunk, vector in zip(
            batch,
            vectors
        ):

            chunk[
                "embedding"
            ] = vector.tolist()

            out.write(
                json.dumps(
                    chunk,
                    ensure_ascii=False
                )
                + "\n"
            )

        out.flush()

print(
    f"Saved to {OUTPUT_FILE}"
)