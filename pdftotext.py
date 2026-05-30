import fitz  

def extract_raw_pdf_text(pdf_path, output_txt_path):
    try:
        doc = fitz.open(pdf_path)
        all_text = ""

       
        for page in doc:
            text = page.get_text()
            all_text += text + "\n"

        
        with open(output_txt_path, "w", encoding="utf-8") as f:
            f.write(all_text)
        print(f"가이드북 텍스트 추출 완료: '{output_txt_path}' 파일 확인")
    except Exception as e:
        print(f"PDF 파일 처리 중 오류 발생: {e}")

if __name__ == "__main__":
    extract_raw_pdf_text("K뷰티 화장품 HS 가이드북.pdf", "output.txt")