"""
app.py
해외 직구/역직구 성분 및 알레르기 분석기 -- Streamlit 앱

실행: streamlit run app.py
"""
import os

import streamlit as st

import rag_pipeline as rag

ANTHROPIC_API_KEY = getattr(rag, "ANTHROPIC_API_KEY", os.getenv("ANTHROPIC_API_KEY"))

st.set_page_config(page_title="해외 직구/역직구 성분·알레르기 분석기", page_icon="🧴", layout="wide")

LANG_LABELS = {"ko": "한국어", "en": "English", "zh": "中文", "ja": "日本語"}

with st.sidebar:
    st.header("설정 / Settings")
    ui_lang = st.selectbox(
        "언어 / Language / 语言 / 言語",
        options=list(LANG_LABELS.keys()),
        format_func=lambda k: LANG_LABELS[k],
    )

    api_key_input = st.text_input(
        "Anthropic API Key",
        type="password",
        help="비워두면 환경변수/Secrets의 ANTHROPIC_API_KEY를 사용합니다. 이 값은 세션에만 저장됩니다.",
    )
    effective_api_key = api_key_input or ANTHROPIC_API_KEY
    if effective_api_key:
        st.success("API 키가 설정되어 있습니다.")
    else:
        st.warning("API 키 미설정 — 실제 분석 기능을 사용하려면 키를 입력하세요.")

    st.divider()
    st.subheader("알레르기 프로필 / Allergy Profile")
    all_allergens = rag.get_all_allergen_names_ko()
    selected_allergies = st.multiselect("알레르기 성분 선택", options=all_allergens)

st.title("🧴 해외 직구/역직구 성분 및 알레르기 분석기")
st.caption("Claude + LangChain 기반 RAG 데모 · 리뷰 데이터는 합성(synthetic) 데모 데이터입니다.")

tab1, tab2, tab3, tab4 = st.tabs([
    "1. 성분 분석/요약",
    "2. Q&A 챗봇",
    "3. 서식 변환기",
    "4. 리뷰 기반 추천",
])

with tab1:
    st.subheader("성분 텍스트 입력 후 위험 분석 + 요약")
    product_text = st.text_area(
        "제품 성분/설명 (INCI 등)",
        height=150,
        placeholder="예: Water, Glycerin, Fragrance, Methylisothiazolinone ...",
    )
    uploaded_file = st.file_uploader("또는 성분표 텍스트 파일 업로드 (.txt)", type=["txt"])
    if uploaded_file is not None:
        product_text = uploaded_file.read().decode("utf-8", errors="ignore")

    if st.button("분석 실행", key="analyze_btn"):
        if not product_text.strip():
            st.error("성분 텍스트를 입력해 주세요.")
        else:
            with st.spinner("분석 중..."):
                summary = rag.summarize_product(product_text, target_lang=ui_lang, api_key=effective_api_key)
                risk = rag.analyze_risk(product_text, selected_allergies, target_lang=ui_lang, api_key=effective_api_key)
            st.markdown("### 요약")
            st.write(summary)
            st.markdown("### 위험 성분 분석")
            st.write(risk)

with tab2:
    st.subheader("성분/알레르기 지식베이스 Q&A 챗봇")
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for role, content in st.session_state.chat_history:
        with st.chat_message(role):
            st.write(content)

    user_question = st.chat_input("질문을 입력하세요 (ko/en/zh/ja)")
    if user_question:
        st.session_state.chat_history.append(("user", user_question))
        with st.chat_message("user"):
            st.write(user_question)
        with st.chat_message("assistant"):
            with st.spinner("답변 생성 중..."):
                answer = rag.answer_question(user_question, api_key=effective_api_key)
            st.write(answer)
        st.session_state.chat_history.append(("assistant", answer))

with tab3:
    st.subheader("성분 표시 서식 변환기")
    col1, col2 = st.columns(2)
    with col1:
        source_format = st.text_input("원본 형식", value="영문 INCI 콤마 나열")
        label_input = st.text_area("원본 라벨 텍스트", height=150)
    with col2:
        target_format = st.text_input("변환 목표 형식", value="한국 화장품 표시 형식")

    if st.button("변환 실행", key="convert_btn"):
        if not label_input.strip():
            st.error("변환할 라벨 텍스트를 입력해 주세요.")
        else:
            with st.spinner("변환 중..."):
                converted = rag.convert_label_format(
                    label_input, source_format, target_format, api_key=effective_api_key
                )
            st.markdown("### 변환 결과")
            st.write(converted)

with tab4:
    st.subheader("알레르기 프로필 기반 대체 제품 추천")
    category = st.selectbox("제품 카테고리", options=["화장품", "식품"])
    if st.button("추천 받기", key="recommend_btn"):
        if not selected_allergies:
            st.info("사이드바에서 알레르기 성분을 선택하면 더 정확한 추천을 받을 수 있습니다. 선택 없이도 일반 추천을 진행합니다.")
        with st.spinner("추천 생성 중..."):
            recommendation = rag.recommend_alternatives(
                selected_allergies, category=category, target_lang=ui_lang, api_key=effective_api_key
            )
        st.markdown("### 추천 결과 (리뷰 근거 포함)")
        st.write(recommendation)

st.divider()
st.caption("본 서비스는 교육용 캡스톤 프로젝트이며, 리뷰 데이터는 합성(synthetic) 데모 데이터입니다.")
