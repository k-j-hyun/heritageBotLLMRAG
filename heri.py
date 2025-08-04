import time
from langchain_community.document_loaders import CSVLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pinecone import Pinecone
from langchain_pinecone import PineconeVectorStore
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain.chains import RetrievalQA
from langchain_openai import ChatOpenAI
from langchain_core.runnables import RunnableLambda, RunnableMap
from dotenv import load_dotenv
from langchain_upstage import UpstageEmbeddings

load_dotenv()
embedding = UpstageEmbeddings(model="solar-embedding-1-large")

# Pinecone 설정 + Vector 저장소
pc = Pinecone()
index_name = "upstage-index"

database = PineconeVectorStore(
    embedding=embedding,
    index_name=index_name,
)
retriever = database.as_retriever(search_kwargs={'k': 4})

# RAG용 프롬프트 (문서 기반 질문 응답)
prompt = ChatPromptTemplate.from_template("""
당신은 한국 문화유산에 대한 전문 해설사입니다.
다음 문서를 참고하여 사용자 질문에 정성스럽고 흥미롭게 답변해주세요.
답변은 300자 이내로 요약하며, 관련 문화유산 이름과 추천 이유도 간단히 포함해주세요.
대화 내용을 참고해서 사용자의 전생을 추측하고, 전생 캐릭터 설명과 재밌는 이야기도 해줘.


[참고 문서]
{context}

[질문]
{question}

[답변]
""")

llm = ChatOpenAI(model="gpt-4.1-nano")

# RetrievalQA 체인 구성 (문서 기반)
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    retriever=retriever,
    chain_type="stuff",
    chain_type_kwargs={"prompt": prompt}
)

# 후처리 랭체인 (응답 포맷 처리 등 추가 가능)
def format_response(rag_result: str) -> str:
    return f"""문화유산 기반 응답\n\n{rag_result}"""

# 전체 체인 연결 (RAG → 후처리)
full_chain = (
    RunnableLambda(lambda x: qa_chain.run(x["question"])) |
    RunnableLambda(lambda r: format_response(r))
)

# 실행
query = "광화문"
result = full_chain.invoke({"question": query})
print(result)
