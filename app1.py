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
                style="width:400px;"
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
        <title>문장 배열 게임</title>
    </head>

    <body>

        <h2>문장 배열 게임</h2>

        <p>※ 6단어 이상의 문장을 입력하는 것을 추천합니다.</p>

        <form method="post">

            <input type="hidden" name="action" value="start">

            <p>영어 문장 입력</p>

            <textarea
                name="eng_text"
                rows="5"
                cols="60"
            ></textarea>

            <p>해석 입력</p>

            <textarea
                name="kor_text"
                rows="5"
                cols="60"
            ></textarea>

            <br><br>

            <button type="submit">시작</button>

        </form>

        <hr>

        <p>{message}</p>

        <h3>해석</h3>
        <p>{kor}</p>

        <h3>섞인 문장</h3>
        <p>{question}</p>

        {answer_box}

    </body>
    </html>
    """

@app.route("/wrong", methods=["POST"])
def wrong():

    wrong_eng = session.get("wrong_eng", [])
    wrong_kor = session.get("wrong_kor", [])

    result = "<h2>틀린 문장 복습</h2>"

    for i in range(len(wrong_eng)):

        result += "<p>"
        result += "해석: " + wrong_kor[i] + "<br>"
        result += "정답: " + wrong_eng[i]
        result += "</p><hr>"

    result += '<a href="/">처음으로</a>'

    return result

if __name__ == "__main__":
    app.run()