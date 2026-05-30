import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
import joblib
import os

print("데이터 로드 및 모델 학습을 시작합니다.\n")

excel_path = 'trainingset.xlsx'
if not os.path.exists(excel_path):
    print(f"'{excel_path}' 파일이 없습니다. textlearn.py를 먼저 실행해 주세요.")
    exit()

df = pd.read_excel(excel_path)
df = df.dropna(subset=['full_text', 'hs_code'])


df['hs_2digit'] = df['hs_code'].astype(str).str.zfill(4).str[:2]

target_classes = ['33', '34', '39', '85']
df_final = df[df['hs_2digit'].isin(target_classes)].copy()


custom_stop_words = ['물품', '설명', '제품', '용도', '사용', '경우', '포함', '수출용', '본']
vectorizer = TfidfVectorizer(
    max_features=5000, 
    stop_words=custom_stop_words, 
    analyzer='char_wb',
    ngram_range=(2, 3)    
)

X = vectorizer.fit_transform(df_final['full_text'])
y = df_final['hs_2digit']


X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)


print("랜덤 포레스트 앙상블 학습 \n")
model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced')
model.fit(X_train, y_train)


y_pred = model.predict(X_test)

print("="*60)
print(f"■ [표 1] 다중 클래스 최종 정확도(Accuracy): {accuracy_score(y_test, y_pred):.4f}")
print("="*60)
print("\n■ [표 2] 류별 상세 성능 지표 (Macro-F1 포함)")
print(classification_report(y_test, y_pred, zero_division=0))
print("="*60)
print("\n■ [표 3] 다중 클래스 혼동 행렬 (Confusion Matrix)")
cm = confusion_matrix(y_test, y_pred, labels=target_classes)

cm_df = pd.DataFrame(cm, 
                     index=[f'실제 {c}류' for c in target_classes], 
                     columns=[f'예측 {c}류' for c in target_classes])
print(cm_df)
print("="*60)


joblib.dump(vectorizer, 'tfidf_vectorizer.pkl')
joblib.dump(model, 'hs_classifier_model.pkl')
print("\n 모델 학습 완료! 웹 연결을 위한 아티팩트(.pkl) 2개가 저장되었습니다.")