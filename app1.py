from flask import Flask, request, session
import random

app = Flask(__name__)
app.secret_key = "sentence_game"

def split_sentences(text):
    text = text.replace("?", ".")
    text = text.replace("!", ".")

    parts = text.split(".")

    result = []

    for sentence in parts:
        sentence = sentence.strip()

        if sentence != "":
            result.append(sentence)

    return result

@app.route("/", methods=["GET", "POST"])
def home():

    message = ""
    question = ""
    kor = ""
    answer_box = ""

    if request.method == "POST":

        action = request.form.get("action")

        if action == "start":

            eng_text = request.form.get("eng_text")
            kor_text = request.form.get("kor_text")

            eng_sentences = split_sentences(eng_text)
            kor_sentences = split_sentences(kor_text)

            session["eng"] = eng_sentences
            session["kor"] = kor_sentences
            session["num"] = 0
            session["wrong_eng"] = []
            session["wrong_kor"] = []

        elif action == "check":

            user_answer = request.form.get("user_answer")
            real_answer = session["eng"][session["num"]]

            if user_answer.split() == real_answer.split():

                message = "정답!"

            else:

                message = "오답! 정답: " + real_answer

                wrong_eng = session["wrong_eng"]
                wrong_kor = session["wrong_kor"]

                wrong_eng.append(real_answer)

                if session["num"] < len(session["kor"]):
                    wrong_kor.append(session["kor"][session["num"]])
                else:
                    wrong_kor.append("")

                session["wrong_eng"] = wrong_eng
                session["wrong_kor"] = wrong_kor

            session["num"] = session["num"] + 1

    if "eng" in session and session["num"] < len(session["eng"]):

        now = session["num"]

        answer = session["eng"][now]

        words = answer.split()

        mixed = words.copy()

        random.shuffle(mixed)

        if mixed == words:
            random.shuffle(mixed)

        question = " ".join(mixed)

        if now < len(session["kor"]):
            kor = session["kor"][now]

        answer_box = """
        <form method="post">
            <input type="hidden" name="action" value="check">

            <input
                name="user_answer"
                placeholder="올바른 문장을 입력하세요"
            >

            <button type="submit">정답 확인</button>
        </form>
        """

    elif "eng" in session:

        message = message + "<br>모든 문제를 풀었습니다."

        if len(session["wrong_eng"]) > 0:

            answer_box = """
            <form method="post" action="/wrong">
                <button type="submit">틀린 문장 다시 보기</button>
            </form>
            """

    return f"""
    <html>
    <head>
        <meta charset="UTF-8">
        <title>문장 배열</title>

        <style>
            body {{
                font-family: Arial, sans-serif;
                max-width: 1000px;
                margin: 30px auto;
                padding: 20px;
                background-color: #f5f5f5;
            }}

            .container {{
                background-color: white;
                padding: 25px;
                border-radius: 10px;
            }}

            textarea {{
                width: 100%;
                height: 120px;
                padding: 10px;
                font-size: 16px;
                box-sizing: border-box;
            }}

            input {{
                width: 70%;
                padding: 10px;
                font-size: 16px;
                box-sizing: border-box;
            }}

            button {{
                padding: 10px 15px;
                font-size: 16px;
                cursor: pointer;
            }}

            .box {{
                background-color: #fafafa;
                border: 1px solid #ddd;
                border-radius: 8px;
                padding: 15px;
                margin-top: 20px;
            }}

            .text {{
                white-space: pre-wrap;
                word-break: break-word;
                overflow-wrap: break-word;
                line-height: 1.8;
            }}

            .message {{
                font-weight: bold;
                font-size: 18px;
            }}
        </style>
    </head>

    <body>

        <div class="container">

            <h1>문장 배열</h1>

            <p>※ 6단어 이상의 문장을 입력하는 것을 추천합니다.</p>

            <form method="post">

                <input type="hidden" name="action" value="start">

                <p><b>영어 문장 입력</b></p>

                <textarea name="eng_text"></textarea>

                <p><b>해석 입력</b></p>

                <textarea name="kor_text"></textarea>

                <br><br>

                <button type="submit">시작</button>

            </form>

            <hr>

            <p class="message">{message}</p>

            <div class="box">
                <h2>해석</h2>
                <p class="text">{kor}</p>
            </div>

            <div class="box">
                <h2>섞인 문장</h2>
                <p class="text">{question}</p>
            </div>

            {answer_box}

        </div>

    </body>
    </html>
    """

@app.route("/wrong", methods=["POST"])
def wrong():

    wrong_eng = session.get("wrong_eng", [])
    wrong_kor = session.get("wrong_kor", [])

    result = """
    <html>
    <head>
        <meta charset="UTF-8">
        <title>틀린 문장 복습</title>

        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 1000px;
                margin: 30px auto;
                padding: 20px;
                background-color: #f5f5f5;
            }

            .container {
                background-color: white;
                padding: 25px;
                border-radius: 10px;
            }

            .box {
                background-color: #fafafa;
                border: 1px solid #ddd;
                border-radius: 8px;
                padding: 15px;
                margin-top: 20px;
            }

            .text {
                white-space: pre-wrap;
                word-break: break-word;
                overflow-wrap: break-word;
                line-height: 1.8;
            }

            a {
                display: inline-block;
                margin-top: 20px;
            }
        </style>
    </head>

    <body>
    <div class="container">
        <h1>틀린 문장 복습</h1>
    """

    for i in range(len(wrong_eng)):

        result += '<div class="box">'
        result += '<p class="text"><b>해석:</b> ' + wrong_kor[i] + '</p>'
        result += '<p class="text"><b>정답:</b> ' + wrong_eng[i] + '</p>'
        result += '</div>'

    result += '<a href="/">처음으로</a>'
    result += """
    </div>
    </body>
    </html>
    """

    return result

if __name__ == "__main__":
    app.run()
