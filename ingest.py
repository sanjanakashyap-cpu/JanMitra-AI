import os

from dotenv import load_dotenv
from pypdf import PdfReader

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS


# Load environment variables from .env
load_dotenv()

# Folder containing government scheme PDFs
PDF_FOLDER = "schemes"

# Folder where FAISS vector database will be saved
FAISS_FOLDER = "faiss_index"


def load_pdfs():
    documents = []

    # Check whether schemes folder exists
    if not os.path.exists(PDF_FOLDER):
        print(f"Error: '{PDF_FOLDER}' folder not found.")
        return documents

    # Read all PDF files from schemes folder
    for filename in os.listdir(PDF_FOLDER):

        if filename.lower().endswith(".pdf"):

            file_path = os.path.join(PDF_FOLDER, filename)

            print(f"Processing: {filename}")

            try:
                reader = PdfReader(file_path)

                for page_number, page in enumerate(reader.pages):

                    text = page.extract_text()

                    if text and text.strip():

                        documents.append(
                            Document(
                                page_content=text,
                                metadata={
                                    "source": filename,
                                    "page": page_number + 1
                                }
                            )
                        )

            except Exception as e:
                print(f"Error processing {filename}: {e}")

    return documents


def main():

    print("===================================")
    print("      JANMITRA AI RAG INGESTION")
    print("===================================\n")

    # -----------------------------------------
    # STEP 1: Load PDF documents
    # -----------------------------------------

    print("Step 1: Loading government scheme PDFs...\n")

    documents = load_pdfs()

    print(f"\nLoaded {len(documents)} PDF pages.")

    if not documents:
        print("No PDF documents found.")
        return

    # -----------------------------------------
    # STEP 2: Split documents into chunks
    # -----------------------------------------

    print("\nStep 2: Splitting documents into chunks...\n")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = text_splitter.split_documents(documents)

    print(f"Created {len(chunks)} text chunks.")

    # -----------------------------------------
    # STEP 3: Create FREE local embeddings
    # -----------------------------------------

    print("\nStep 3: Creating local embeddings...")
    print("Using: sentence-transformers/all-MiniLM-L6-v2\n")

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    print("Embeddings created successfully.")

    # -----------------------------------------
    # STEP 4: Create FAISS vector database
    # -----------------------------------------

    print("\nStep 4: Creating FAISS vector database...\n")

    vectorstore = FAISS.from_documents(
        chunks,
        embeddings
    )

    print("FAISS database created successfully.")

    # -----------------------------------------
    # STEP 5: Save FAISS database
    # -----------------------------------------

    print("\nStep 5: Saving FAISS database...\n")

    vectorstore.save_local(FAISS_FOLDER)

    # -----------------------------------------
    # FINAL RESULT
    # -----------------------------------------

    print("\n===================================")
    print(" RAG INGESTION COMPLETED SUCCESSFULLY")
    print("===================================")

    print(f"PDF pages processed : {len(documents)}")
    print(f"Text chunks created : {len(chunks)}")
    print(f"FAISS folder        : {FAISS_FOLDER}")
    print("Embedding model     : all-MiniLM-L6-v2")

    print("===================================")


if __name__ == "__main__":
    main()