# 해외 직구/역직구 성분 및 알레르기 분석기

부산외국어대학교 "Claude Code와 LangChain & RAG 기반 다국어 특화 실용 서비스 개발 및 배포" 캡스톤 프로젝트

## 개요

해외 직구/역직구 식품·화장품의 성분표를 다국어(한국어/영어/중국어/일본어)로 분석하고,
사용자의 알레르기 프로필과 대조하여 위험 성분을 설명해주는 Claude + LangChain 기반 RAG 서비스입니다.

- **요약**: 긴 성분/제품 설명을 간결하게 요약
- **맥락 분석**: 알레르기 프로필과 성분을 RAG로 대조하여 위험도 설명
- **Q&A**: 성분/알레르기 지식베이스에 대한 다국어 질의응답
- **서식 변환**: 해외 라벨 표기 <-> 한국 표시 형식 변환
- **추천**: 합성 리뷰 데이터를 근거로 안전한 대체 제품/성분 추천

## 주요 파일

| 파일 | 설명 |
|---|---|
| `analyzer.ipynb` | 데이터 생성 + RAG 구축 + 체인 구성 전체 과정을 담은 메인 노트북 |
| `rag_pipeline.py` | 노트북에서 리팩터링된 RAG/체인 모듈 (앱에서 import) |
| `app.py` | Streamlit 앱 (`streamlit run app.py`) |
| `data/raw/` | 원본 데이터 (식품 알레르겐, 화장품 성분, 합성 리뷰, PDF 가이드) |
| `data/processed/` | 전처리된 통합 마스터 테이블 |
| `vectorstore/chroma_db/` | Chroma 벡터스토어 영속화 디렉토리 |

## 로컬 실행 방법

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 프로젝트 루트에 .env 파일을 직접 생성한 후 아래 "환경변수" 항목을 참고하여 값을 입력하세요.
jupyter nbconvert --to notebook --execute --inplace analyzer.ipynb  # 데이터/벡터스토어 생성

streamlit run app.py
```

## 환경변수 (.env)

```
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxxxxxx
DATA_GO_KR_SERVICE_KEY=
```

`DATA_GO_KR_SERVICE_KEY`가 없어도 fallback 데이터셋으로 정상 동작합니다.
`ANTHROPIC_API_KEY`가 없으면 RAG 검색/데이터 생성은 정상 동작하지만, 실제 Claude 호출이
필요한 기능(요약/맥락분석/Q&A/서식변환/추천)은 안내 메시지를 반환합니다.

## 배포 (Streamlit Community Cloud)

1. `git init && git add . && git commit -m "init"`
2. GitHub 저장소 생성 후 push
3. https://share.streamlit.io 에서 New app -> 저장소 선택, Main file path: `app.py`
4. Secrets에 `ANTHROPIC_API_KEY` 입력 (`.streamlit/secrets.toml.example` 참고)
5. Deploy

## 데이터에 대한 중요 고지

- **리뷰 데이터는 합성(synthetic) 데모 데이터**입니다. 화해 앱 등 실제 사이트를 스크래핑하지 않았으며,
  ToS(이용약관) 위반 리스크를 피하기 위해 코드로 생성한 가상의 리뷰입니다.
- **화장품 성분 데이터**는 특정 사이트 스크래핑이 아닌 수기 큐레이션 참고 자료입니다.
- **식품 알레르겐 데이터**는 공공데이터포털 API 연동을 시도하며, 실패 시 공개적으로 잘 알려진
  fallback 데이터셋을 사용합니다.

## 향후 개선 방향

`analyzer.ipynb`의 마지막 섹션(J. 마무리/향후 개선) 참고.
