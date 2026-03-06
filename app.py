from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# --- 통역사(DB) 설정하기 ---
# "내 컴퓨터 현재 폴더에 board.db 라는 파일로 저장해줘!" 라고 통역사에게 알려줍니다.
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///board.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# --- 표(Table) 모양 만들기 ---
# DB에 들어갈 데이터의 이름표(Model)를 파이썬 코드로 만들어줍니다.
class Board(db.Model):
    id = db.Column(db.Integer, primary_key=True) # 번호표 (SQLAlchemy는 고유 번호표가 꼭 필요해요)
    name = db.Column(db.String(100))             # 이름 (글자)
    content = db.Column(db.Text)                 # 내용 (긴 글자)

# 파이썬을 실행할 때, 위에서 만든 모양대로 DB 파일을 자동 생성합니다.
with app.app_context():
    db.create_all()


# --- 첫 화면 보여주기 ---
@app.route('/')
def home():
    # 1. DB에서 이름(name)과 내용(content)만 전부 다 가져와라! (통역사가 알아서 SQL로 번역해줌)
    # 기존 HTML이 post[0], post[1] 방식을 쓰기 때문에 그 모양에 딱 맞게 가져오는 코드입니다.
    posts = db.session.query(Board.name, Board.content).all()
    
    # 2. index.html 화면 띄워주면서 글 목록(posts) 전달하기
    return render_template('index.html', posts=posts)


# --- 글 저장하기 ---
@app.route('/write', methods=['POST'])
def write():
    # 1. 사용자가 html에서 입력한 이름과 내용 가져오기
    user_name = request.form['name']
    user_content = request.form['content']
    
    # 2. 통역사에게 저장해달라고 파이썬 방식으로 부탁하기
    new_post = Board(name=user_name, content=user_content) # "이름이랑 내용 묶어줘"
    db.session.add(new_post)                               # "DB에 추가해줘"
    db.session.commit()                                    # "진짜로 도장 쾅 찍어서 저장해!"
    
    # 3. 저장이 끝났으면 다시 첫 화면('/')으로 쫓아내기 (새로고침 도배 방지)
    return redirect('/')

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=true)
