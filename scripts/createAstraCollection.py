import os

from dotenv import load_dotenv
from astrapy import DataAPIClient
from astrapy.constants import VectorMetric
from astrapy.info import CollectionDefinition

load_dotenv()

ASTRA_TOKEN = os.getenv("ASTRA_TOKEN")
ASTRA_ENDPOINT = os.getenv("ASTRA_ENDPOINT")



client = DataAPIClient(ASTRA_TOKEN)
db = client.get_database(ASTRA_ENDPOINT, token=ASTRA_TOKEN)

collection = db.create_collection(
    "gitlab_docs",
    definition=(
        CollectionDefinition.builder()
        .set_vector_dimension(768)
        .set_vector_metric(VectorMetric.COSINE)
        .build()
    )
)

print("Collection Created:", collection.name)
