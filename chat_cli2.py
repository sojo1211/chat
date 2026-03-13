# ============================================================
# chat_cli.py
# 터미널에서 자유롭게 대화 + MySQL에 기록까지 됨
#
# 흐름:
# 터미널 입력
#     ↓
# Spring Boot(/ask) 호출  ← Spring Boot가 켜져 있어야 함!
#     ↓
# script2.py 실행 → Gemini 답변
#     ↓
# MySQL 저장 (자동)
#     ↓
# 터미널에 출력
# ============================================================

import requests

SPRING_URL = "http://localhost:8080/ask"

print("✅ 투자 챗봇 준비완료! 종료하려면 'exit' 입력")
print("⚠️  Spring Boot(8080)가 켜져 있어야 합니다!")
print("-" * 40)

while True:
    question = input("나: ")
    if question.lower() == "exit":
        print("종료합니다!")
        break

    try:
        # Spring Boot /ask 호출 → script2.py 실행 → MySQL 저장까지 자동
        response = requests.post(
            SPRING_URL,
            json={"question": question}
        )
        data = response.json()
        print(f"챗봇: {data['answer']}")
    except Exception as e:
        print(f"❌ 오류: {e}")
        print("Spring Boot가 켜져 있는지 확인하세요!")

    print("-" * 40)