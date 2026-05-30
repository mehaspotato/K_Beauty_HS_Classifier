import streamlit as st
import numpy as np
import joblib

st.set_page_config(page_title="K-Beauty HS AI", page_icon="💄", layout="centered")

st.title(" K-뷰티 수출기업 HS 코드 자동 분류 시스템")
st.caption("자연어 처리(NLP) 및 다중 클래스(Multi-class) 랜덤 포레스트 판별 엔진")

@st.cache_resource
def load_saved_artifacts():
    try:
        vectorizer = joblib.load('tfidf_vectorizer.pkl')
        model = joblib.load('hs_classifier_model.pkl')
        return vectorizer, model
    except Exception:
        return None, None

vectorizer, model = load_saved_artifacts()

if vectorizer is None or model is None:
    st.error(" 학습 완료된 모델 파일(.pkl)을 찾을 수 없습니다. 터미널에서 'python trainmodel.py'를 먼저 실행해 주세요.")
    st.stop()

st.divider()


user_input = st.text_area(
    "수출 상품의 설명 또는 주요 성분 명세서를 입력하세요", 
    placeholder="예: 천연모를 가공하여 만든 화장용 메이크업 브러시 잡품", 
    height=150
)


if st.button("HS 코드 자동 분류 실행", use_container_width=True):
    
    if len(user_input.strip()) < 2:
        st.warning("입력된 내용이 너무 짧습니다. 정확한 분석을 위해 상품의 구체적인 성분이나 용도를 포함하여 길게 작성해 주세요.")
        
    else:
        input_vec = vectorizer.transform([user_input])
        
        if input_vec.nnz == 0:
            st.error("**분류 불가:** 입력하신 텍스트에서 품목 분류를 위한 유의미한 K-뷰티 핵심 키워드를 찾지 못했습니다.\n\n기호나 단답형 대신, 구체적인 성분과 용도를 문장으로 입력해 주세요.")
            
        else:
            prediction = model.predict(input_vec)[0]
            proba = model.predict_proba(input_vec)
            max_proba = np.max(proba) * 100
            
            st.success(" AI 모델 분석 완료")
            
            res_col1, res_col2 = st.columns(2)
            with res_col1:
                st.metric("최종 예측 HS 2단위", f"제 {prediction} 류")
            with res_col2:
                st.metric("예측 신뢰도 (Confidence)", f"{max_proba:.2f} %")
                
            st.divider()
     
            guide_map = {
                "33": "**HS 제33류 (화장품 및 미용 용품)**\n\n* **대상 품목:** 기초화장품, 색조화장품, 향수, 마스크팩, 샴푸 등 완제품 구조\n* **통관 유의사항:** 수입국 화장품 인증 규제 및 성분 명세서(COA) 사전 확보 필",
                "34": "**HS 제34류 (비누 및 세정제류)**\n\n* **대상 품목:** 고형 비누, 유기계면활성제 조제물, 폼 클렌저, 바디 워시 등 세정 목적 제품\n* **통관 유의사항:** 계면활성제 성분비에 따른 화학물질 규제 법령 준수 여부 확인 요망",
                "39": "**HS 제39류 (플라스틱 용기)**\n\n* **대상 품목:** 플라스틱 공병, 튜브, 팩트 케이스 등 포장재\n* **통관 유의사항:** 화장품 내용물이 없는 '빈 용기' 상태로 수출/수입 시에만 적용",
                "85": "**HS 제85류 (전기기기)**\n\n* **대상 품목:** LED 미용 마스크, 전동 클렌저, 고주파 피부 마사지기\n* **통관 유의사항:** 수출 대상국의 전파인증(KC, CE, FCC 등) 및 배터리 안전 인증 필수",
            }
            
            st.markdown("수출 실무자 통관 안내 가이드")
            st.info(guide_map.get(prediction, "상세 관세율표 및 수입 요건 확인 요망"))