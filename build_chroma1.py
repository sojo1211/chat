# build_chroma1.py  →  PDF 읽어서 ChromaDB에 저장 (한 번만 실행)
#                       "재료 준비"

# # build_chroma.py
# build_chroma.py 실행
#       ↓
# 1. PDF 읽기 (LlamaParse)
#       ↓
# 2. Markdown으로 변환 → output.md 저장
#       ↓
# 3. 헤더 기준 1차 분할
#       ↓
# 4. 글자수 기준 2차 분할
#       ↓
# 5. 임베딩 (BAAI/bge-m3)
#       ↓
# 6. ChromaDB 저장 완료!
# PDF → Markdown 변환 → 텍스트 분할 → 임베딩 → ChromaDB 저장

# 웹사이트/뉴스/PDF/API
#     ↓
# 📦 Document Loader (LlamaParse)
#     → PDF → Markdown 변환
#     → output.md 저장

#     ↓
# ✂️ Text Splitter
#     → 1차: MarkdownHeaderTextSplitter (헤더 기준)
#     → 2차: RecursiveCharacterTextSplitter (글자수 기준)

#     ↓
# 🔢 Embedding (벡터 변환)
#     → HuggingFaceEmbeddings
#     → "BAAI/bge-m3" 모델 사용

#     ↓
# 🗄️ Vector DB 저장
#     → chromadb / langchain-chroma

# -------- 여기까지가 데이터 준비 단계 --------

import os
import nest_asyncio
from dotenv import load_dotenv
from llama_cloud_services import LlamaParse
from llama_index.core import SimpleDirectoryReader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
load_dotenv()
nest_asyncio.apply()
os.environ["TOKENIZERS_PARALLELISM"] = "false"

PDF_FILE = "세무회계_RAG챗봇_창업전략_지침서.pdf"#"세무회계_RAG챗봇_법률리스크_완전가이드.pdf"
OUTPUT_FILE = "output.md"

# 1. PDF → Markdown 변환 (LlamaParse)
parser = LlamaParse(
    result_type="markdown",
    verbose=True,
    language="ko",
)

file_extractor = {".pdf": parser}
documents = SimpleDirectoryReader(
    input_files=[PDF_FILE],
    file_extractor=file_extractor,
).load_data()

# 2. 텍스트 추출 후 output.md 저장
texts = [doc.text for doc in documents]
full_text = "\n\n".join(texts)

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write(full_text)
print(f"✅ {OUTPUT_FILE} 저장 완료!")

# 3. 마크다운 헤더 기준 1차 분할
headers_to_split_on = [("#", "Header 1")]
markdown_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=headers_to_split_on,
    strip_headers=False
)
md_header_splits = markdown_splitter.split_text(full_text)

# 4. 글자수 기준 2차 분할
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=300,
    chunk_overlap=20
)
split_docs = text_splitter.split_documents(md_header_splits)

# 5. 임베딩 설정
embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-m3",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)

# 6. ChromaDB 저장
db = Chroma.from_documents(
    split_docs,
    embeddings,
    persist_directory="./chroma_db",
    collection_name="my_chatbot"
)

print("✅ ChromaDB 저장 완료!")