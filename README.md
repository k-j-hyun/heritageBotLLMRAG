# 한국 문화유산 챗봇 웹앱
문의 : spellrain@naver.com

한국 문화유산에 대한 전문적인 정보를 제공하는 RAG 기반 챗봇 웹애플리케이션입니다.

## 주요 기능

- **RAG 기반 챗봇**: Pinecone 벡터 데이터베이스와 OpenAI GPT를 활용한 정확한 문화유산 정보 제공
- **실시간 채팅**: 깔끔한 UI로 자연스러운 대화 경험
- **대화 내용 다운로드**: 마크다운(.md) 또는 텍스트(.txt) 형식으로 대화 내용 저장
- **대화 초기화**: 원클릭으로 대화 내용 삭제
- **반응형 디자인**: 모바일과 데스크톱 모두에서 최적화된 UI

## 설치 및 실행

### 1. 환경 설정

```bash
# 프로젝트 폴더 생성
mkdir heritage-chatbot
cd heritage-chatbot

# 가상환경 생성 및 활성화
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 필요한 패키지 설치
pip install -r requirements.txt
```

### 2. 환경 변수 설정

`.env` 파일을 프로젝트 루트에 생성하고 다음 내용 추가:

```env
OPENAI_API_KEY=your_openai_api_key_here
PINECONE_API_KEY=your_pinecone_api_key_here
UPSTAGE_API_KEY=your_upstage_api_key_here
```

### 3. 폴더 구조

프로젝트 구조를 다음과 같이 설정:

```
solollm/
├── app.py
├── heri.py
├── requirements.txt
├── README.md
├── .env
└── templates/
    └── index.html
```

### 4. 실행

```bash
python app.py
```

브라우저에서 `http://localhost:5000`으로 접속하면 챗봇을 사용할 수 있습니다.

## 사용법

1. **채팅**: 입력창에 한국 문화유산에 대한 질문을 입력하고 전송
2. **다운로드**: 상단의 "MD로 다운로드" 또는 "TXT로 다운로드" 버튼 클릭
3. **초기화**: "대화 초기화" 버튼으로 모든 대화 내용 삭제

## 예시 질문

- "경복궁에 대해 알려주세요"
- "불국사의 역사가 궁금해요"
- "한국의 유네스코 세계문화유산을 알려주세요"
- "조선왕조실록에 대해 설명해주세요"

## 기술 스택

- **Backend**: Flask, LangChain, OpenAI GPT
- **Vector DB**: Pinecone
- **Embeddings**: Upstage Solar Embedding
- **Frontend**: HTML, CSS, JavaScript (Vanilla)

## 주요 특징

- **RAG (Retrieval Augmented Generation)**: 벡터 데이터베이스에서 관련 문서를 검색하여 정확한 답변 생성
- **전생 추측 기능**: 대화 내용을 바탕으로 재미있는 전생 캐릭터 추측
- **실시간 UI 피드백**: 타이핑 인디케이터와 부드러운 애니메이션
- **파일 다운로드**: 대화 내용을 마크다운 또는 텍스트 형식으로 저장

## 문제 해결

### API 키 관련
- `.env` 파일이 올바르게 설정되었는지 확인
- API 키가 유효하고 충분한 크레딧이 있는지 확인

### Pinecone 연결 오류
- Pinecone 인덱스 이름이 올바른지 확인 (`upstage-index`)
- Pinecone 프로젝트가 활성화되어 있는지 확인

### 패키지 설치 오류
- Python 버전이 3.8 이상인지 확인
- `pip install --upgrade pip`로 pip 업데이트 후 재시도

## 라이선스

spellrain@naver.com