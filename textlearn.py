import re
import pandas as pd
import random
import os

def generate_dummy_data():
    print("증강용 Dummy Data 생성을 시작합니다 (33, 34, 39, 85류)")
    dummy_records = []
    
    data_recipes = {
        "33": {"hs_code": "3304", "ingredients": ["에센셜 오일", "글리세린", "히알루론산", "정제수", "추출물"], "forms": ["크림", "스킨 로션", "수분 마스크팩", "앰플"]},
        "34": {"hs_code": "3401", "ingredients": ["유기계면활성제", "지방산 나트륨", "식물성 유지", "세정 성분"], "forms": ["고형 비누", "폼 클렌저", "바디 워시", "액체 세정제"]},
        "39": {"hs_code": "3923", "ingredients": ["폴리에틸렌", "폴리프로필렌", "PET", "재활용 플라스틱"], "forms": ["화장품 공병", "크림용 튜브", "플라스틱 케이스", "파우치"]},
        "85": {"hs_code": "8543", "ingredients": ["LED 모듈", "충전식 배터리", "미세 전류 단자", "진동 모터"], "forms": ["미용 마스크", "전동 클렌저", "고주파 마사지기", "갈바닉 기기"]},
    }

    for chapter, recipe in data_recipes.items():
        for _ in range(200):
            if chapter in ["33", "34"]:
                text = f"본 물품은 {random.choice(recipe['ingredients'])}을(를) 주성분으로 하는 {random.choice(recipe['forms'])} 제품으로, K-뷰티 수출용 물품임."
            elif chapter == "39":
                text = f"본 물품은 {random.choice(recipe['ingredients'])} 재질로 성형된 {random.choice(recipe['forms'])} 물품으로, 화장품 내용물을 포장하기 위한 빈 용기임."
            elif chapter == "85":
                text = f"본 물품은 {random.choice(recipe['ingredients'])}을(를) 내장하여 작동하는 {random.choice(recipe['forms'])} 물품으로, 미용 및 피부 관리를 위한 디바이스임."
            dummy_records.append({"hs_code": recipe["hs_code"], "full_text": text})
        
    return pd.DataFrame(dummy_records)


def extract_data(txt_path):
    print("output.txt 파일에서 비정형 텍스트를 추출하고 가공합니다")

    if not os.path.exists(txt_path):
        print(f" 에러: '{txt_path}' 파일이 없습니다. pdftotext.py를 먼저 실행해 주세요.")
        return pd.DataFrame()

    try:
        with open(txt_path, "r", encoding="utf-8") as f:
            text = f.read()

        structured_results = []
        target_classes = ['33', '34', '39', '85']
        
       
        text = re.sub(r'\s+', ' ', text).strip()
        
       
        matches = re.finditer(r'(\d{4})[\.\-\s]*(.*?)(?=\d{4}[\.\-\s]*|$)', text)
        
        for match in matches:
            hs_code = match.group(1)
            description = match.group(2).strip()
            
           
            hs_2digit = hs_code[:2]
            if hs_2digit in target_classes and len(description) > 15:
                
               
                refined_desc = re.sub(r'[^가-힣a-zA-Z0-9\s\.\,\(\)]', '', description)
                
                structured_results.append({
                    "hs_code": hs_code,
                    "full_text": refined_desc.strip()
                })
                
        return pd.DataFrame(structured_results)
    
    except Exception as e:
        print(f"텍스트 파싱 및 가공 중 오류 발생: {e}")
        return pd.DataFrame()


if __name__ == "__main__":
    INPUT_TXT = "output.txt"
    OUTPUT_EXCEL = "trainingset.xlsx"

    df_txt = extract_data(INPUT_TXT)
    df_dummy = generate_dummy_data()

  
    df_final = pd.concat([df_txt, df_dummy], ignore_index=True)
    df_final = df_final.dropna(subset=['full_text', 'hs_code'])
    

    df_final.to_excel(OUTPUT_EXCEL, index=False)
    print(f"\n 4대 K-뷰티 핵심 류 데이터셋 구축 및 텍스트 가공 완료! (총 {len(df_final)}개 레코드)")