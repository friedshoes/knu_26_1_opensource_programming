from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
import random
import requests
from bs4 import BeautifulSoup
import json

app = Flask(__name__)

# --- 음식 데이터 (하드코딩된 JSON 형식의 리스트) ---
food_data =[
    {"restaurant": "김밥천국", "menu": "돈까스", "price": "8000원"},
    {"restaurant": "버거킹", "menu": "와퍼세트", "price": "9000원"},
    {"restaurant": "홍콩반점", "menu": "짬뽕", "price": "7500원"},
    {"restaurant": "맥도날드", "menu": "빅맥세트", "price": "7000원"}
]

# --- 통역사(DB) 설정하기 ---
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///board.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# --- 표(Table) 모양 만들기 ---
class Board(db.Model):
    id = db.Column(db.Integer, primary_key=True) 
    name = db.Column(db.String(100))             
    content = db.Column(db.Text)                 

# 파이썬을 실행할 때, 위에서 만든 모양대로 DB 파일을 자동 생성합니다.
with app.app_context():
    db.create_all()


# --- [메인 화면] 가장 처음 접속하는 화면 ---
@app.route('/')
def home():
    # 메인 화면 역할을 할 index.html을 렌더링 (base.html의 틀을 씀)
    return render_template('index.html')


# ---[페이지 1] 메세지 페이지 ---
@app.route('/messages')
def messages():
    # DB에서 데이터 가져오기
    posts = db.session.query(Board.name, Board.content).all()
    # messages.html 화면 띄워주면서 글 목록(posts) 전달하기
    return render_template('messages.html', posts=posts, keyword='')


# --- [기능] 메세지 검색하기 ---
@app.route('/messages/search')
def search_messages():
    keyword = request.args.get('keyword', '').strip()

    query = db.session.query(Board.name, Board.content)
    if keyword:
        query = query.filter(Board.content.contains(keyword))

    posts = query.all()
    return render_template('messages.html', posts=posts, keyword=keyword)


# --- [기능] 메세지 글 저장하기 ---
@app.route('/write', methods=['POST'])
def write():
    # 1. 사용자가 html에서 입력한 이름과 내용 가져오기
    user_name = request.form['name']
    user_content = request.form['content']
    
    # 2. DB에 추가
    new_post = Board(name=user_name, content=user_content) 
    db.session.add(new_post)                               
    db.session.commit()                                    
    
    # 3. 저장이 끝났으면 메시지 게시판('/messages')으로 이동
    return redirect('/messages')


# --- [페이지 2] 음식 메뉴 추천 페이지 ---
@app.route('/food')
def food_recommend():
    # 음식 데이터 중 하나를 랜덤으로 선택
    recommended = random.choice(food_data)
    
    # 선택된 데이터를 food.html로 전달
    return render_template('food.html', food=recommended)


# --- [페이지 3] 학교 홈페이지 파싱 페이지 ---
# --- [페이지 3] 경북대학교 특정 게시글 파싱 페이지 ---
# --- [페이지 3] 경북대학교 공지사항 목록 파싱 페이지 ---
@app.route('/school')
def school_parse():
    # [중요] 상세보기가 아닌 공지사항 '목록' 페이지의 주소여야 합니다.
    school_url = "https://www.knu.ac.kr/wbbs/wbbs/bbs/btin/stdList.action?menu_idx=42"
    base_url = "https://www.knu.ac.kr" # 상대경로를 절대경로로 만들기 위한 기본 도메인
    
    parsed_data =[]
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        response = requests.get(school_url, headers=headers)
        response.raise_for_status() 
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # tr:nth-child(1) 에서 :nth-child(1)을 제거하여 모든 tr의 제목을 가져옵니다.
        # "클래스 이름이 subject인 태그 안에 있는 모든 a 태그를 가져와라" 라는 뜻입니다.
        notices = soup.select('td.subject a')
        
        for notice in notices:
            # 1. 제목 추출
            title = notice.get_text(strip=True)
            
            # 2. 링크 추출
            link = notice.get('href')
            
            # 학교 홈페이지 링크는 보통 '/wbbs/...' 처럼 상대경로로 되어있을 확률이 높습니다.
            # 앞에 학교 도메인을 붙여서 클릭 시 정상 이동하도록 만듭니다.
            if link and link.startswith('/'):
                full_link = base_url + link
            elif link and link.startswith('http'):
                full_link = link
            else:
                # 'stdViewBtin.action?...' 처럼 시작할 경우
                full_link = "https://www.knu.ac.kr/wbbs/wbbs/bbs/btin/" + str(link)
                
            parsed_data.append({"title": title, "link": full_link})
            
    except Exception as e:
        parsed_data = [{"title": f"파싱 오류 발생: {str(e)}", "link": "#"}]

    # 다시 여러 개의 목록을 넘기므로 변수명을 notices로 전달
    return render_template('school.html', notices=parsed_data)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
