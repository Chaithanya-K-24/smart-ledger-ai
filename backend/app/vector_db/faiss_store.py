from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

# =====================================================
# LOAD EMBEDDING MODEL
# =====================================================

model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

# =====================================================
# GLOBAL VARIABLES
# =====================================================

documents = []

embeddings = None

index = None

EMBEDDING_SIZE = 384


# =====================================================
# CREATE VECTOR DATABASE
# =====================================================

def add_documents(docs):

    global documents
    global embeddings
    global index

    documents = docs

    texts = []

    for doc in docs:

        texts.append(

            doc["content"]

        )

    embeddings = model.encode(

        texts,

        convert_to_numpy=True,

        normalize_embeddings=True

    )

    index = faiss.IndexFlatIP(

        EMBEDDING_SIZE

    )

    index.add(

        embeddings.astype("float32")

    )

    print("--------------------------------")

    print("FAISS INDEX CREATED")

    print("Documents :", len(documents))

    print("--------------------------------")


# =====================================================
# SEARCH VECTOR DATABASE
# =====================================================

def search_documents(

    question,

    top_k=10

):

    global index

    global documents

    if index is None:

        return []

    query_embedding = model.encode(

        [question],

        convert_to_numpy=True,

        normalize_embeddings=True

    )

    scores, ids = index.search(

        query_embedding.astype("float32"),

        top_k

    )

    results = []

    for score, idx in zip(

        scores[0],

        ids[0]

    ):

        if idx == -1:

            continue

        item = documents[idx].copy()

        item["score"] = float(score)

        results.append(item)

    return results


# =====================================================
# GET VECTOR DATABASE STATUS
# =====================================================

def vector_status():

    return {

        "loaded": index is not None,

        "documents": len(documents)

    }


# =====================================================
# RELOAD DATABASE
# =====================================================

def clear_database():

    global index
    global documents
    global embeddings

    index = None

    documents = []

    embeddings = None