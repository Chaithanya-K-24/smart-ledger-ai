from app.vector_db.faiss_store import search_documents


# =========================================================
# FORMAT DOCUMENT
# =========================================================

def format_document(document):

    text = document.get("content", "").strip()

    return text


# =========================================================
# REMOVE DUPLICATES
# =========================================================

def remove_duplicates(documents):

    unique = []

    seen = set()

    for document in documents:

        key = document.get("content", "")

        if key not in seen:

            seen.add(key)

            unique.append(document)

    return unique


# =========================================================
# BUILD CONTEXT
# =========================================================

def build_context(question):

    retrieved_documents = search_documents(

        question,

        top_k=10

    )

    if len(retrieved_documents) == 0:

        return ""

    retrieved_documents = remove_duplicates(

        retrieved_documents

    )

    context = ""

    context += (
        "\n"
        "==============================\n"
        "SMART LEDGER DATABASE\n"
        "==============================\n\n"
    )

    member_section = ""

    transaction_section = ""

    club_section = ""

    knowledge_section = ""

    for document in retrieved_documents:

        document_type = document.get(

            "type",

            ""
        )

        content = format_document(

            document

        )

        if document_type == "member":

            member_section += content + "\n\n"

        elif document_type == "transaction":

            transaction_section += content + "\n\n"

        elif document_type == "club":

            club_section += content + "\n\n"

        elif document_type == "knowledge":

            knowledge_section += content + "\n\n"

    if member_section != "":

        context += (
            "MEMBERS\n"
            "----------------------------\n"
        )

        context += member_section

    if transaction_section != "":

        context += (
            "\nTRANSACTIONS\n"
            "----------------------------\n"
        )

        context += transaction_section

    if club_section != "":

        context += (
            "\nCLUBS\n"
            "----------------------------\n"
        )

        context += club_section

    if knowledge_section != "":

        context += (
            "\nKNOWLEDGE DOCUMENTS\n"
            "----------------------------\n"
        )

        context += knowledge_section

    return context


# =========================================================
# CHECK IF DATA EXISTS
# =========================================================

def has_context(question):

    context = build_context(question)

    if context.strip() == "":

        return False

    return True


# =========================================================
# DEBUG SEARCH
# =========================================================

def debug_search(question):

    documents = search_documents(

        question,

        top_k=10

    )

    print("--------------------------------")

    print("QUESTION")

    print(question)

    print("--------------------------------")

    print("RESULTS")

    for document in documents:

        print(

            document.get("type"),

            document.get("score", 0)

        )

    print("--------------------------------")

    return documents