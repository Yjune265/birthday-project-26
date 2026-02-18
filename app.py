import json
import os
from flask import Flask, render_template, jsonify, request

app = Flask(__name__)

# 데이터 파일 경로 (서버 재시작 시에도 상태 유지를 위함)
DATA_FILE = 'game_state.json'

# 초기 상태 정의
DEFAULT_STATE = {
    "current_stage": 0,      # 0: 대기중, 1~6: 각 스테이지
    "selected_choice": None, # Stage 5에서 선택한 값 ('A': 옷수선펍, 'B': 바닐라스카이)
    "admin_message": ""      # (옵션) 실시간으로 띄워줄 공지사항 텍스트
}

def load_state():
    """파일에서 게임 상태를 불러옵니다."""
    if not os.path.exists(DATA_FILE):
        return DEFAULT_STATE.copy()
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return DEFAULT_STATE.copy()

def save_state(state):
    """게임 상태를 파일에 저장합니다."""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(state, f, indent=4, ensure_ascii=False)

@app.route('/')
def index():
    """오빠가 보는 메인 화면 (Client)"""
    return render_template('index.html')

@app.route('/admin')
def admin():
    """내가 보는 관리자 화면 (Admin)"""
    return render_template('admin.html')

# --- API 통신 영역 ---

@app.route('/api/status', methods=['GET'])
def get_status():
    """현재 게임 상태 반환 (Client가 2초마다 호출)"""
    state = load_state()
    return jsonify(state)

@app.route('/api/stage', methods=['POST'])
def update_stage():
    """스테이지 변경 (Admin이 호출)"""
    data = request.json
    new_stage = data.get('stage')
    
    state = load_state()
    state['current_stage'] = int(new_stage)
    
    # 스테이지가 5 미만으로 돌아가면 선택지도 초기화 (재시작 시 유용)
    if state['current_stage'] < 5:
        state['selected_choice'] = None
        
    save_state(state)
    return jsonify(success=True, state=state)

@app.route('/api/choice', methods=['POST'])
def submit_choice():
    """Stage 5 선택지 제출 (Client가 호출)"""
    data = request.json
    choice = data.get('choice') # 'A' or 'B'
    
    state = load_state()
    state['selected_choice'] = choice
    save_state(state)
    
    return jsonify(success=True)

@app.route('/api/reset', methods=['POST'])
def reset_game():
    """게임 초기화 (테스트용)"""
    save_state(DEFAULT_STATE.copy())
    return jsonify(success=True)

if __name__ == '__main__':
    # host='0.0.0.0'으로 설정해야 같은 와이파이 내에서 오빠 폰으로 접속 가능
    app.run(debug=True, host='0.0.0.0', port=5000)