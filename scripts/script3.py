# ============================================================
# script.py를 만든 이유:
#
# Spring Boot(Java)는 Python 라이브러리를 직접 쓸 수 없어.
# 그래서 Java가 이 파일을 "외부 프로그램"으로 실행시켜서
# Python의 AI 기능(ChromaDB 검색 + Gemini 답변)을 사용하는 거야.
#
# 흐름:
# Spring Boot → "python scripts/script.py 질문내용" 실행
#                       ↓
#               script.py가 답변을 출력(print)
#                       ↓
# Spring Boot ← 그 출력값을 읽어서 DB에 저장 후 반환
# ============================================================
# 사장님(Spring)이 직원(script.py)한테 "이 질문 처리해줘" 하고 시키면, 직원이 일 다 하고 결과만 돌려주는 구조예요.
# Spring Boot
#     ↓  "python script.py 질문"  (직원 호출)
# script.py  →  ChromaDB 검색  →  Gemini 답변 생성
#     ↓  답변 출력
# Spring Boot  →  답변 읽기  →  MySQL 저장  →  반환

# script이 자바스프링과 연결
# ============================================================
# script.py를 만든 이유:
# Spring Boot(Java)는 Python 라이브러리를 직접 쓸 수 없어.
# 그래서 Java가 이 파일을 "외부 프로그램"으로 실행시켜서
# Python의 AI 기능(ChromaDB 검색 + Gemini 답변)을 사용하는 거야.
#
# 흐름:
# Spring Boot → "python scripts/script.py 질문내용" 실행
#                       ↓
#               script.py가 답변을 출력(print)
#                       ↓
# Spring Boot ← 그 출력값을 읽어서 DB에 저장 후 반환
# ============================================================

# script.py         →  저장된 ChromaDB에서 검색해서 답변 (매 질문마다 실행)
#                       "요리해서 서빙"
import os
import sys
import warnings

# 한글 깨짐 방지 - stdout을 UTF-8로 설정
sys.stdout.reconfigure(encoding='utf-8')

from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

# 불필요한 경고 메시지 숨기기 (터미널 출력이 깔끔해야 Java가 답변만 읽을 수 있음)
warnings.filterwarnings("ignore")
os.environ["TOKENIZERS_PARALLELISM"] = "false"

# .env 파일에서 GOOGLE_API_KEY 등 환경변수 불러오기
# 절대경로로 .env 로드 (Spring Boot에서 실행해도 찾을 수 있도록)
BASE_DIR = "C:\\project\\chat_project\\ohsungjun_chat"
load_dotenv(os.path.join(BASE_DIR, ".env"))

# 절대경로로 chroma_db, prompt_guide.md 설정
# Spring Boot가 어느 경로에서 실행하든 항상 같은 위치를 찾음
DB_PATH = os.path.join(BASE_DIR, "chroma_db")
GUIDE_PATH = os.path.join(BASE_DIR, "prompt_guide.md")

# 질문을 벡터로 변환하기 위한 임베딩 모델 (ChromaDB에 저장할 때 쓴 모델과 동일해야 함)
embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-m3",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)

# 저장해둔 ChromaDB 불러오기 (build_chroma1.py로 미리 만들어둔 벡터 DB)
db = Chroma(
    persist_directory=DB_PATH,
    embedding_function=embeddings,
    collection_name="my_chatbot"
)

# MMR(Maximal Marginal Relevance) 방식으로 관련 문서 검색
# - 일반 검색은 비슷한 문서만 가져옴 → 중복 정보 많음
# - MMR은 관련성 높으면서 + 서로 다른 문서를 가져옴 → 다양한 정보 확보
# - 금융/주식 데이터처럼 다각도 정보가 필요할 때 특히 유리함
# k=5        : 최종적으로 LLM에게 넘길 문서 5개
# fetch_k=10 : MMR 계산을 위해 먼저 후보 10개를 뽑음
# lambda_mult=0.6 : 1에 가까울수록 관련성↑, 0에 가까울수록 다양성↑ (0.6 = 관련성 약간 우선)
retriever = db.as_retriever(
    search_type="mmr",
    search_kwargs={
        "k": 5,
        "fetch_k": 10,
        "lambda_mult": 0.6
    }
)

# Gemini LLM 설정
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

# prompt_guide.md 절대 경로로 읽기 (챗봇 역할/답변 스타일 지침서)
with open(GUIDE_PATH, "r", encoding="utf-8") as f:
    guide = f.read()

# 프롬프트 구성: 지침서 + 검색된 문서(context) + 사용자 질문(question)
prompt = ChatPromptTemplate.from_template(f"""
{guide}

---
context: {{context}}
question: {{question}}

답변:
""")

# 체인 연결: 질문 → 문서 검색 → 프롬프트 완성 → Gemini 답변 → 텍스트 추출
chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)

if __name__ == "__main__":
    # Java가 "python script.py 삼성전자 주가" 처럼 실행하면
    # sys.argv = ["script.py", "삼성전자", "주가"]
    # sys.argv[1:] = ["삼성전자", "주가"] → " ".join → "삼성전자 주가"
    question = " ".join(sys.argv[1:])

    response = chain.invoke(question)

    # print() 대신 sys.stdout.write() 사용:
    # Java의 BufferedReader가 이 출력을 한 줄씩 읽어가기 때문에
    # 명시적으로 표준 출력(stdout)에 씀
    sys.stdout.write(response + "\n")