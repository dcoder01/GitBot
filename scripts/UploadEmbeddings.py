from astrapy import DataAPIClient
from tqdm import tqdm
import json

# script to run on google collab to upload embedded chunks to Astra DB

ASTRA_DB_API_ENDPOINT = userdata.get("ASTRA_ENDPOINT")
ASTRA_DB_APPLICATION_TOKEN = userdata.get("ASTRA_TOKEN")

client = DataAPIClient()

db = client.get_database(
    ASTRA_DB_API_ENDPOINT,
    token=ASTRA_DB_APPLICATION_TOKEN
)

try:
    collection = db.create_collection(
        "gitlab_handbook",
        dimension=768,
        metric="cosine"
    )
except Exception:
    collection = db.get_collection(
        "gitlab_docs"
    )

BATCH_SIZE = 50

batch = []
uploaded = 0

with open(
    "/content/drive/MyDrive/data/embedded_chunks.jsonl",
    "r",
    encoding="utf-8"
) as f:

    for line in tqdm(f):

        chunk = json.loads(line)

        vector = chunk.pop(
            "embedding"
        )

        batch.append({
            "$vector": vector,
            **chunk
        })

        if len(batch) >= BATCH_SIZE:

            collection.insert_many(
                batch
            )

            uploaded += len(batch)

            batch = []

    if batch:

        collection.insert_many(
            batch
        )

        uploaded += len(batch)

print(
    f"Uploaded {uploaded} documents"
)