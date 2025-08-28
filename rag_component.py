from langchain_community.document_loaders import CSVLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import FAISS
from langchain.chains import RetrievalQA


class RAGComponent:
    def __init__(self, file_path: str, gemini_model: str, embedding_model: str, google_api_key: str):
        self.file_path = file_path
        self.embeddings = GoogleGenerativeAIEmbeddings(model=embedding_model, google_api_key=google_api_key)
        self.llm = ChatGoogleGenerativeAI(model=gemini_model, temperature=0.2, google_api_key=google_api_key)
        self.vector_store = None
        self.qa_chain = None

    def load_and_process_csv(self):
        loader = CSVLoader(file_path=self.file_path)
        docs = loader.load()

        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = splitter.split_documents(docs)

        self.vector_store = FAISS.from_documents(chunks, self.embeddings)
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.vector_store.as_retriever(search_k=5),
        )

    def query(self, text: str) -> str:
        if not self.qa_chain:
            self.load_and_process_csv()
        return self.qa_chain.run(text)
