import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import os
import random
from io import BytesIO
import asyncio
import edge_tts

# Cấu hình trang web thân thiện cho trẻ 7 tuổi
st.set_page_config(page_title="Bé Vui Học Tiếng Anh", page_icon="🦁", layout="centered")

st.markdown("""
<style>
    .big-word { font-size: 48px !important; font-weight: bold; color: #FF6B6B; text-align: center; }
    .emoji-box { font-size: 90px !important; text-align: center; line-height: 1.2; }
    .meaning-text { font-size: 26px !important; color: #2B5876; text-align: center; font-weight: 600; }
    .stButton>button { font-size: 20px !important; border-radius: 15px !important; padding: 12px 20px !important; }
</style>
""", unsafe_allow_html=True)

EXCEL_FILE = "tu_vung_cho_be.xlsx"

# Tự động tạo file từ vựng mẫu nếu chưa có (phụ huynh có thể mở file này để thêm từ mới)
def khoi_tao_du_lieu():
    if not os.path.exists(EXCEL_FILE):
        data = [
            {"Chu_de": "Con vật", "Tieng_Anh": "Cat", "Tieng_Viet": "Con mèo", "Bieu_tuong": "🐱", "Cau_mau": "It is a cute cat."},
            {"Chu_de": "Con vật", "Tieng_Anh": "Dog", "Tieng_Viet": "Con chó", "Bieu_tuong": "🐶", "Cau_mau": "I love my dog."},
            {"Chu_de": "Con vật", "Tieng_Anh": "Lion", "Tieng_Viet": "Sư tử", "Bieu_tuong": "🦁", "Cau_mau": "The lion is big."},
            {"Chu_de": "Con vật", "Tieng_Anh": "Fish", "Tieng_Viet": "Con cá", "Bieu_tuong": "🐟", "Cau_mau": "A fish can swim."},
            {"Chu_de": "Trái cây", "Tieng_Anh": "Apple", "Tieng_Viet": "Quả táo", "Bieu_tuong": "🍎", "Cau_mau": "I eat an apple."},
            {"Chu_de": "Trái cây", "Tieng_Anh": "Banana", "Tieng_Viet": "Quả chuối", "Bieu_tuong": "🍌", "Cau_mau": "The banana is yellow."},
            {"Chu_de": "Trái cây", "Tieng_Anh": "Orange", "Tieng_Viet": "Quả cam", "Bieu_tuong": "🍊", "Cau_mau": "I like orange juice."},
            {"Chu_de": "Màu sắc", "Tieng_Anh": "Red", "Tieng_Viet": "Màu đỏ", "Bieu_tuong": "🔴", "Cau_mau": "My ball is red."},
            {"Chu_de": "Màu sắc", "Tieng_Anh": "Blue", "Tieng_Viet": "Màu xanh dương", "Bieu_tuong": "🔵", "Cau_mau": "The sky is blue."},
            {"Chu_de": "Màu sắc", "Tieng_Anh": "Yellow", "Tieng_Viet": "Màu vàng", "Bieu_tuong": "🟡", "Cau_mau": "The sun is yellow."},
            {"Chu_de": "Số đếm", "Tieng_Anh": "One", "Tieng_Viet": "Số 1", "Bieu_tuong": "1️⃣", "Cau_mau": "I have one nose."},
            {"Chu_de": "Số đếm", "Tieng_Anh": "Two", "Tieng_Viet": "Số 2", "Bieu_tuong": "2️⃣", "Cau_mau": "I have two eyes."},
            {"Chu_de": "Số đếm", "Tieng_Anh": "Three", "Tieng_Viet": "Số 3", "Bieu_tuong": "3️⃣", "Cau_mau": "Three little pigs."},
        ]
        pd.DataFrame(data).to_excel(EXCEL_FILE, index=False)

@st.cache_data

@st.cache_data
def tao_am_thanh(van_ban, giong="en-US-AnaNeural", cham=False):
    toc_do = "-35%" if cham else "+0%"
    
    async def _chay_tts():
        communicate = edge_tts.Communicate(van_ban, giong, rate=toc_do)
        audio_bytes = b""
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_bytes += chunk["data"]
        return audio_bytes

    return asyncio.run(_chay_tts())
    fp = BytesIO()
    tts.write_to_fp(fp)
    fp.seek(0)
    return fp.read()

khoi_tao_du_lieu()
df = pd.read_excel(EXCEL_FILE)

# Khởi tạo trạng thái điểm số & thẻ học
if "stars" not in st.session_state:
    st.session_state.stars = 0
if "card_idx" not in st.session_state:
    st.session_state.card_idx = 0
if "quiz_word" not in st.session_state:
    st.session_state.quiz_word = None
if "quiz_options" not in st.session_state:
    st.session_state.quiz_options = []
if "spell_word" not in st.session_state:
    st.session_state.spell_word = None

# Thanh tiêu đề & điểm thưởng
col_title, col_star = st.columns([3, 1])
with col_title:
    st.title("🌈 Bé Vui Học Tiếng Anh")
with col_star:
    st.metric("Sao của bé", f"⭐ {st.session_state.stars}")

# Chọn chủ đề ở thanh bên
ds_chu_de = ["Tất cả"] + list(df["Chu_de"].unique())
chu_de_chon = st.sidebar.selectbox("🎯 Chọn chủ đề học:", ds_chu_de)
# Chọn người phát âm
ds_giong_doc = {
    "👧 Bé gái Ana (Mỹ - Dễ thương)": "en-US-AnaNeural",
    "👩 Cô giáo Aria (Mỹ - Ấm áp)": "en-US-AriaNeural",
    "👨 Thầy giáo Christopher (Mỹ)": "en-US-ChristopherNeural",
    "🇬🇧 Cô giáo Sonia (Anh - Chuẩn UK)": "en-GB-SoniaNeural"
}
ten_giong = st.sidebar.selectbox("🗣️ Chọn người đọc:", list(ds_giong_doc.keys()))
ma_giong = ds_giong_doc[ten_giong]
df_loc = df if chu_de_chon == "Tất cả" else df[df["Chu_de"] == chu_de_chon]
df_loc = df_loc.reset_index(drop=True)

tab1, tab2, tab3,tab4,tab5 = st.tabs(["🃏 1. Học Thẻ Từ", "🎧 2. Nghe & Chọn Hình", "🧩 3. Ghép Chữ Vui", "🎤 4. Bé Tập Nói","♟️ Cờ vua giải trí"])

# --- TAB 1: FLASHCARD NGHE ĐỌC ---
with tab1:
    if len(df_loc) > 0:
        idx = st.session_state.card_idx % len(df_loc)
        row = df_loc.iloc[idx]

        st.markdown(f"<div class='emoji-box'>{row['Bieu_tuong']}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='big-word'>{row['Tieng_Anh']}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='meaning-text'>({row['Tieng_Viet']})</div>", unsafe_allow_html=True)
        st.info(f"💬 Câu mẫu: **{row['Cau_mau']}**")

        c1, c2 = st.columns(2)
        with c1:
            st.write("🔊 **Nghe từ vựng:**")
            st.audio(tao_am_thanh(row["Tieng_Anh"]), format="audio/mp3")
        with c2:
            st.write("🐢 **Nghe đọc chậm:**")
            st.audio(tao_am_thanh(row["Tieng_Anh"], cham=True), format="audio/mp3")

        st.write("🗣️ **Nghe cả câu:**")
        st.audio(tao_am_thanh(row["Cau_mau"]), format="audio/mp3")

        nav1, nav2, nav3 = st.columns([1, 1, 1])
        with nav1:
            if st.button("⬅️ Từ trước", use_container_width=True):
                st.session_state.card_idx = (idx - 1) % len(df_loc)
                st.rerun()
with tab2:
    st.subheader("Nghe âm thanh và chọn hình đúng nhé!")

    def tao_cau_hoi_nghe():
        muc_tieu = df_loc.sample(1).iloc[0]
        sai = df[df["Tieng_Anh"] != muc_tieu["Tieng_Anh"]].sample(min(2, len(df) - 1))
        lua_chon = pd.concat([pd.DataFrame([muc_tieu]), sai]).sample(frac=1).to_dict("records")
        st.session_state.quiz_word = muc_tieu.to_dict()
        st.session_state.quiz_options = lua_chon

    if st.session_state.quiz_word is None or st.button("🔄 Đổi câu hỏi khác"):
        tao_cau_hoi_nghe()

qw = st.session_state.quiz_word
if qw:
        st.audio(tao_am_thanh(qw["Tieng_Anh"], giong=ma_giong), format="audio/mp3")
cols = st.columns(len(st.session_state.quiz_options))
for i, opt in enumerate(st.session_state.quiz_options):
        with cols[i]:
            if st.button(f"{opt['Bieu_tuong']}\n\n{opt['Tieng_Viet']}", key=f"opt_{i}", use_container_width=True):
                if opt["Tieng_Anh"] == qw["Tieng_Anh"]:
                    st.success(f"🎉 Chính xác! Đó là **{qw['Tieng_Anh']}** (+1 ⭐)")
                    st.session_state.stars += 1
                    st.balloons()
                    tao_cau_hoi_nghe()
                    st.rerun()
                else:
                    st.error("😅 Chưa đúng rồi, bé nghe lại và thử lại nhé!")

# --- TAB 3: GHÉP CHỮ CÁI ĐƠN GIẢN ---
with tab3:
    st.subheader("Nhìn hình và ghép đúng từ tiếng Anh!")

    if st.session_state.spell_word is None or st.button("🎲 Từ mới để ghép"):
        st.session_state.spell_word = df_loc.sample(1).iloc[0].to_dict()

    sw = st.session_state.spell_word
    tu_chuan = sw["Tieng_Anh"].strip().upper()
    chu_xao_tron = list(tu_chuan)
    random.shuffle(chu_xao_tron)

    st.markdown(f"<div class='emoji-box'>{sw['Bieu_tuong']}</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='meaning-text'>Nghĩa là: {sw['Tieng_Viet']}</div>", unsafe_allow_html=True)
    st.write(f"💡 Gợi ý các chữ cái: **{' - '.join(chu_xao_tron)}**")

    if st.button("🔊 Nghe gợi ý phát âm"):
       st.audio(tao_am_thanh(qw["Tieng_Anh"], giong=ma_giong), format="audio/mp3")

    dap_an_be = st.text_input("Gõ từ tiếng Anh vào đây:", key="input_spell").strip().upper()
    if st.button("✅ Kiểm tra đáp án"):
        if dap_an_be == tu_chuan:
            st.success(f"🏆 Tuyệt vời! Từ đúng là **{sw['Tieng_Anh']}** (+2 ⭐)")
            st.session_state.stars += 2
            st.balloons()
            st.session_state.spell_word = None
            st.rerun()
        else:
            st.warning("Gần đúng rồi! Bé nhìn lại gợi ý chữ cái ở trên nhé.")
# --- TAB 4: LUYỆN NÓI QUA MICRO ---
with tab4:
    st.subheader("Nghe mẫu và bấm micro để đọc theo nhé!")

    if "speak_idx" not in st.session_state:
        st.session_state.speak_idx = 0

    if len(df_loc) > 0:
        s_idx = st.session_state.speak_idx % len(df_loc)
        s_row = df_loc.iloc[s_idx]

        st.markdown(f"<div class='emoji-box'>{s_row['Bieu_tuong']}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='big-word'>{s_row['Tieng_Anh']}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='meaning-text'>({s_row['Tieng_Viet']})</div>", unsafe_allow_html=True)

        st.write("🔊 **Nghe giọng mẫu trước:**")
        st.audio(tao_am_thanh(s_row["Tieng_Anh"]), format="audio/mp3")

        # Nút thu âm tích hợp sẵn của Streamlit
        audio_be_doc = st.audio_input("🎤 Bấm vào biểu tượng micro để đọc từ trên:")

        if audio_be_doc is not None:
            recognizer = sr.Recognizer()
            try:
                with sr.AudioFile(audio_be_doc) as source:
                    audio_data = recognizer.record(source)
                    van_ban_nghe_duoc = recognizer.recognize_google(audio_data, language="en-US")

                chuan = s_row["Tieng_Anh"].strip().lower()
                be_noi = van_ban_nghe_duoc.strip().lower()
                diem = int(SequenceMatcher(None, chuan, be_noi).ratio() * 100)

                st.write(f"🗣️ Máy nghe được bé đọc: **{van_ban_nghe_duoc}**")
                st.progress(diem)

                if diem >= 70:
                    st.success(f"🌟 Giỏi quá! Bé đạt **{diem}/100 điểm** (+2 ⭐)")
                    st.session_state.stars += 2
                    st.balloons()
                else:
                    st.warning(f"💪 Bé đạt **{diem}/100 điểm**. Nghe lại mẫu và đọc rõ hơn một chút nhé!")

            except sr.UnknownValueError:
                st.error("😅 Máy chưa nghe rõ tiếng bé, bé ghé sát micro và đọc lại nhé!")
            except Exception:
                st.error("⚠️ Cần kết nối Internet để chấm điểm giọng nói.")

        if st.button("➡️ Chuyển sang từ tiếp theo", use_container_width=True):
            st.session_state.speak_idx = (s_idx + 1) % len(df_loc)
            st.rerun()
with tab5:
    st.subheader("♟️ Đấu Cờ Vua với Máy (Cấp độ Dễ)")
    st.info("💡 **Cách chơi:** Bé bấm vào quân cờ Trắng của mình, các ô đi được sẽ sáng màu xanh, sau đó bấm vào ô muốn đi nhé!")

    chess_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                display: flex;
                flex-direction: column;
                align-items: center;
                background-color: transparent;
                margin: 0;
                padding: 8px;
            }
            #status {
                font-size: 19px;
                font-weight: bold;
                color: #2c3e50;
                margin-bottom: 12px;
                padding: 8px 18px;
                background: #fff3cd;
                border-radius: 12px;
                border: 2px solid #ffeeba;
                text-align: center;
            }
            #board {
                display: grid;
                grid-template-columns: repeat(8, 52px);
                grid-template-rows: repeat(8, 52px);
                border: 5px solid #5d4037;
                border-radius: 8px;
                box-shadow: 0 6px 15px rgba(0,0,0,0.2);
                user-select: none;
            }
            .square {
                width: 52px;
                height: 52px;
                display: flex;
                justify-content: center;
                align-items: center;
                font-size: 36px;
                cursor: pointer;
                position: relative;
            }
            .light { background-color: #f0d9b5; }
            .dark { background-color: #b58863; }
            .selected { background-color: #f6f669 !important; }
            .valid-move::after {
                content: "";
                width: 16px;
                height: 16px;
                background-color: rgba(46, 204, 113, 0.8);
                border-radius: 50%;
                position: absolute;
            }
            .capture-move {
                background-color: rgba(231, 76, 60, 0.7) !important;
            }
            .white-piece {
                color: #ffffff;
                text-shadow: 0 0 3px #000, 0 2px 3px #000;
            }
            .black-piece {
                color: #1a1a1a;
                text-shadow: 0 1px 1px rgba(255,255,255,0.4);
            }
            .controls {
                margin-top: 14px;
                display: flex;
                gap: 12px;
            }
            button {
                font-size: 16px;
                font-weight: bold;
                padding: 10px 20px;
                border: none;
                border-radius: 10px;
                cursor: pointer;
                color: white;
                box-shadow: 0 3px 6px rgba(0,0,0,0.15);
            }
            .btn-reset { background-color: #27ae60; }
            .btn-reset:hover { background-color: #219150; }
            .btn-undo { background-color: #e67e22; }
            .btn-undo:hover { background-color: #d35400; }
        </style>
    </head>
    <body>
        <div id="status">Lượt của bé (Quân Trắng) ⚪</div>
        <div id="board"></div>
        <div class="controls">
            <button class="btn-undo" onclick="undoMove()">↩️ Đi lại</button>
            <button class="btn-reset" onclick="resetGame()">🔄 Ván mới</button>
        </div>

        <script>
            const boardEl = document.getElementById('board');
            const statusEl = document.getElementById('status');

            const symbols = {
                'P': '♙', 'R': '♖', 'N': '♘', 'B': '♗', 'Q': '♕', 'K': '♔',
                'p': '♟', 'r': '♜', 'n': '♞', 'b': '♝', 'q': '♛', 'k': '♚'
            };
            const values = { 'p': 10, 'n': 30, 'b': 30, 'r': 50, 'q': 90, 'k': 900 };

            let board = [];
            let history = [];
            let turn = 'w';
            let selected = null;
            let validMoves = [];
            let gameOver = false;

            function initBoard() {
                board = [
                    ['r','n','b','q','k','b','n','r'],
                    ['p','p','p','p','p','p','p','p'],
                    ['','','','','','','',''],
                    ['','','','','','','',''],
                    ['','','','','','','',''],
                    ['','','','','','','',''],
                    ['P','P','P','P','P','P','P','P'],
                    ['R','N','B','Q','K','B','N','R']
                ];
                history = [];
                turn = 'w';
                selected = null;
                validMoves = [];
                gameOver = false;
                statusEl.textContent = "Lượt của bé (Quân Trắng) ⚪";
                render();
            }

            function isWhite(p) { return p && p === p.toUpperCase(); }
            function isBlack(p) { return p && p === p.toLowerCase(); }
            function inBounds(r, c) { return r >= 0 && r < 8 && c >= 0 && c < 8; }

            function getPseudoMoves(r, c, b) {
                const p = b[r][c];
                if (!p) return [];
                const moves = [];
                const white = isWhite(p);
                const enemy = (target) => target && (white ? isBlack(target) : isWhite(target));
                const friend = (target) => target && (white ? isWhite(target) : isBlack(target));
                const type = p.toLowerCase();

                if (type === 'p') {
                    const dir = white ? -1 : 1;
                    const startRow = white ? 6 : 1;
                    if (inBounds(r + dir, c) && !b[r + dir][c]) {
                        moves.push({ r: r + dir, c: c });
                        if (r === startRow && !b[r + 2 * dir][c]) {
                            moves.push({ r: r + 2 * dir, c: c });
                        }
                    }
                    for (let dc of [-1, 1]) {
                        if (inBounds(r + dir, c + dc) && enemy(b[r + dir][c + dc])) {
                            moves.push({ r: r + dir, c: c + dc, capture: b[r + dir][c + dc] });
                        }
                    }
                } else if (type === 'n') {
                    const jumps = [[-2,-1],[-2,1],[-1,-2],[-1,2],[1,-2],[1,2],[2,-1],[2,1]];
                    for (let [dr, dc] of jumps) {
                        const nr = r + dr, nc = c + dc;
                        if (inBounds(nr, nc) && !friend(b[nr][nc])) {
                            moves.push({ r: nr, c: nc, capture: b[nr][nc] || null });
                        }
                    }
                } else if (type === 'k') {
                    for (let dr = -1; dr <= 1; dr++) {
                        for (let dc = -1; dc <= 1; dc++) {
                            if (dr === 0 && dc === 0) continue;
                            const nr = r + dr, nc = c + dc;
                            if (inBounds(nr, nc) && !friend(b[nr][nc])) {
                                moves.push({ r: nr, c: nc, capture: b[nr][nc] || null });
                            }
                        }
                    }
                } else {
                    const dirs = [];
                    if (type === 'r' || type === 'q') dirs.push([-1,0],[1,0],[0,-1],[0,1]);
                    if (type === 'b' || type === 'q') dirs.push([-1,-1],[-1,1],[1,-1],[1,1]);
                    for (let [dr, dc] of dirs) {
                        let nr = r + dr, nc = c + dc;
                        while (inBounds(nr, nc)) {
                            if (friend(b[nr][nc])) break;
                            moves.push({ r: nr, c: nc, capture: b[nr][nc] || null });
                            if (enemy(b[nr][nc])) break;
                            nr += dr;
                            nc += dc;
                        }
                    }
                }
                return moves;
            }

            function render() {
                boardEl.innerHTML = '';
                for (let r = 0; r < 8; r++) {
                    for (let c = 0; c < 8; c++) {
                        const sq = document.createElement('div');
                        sq.className = 'square ' + ((r + c) % 2 === 0 ? 'light' : 'dark');
                        if (selected && selected.r === r && selected.c === c) {
                            sq.classList.add('selected');
                        }
                        const m = validMoves.find(mv => mv.r === r && mv.c === c);
                        if (m) {
                            sq.classList.add(m.capture ? 'capture-move' : 'valid-move');
                        }
                        const p = board[r][c];
                        if (p) {
                            const span = document.createElement('span');
                            span.textContent = symbols[p];
                            span.className = isWhite(p) ? 'white-piece' : 'black-piece';
                            sq.appendChild(span);
                        }
                        sq.onclick = () => handleClick(r, c);
                        boardEl.appendChild(sq);
                    }
                }
            }

            function executeMove(fromR, fromC, toR, toC) {
                history.push(board.map(row => [...row]));
                let piece = board[fromR][fromC];
                const captured = board[toR][toC];

                // Phong Hậu tự động khi Tốt đi tới cuối bàn cờ
                if (piece === 'P' && toR === 0) piece = 'Q';
                if (piece === 'p' && toR === 7) piece = 'q';

                board[toR][toC] = piece;
                board[fromR][fromC] = '';

                if (captured === 'k') {
                    gameOver = true;
                    statusEl.textContent = "🎉 HOAN HÔ! Bé đã bắt được Vua và thắng Máy rồi! 🏆";
                } else if (captured === 'K') {
                    gameOver = true;

