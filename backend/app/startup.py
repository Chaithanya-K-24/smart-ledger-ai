from app.rag.loader import load_all_documents
from app.vector_db.faiss_store import add_documents


# ======================================================
# INITIALIZE VECTOR DATABASE
# ======================================================

def initialize_vector_database():

    print()

    print("=========================================")
    print("SMART LEDGER AI INITIALIZATION")
    print("=========================================")

    try:

        # ---------------------------------
        # LOAD ALL DOCUMENTS
        # ---------------------------------

        documents = load_all_documents()

        print()

        print("Documents Loaded :", len(documents))

        # ---------------------------------
        # CREATE FAISS INDEX
        # ---------------------------------

        add_documents(documents)

        print()

        print("Vector Database Created Successfully")

        print()

        print("=========================================")
        print("SMART LEDGER AI READY")
        print("=========================================")

    except Exception as error:

        print()

        print("=========================================")
        print("VECTOR DATABASE ERROR")
        print("=========================================")

        print(error)

        print("=========================================")


# ======================================================
# OPTIONAL MANUAL RELOAD
# ======================================================

def reload_vector_database():

    initialize_vector_database()