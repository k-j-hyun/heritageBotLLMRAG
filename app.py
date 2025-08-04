from flask import Flask, render_template, request, jsonify, send_file
import json
import os
from datetime import datetime
import io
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

# 환경 변수 로드
load_dotenv()

app = Flask(__name__)

# 대화 내역 저장을 위한 리스트
conversations = []

# RAG 체인 초기화
def initialize_rag_chain():
    try:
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
        답변은 500자 이내로 요약하며, 관련 문화유산 이름과 추천 이유도 간단히 포함해주세요.
        대화 내용을 참고해서 사용자의 전생을 추측하고, 전생 캐릭터 설명과 재밌는 이야기도 해줘.

        [참고 문서]
        {context}

        [질문]
        {question}

        [답변]
        """)
        
        llm = ChatOpenAI(model="gpt-4o-mini")
        
        # RetrievalQA 체인 구성
        qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            retriever=retriever,
            chain_type="stuff",
            chain_type_kwargs={"prompt": prompt}
        )
        
        # 후처리 함수
        def format_response(rag_result: str) -> str:
            return f"{rag_result}"
        
        # 전체 체인 연결
        full_chain = (
            RunnableLambda(lambda x: qa_chain.run(x["question"])) |
            RunnableLambda(lambda r: format_response(r))
        )
        
        return full_chain
    except Exception as e:
        print(f"RAG 체인 초기화 실패: {e}")
        return None

# RAG 체인 초기화
rag_chain = initialize_rag_chain()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message', '')
    
    if not user_message:
        return jsonify({'error': 'No message provided'}), 400
    
    try:
        # RAG 체인을 사용한 응답 생성
        if rag_chain:
            bot_response = rag_chain.invoke({"question": user_message})
        else:
            bot_response = "죄송합니다. 현재 시스템에 문제가 있어 응답을 생성할 수 없습니다."
    except Exception as e:
        bot_response = f"응답 생성 중 오류가 발생했습니다: {str(e)}"
    
    # 대화 내역에 추가
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conversation_entry = {
        'timestamp': timestamp,
        'user': user_message,
        'bot': bot_response
    }
    conversations.append(conversation_entry)
    
    return jsonify({
        'response': bot_response,
        'timestamp': timestamp
    })

@app.route('/download/<format>')
def download_conversations(format):
    if not conversations:
        return jsonify({'error': 'No conversations to download'}), 400
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    if format == 'md':
        content = generate_markdown_content()
        filename = f'heritage_chat_{timestamp}.md'
        mimetype = 'text/markdown'
    elif format == 'txt':
        content = generate_text_content()
        filename = f'heritage_chat_{timestamp}.txt'
        mimetype = 'text/plain'
    else:
        return jsonify({'error': 'Invalid format'}), 400
    
    # 메모리에서 파일 생성
    file_buffer = io.BytesIO()
    file_buffer.write(content.encode('utf-8'))
    file_buffer.seek(0)
    
    return send_file(
        file_buffer,
        as_attachment=True,
        download_name=filename,
        mimetype=mimetype
    )

def generate_markdown_content():
    content = "# 한국 문화유산 챗봇 대화 기록\n\n"
    content += f"**생성 날짜:** {datetime.now().strftime('%Y년 %m월 %d일 %H시 %M분')}\n\n"
    content += "---\n\n"
    
    for i, conv in enumerate(conversations, 1):
        content += f"## 대화 {i}\n"
        content += f"**시간:** {conv['timestamp']}\n\n"
        content += f"**사용자:** {conv['user']}\n\n"
        content += f"**문화유산 해설사:** {conv['bot']}\n\n"
        content += "---\n\n"
    
    return content

def generate_text_content():
    content = "=== 한국 문화유산 챗봇 대화 기록 ===\n\n"
    content += f"생성 날짜: {datetime.now().strftime('%Y년 %m월 %d일 %H시 %M분')}\n\n"
    content += "=" * 50 + "\n\n"
    
    for i, conv in enumerate(conversations, 1):
        content += f"[대화 {i}]\n"
        content += f"시간: {conv['timestamp']}\n\n"
        content += f"사용자: {conv['user']}\n\n"
        content += f"문화유산 해설사: {conv['bot']}\n\n"
        content += "-" * 50 + "\n\n"
    
    return content

@app.route('/clear', methods=['POST'])
def clear_conversations():
    global conversations
    conversations = []
    return jsonify({'message': 'Conversations cleared successfully'})

if __name__ == '__main__':
    print("한국 문화유산 챗봇 서버를 시작합니다...")
    print(f"RAG 체인 상태: {'정상' if rag_chain else '오류'}")
    app.run(debug=False, host='0.0.0.0', port=5000)