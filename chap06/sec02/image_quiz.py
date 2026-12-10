from glob import glob  # for문으로 여러 파일의 경로를 가져오기 위해 선언
from openai import OpenAI
from dotenv import load_dotenv
import os
import base64

load_dotenv()
api_key = os.getenv("CHATGPT_API_KEY")  # 환경 변수에서 API 키 가져오기
client = OpenAI(api_key=api_key)  # 오픈AI 클라이언트의 인스턴스 생성


def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


def image_quiz(image_path):

    # 이미지 경로를 매개변수를 받아 encode_image 함수를 이용해 이미지를 base64로 인코딩
    base64_image = encode_image(image_path)

    # 문제를 어떻게 출제해야 할지 예시를 포함해 프롬프트를 작성합니다.
    quiz_prompt = """
    제공한 이미지를 바탕으로, 다음과 같은 양식으로 퀴즈를 만들어 주세요.
    정답은 (1)~(4) 중 하나만 해당하도록 출제하세요.
    아래는 예시입니다.
    ----- 예시 -----
    
    Q: 다음 이미지에 대한 설명 중 옳지 않은 것은 무엇인가요?
    - (1)
    - (2)
    - (3)
    - (4)
    
    정답: (4) 점원은 노란색 티셔츠가 아닌 파란색 티셔츠를 입었습니다.
    (주의: 정답은 (1)~(4) 중 하나만 선택하도록 출제하세요.)
    ======
    """

    # 인코딩된 이미지를 GPT에 보낸 때 사용할 프롬프트를 quiz_prompt 변수에 담는다.
    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": quiz_prompt},
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{base64_image}",
                    },
                },
            ],
        }
    ]

    response = client.chat.completions.create(model="gpt-4o", messages=messages)

    # GPT가 생성한 답변에서 content의 텍스트만 추출하여 반환합니다.
    return response.choices[0].message.content


q = image_quiz("./chap06/data/images/rapha-wilde-30ezGSSBKgY-unsplash.jpg")
print(q)

# for 문을 사용해 계속 생성되는 문제들을 덧붙여 나가기 위해
# 빈 문자열 txt를 선언하고 문제 번호를 매기기 위해 no 변수를 선언합니다.
txt = ""
no = 1

# for 문으로 ./data/images/ 폴더 내의 모든 JPG 파일을 사용합니다.
# 첫 번째로 수행할 작업은 방금 만든 image_quiz 함수를 사용하여 퀴즈를 생성하는 일입니다.
# GPT가 실수를 하거나 오류를 일으킬 수 있으므로 try 문으로 처리하고,
# 오류가 발생하면 해당 문제는 출제하지 않도록 단순하게 구현합니다.
for g in glob("./chap06/data/images/*.jpg"):
    try:
        q = image_quiz(g)
    except Exception as e:
        print(e)
        continue

    divider = f"## 문제 {no}\n\n"
    print(divider)

    # 마크다운 형식으로 결과를 보기 좋게 출력하는 코드입니다.
    # GPT가 출제한 문제 위에 이미지를 표시하기 위해 이미지 파일명만 추출하여
    # ![image](filename) 형식으로 링크를 만들고 이를 txt에 덧붙입니다.
    # 문제들 사이에 구분선을 추가해 가독성을 높였습니다.
    txt += divider
    filename = os.path.basename(g)
    txt += f"![image]({filename})\n\n"

    ## 문제 추가
    print(q)
    txt += q + "\n\n----------------\n\n"

    # 출제된 문제는 이미지가 있는 폴더(./data/images)에 마크다운 파일로 저장합니다.
    # 이미지 파일이 이미 있는 폴더에 마크다운 파일을 저장하므로 이미지 파일 링크를 만들 때는
    # 전체 경로를 쓸 필요 없이 이미지 파일명만 남겨도 문제없이 연결됩니다.
    # for 문이 종료된 후 문제들을 모두 txt에 담아 마크다운 파일로 저장할 수도 있지만,
    # GPT가 문제를 작성하는 중에도
    # .md 파일을 실시간으로 열어서 확인할 수 있도록 for 문 안에 파일 저장 코드를 추가합니다.
    with open("./chap06/data/images/image_quiz.md", "w", encoding="utf-8") as f:
        f.write(txt)

    # 문제 번호 증가
    no += 1
