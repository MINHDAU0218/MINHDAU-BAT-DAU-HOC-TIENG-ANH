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
    /* Đổi màu nền chính của toàn bộ app */
    .stApp {
        background: linear-gradient(135deg, #fdfbfb 0%, #ebedee 100%);
        /* Hoặc thử các màu pastel vui nhộn khác bên dưới bằng cách bỏ dấu # ở đầu dòng: */
        /* background: linear-gradient(120deg, #a1c4fd 0%, #c2e9fb 100%); */ /* Xanh da trời dịu */
        /* background: linear-gradient(120deg, #f6d365 0%, #fda085 100%); */ /* Cam vàng ấm áp */
        /* background: linear-gradient(120deg, #d4fc79 0%, #96e6a1 100%); */ /* Xanh lá tươi mát */
    }
    /* Làm thanh menu trên cùng trong suốt cho đồng bộ */
    header[data-testid="stHeader"] {
        background: rgba(0,0,0,0);
    }
    </style>
""", unsafe_allow_html=True)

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

tab1, tab2, tab3,tab4,tab5,tab6 = st.tabs(["🃏 1. Học Thẻ Từ", "🎧 2. Nghe & Chọn Hình", "🧩 3. Ghép Chữ Vui", "🎤 4. Bé Tập Nói","♟️ Cờ vua giải trí","🎯 Đuổi hình bắt chữ"])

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
    st.subheader("♟️ Đấu Cờ Vua 3D với Máy")

    SAO_CAN_DAT = 8
    sao_hien_tai = st.session_state.get("stars", 0)

    if sao_hien_tai < SAO_CAN_DAT:
        st.warning(f"🔒 **Trò chơi đang khóa!** Bé cần đạt **{SAO_CAN_DAT} ⭐** để mở khóa bàn cờ vua 3D.")
        st.progress(min(sao_hien_tai / SAO_CAN_DAT, 1.0))
        st.info(f"👉 Hiện tại bé đang có **{sao_hien_tai}/{SAO_CAN_DAT} ⭐**. Hãy quay lại các tab học tiếng Anh làm bài tập để kiếm thêm **{SAO_CAN_DAT - sao_hien_tai} ⭐** nữa nhé!")
    else:
        st.success(f"🎉 Chúc mừng bé đã đạt **{sao_hien_tai} ⭐** và mở khóa thành công Cờ Vua 3D!")
        cap_do = st.selectbox(
            "🎯 Chọn cấp độ thử thách cho bé:",
            ["🟢 Dễ (Làm quen)", "🟡 Trung bình (Biết ăn quân)", "🔴 Khó (Tính trước 2 nước)"],
            index=0
        )
        level_code = "easy" if "Dễ" in cap_do else ("medium" if "Trung bình" in cap_do else "hard")
        st.info("💡 **Cách chơi:** Bé cầm quân **Trắng** đi trước. Bấm vào quân cờ 3D, ô đi được sẽ sáng xanh, rồi bấm vào ô muốn đi!")

        part1 = '''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
        body { font-family: sans-serif; display: flex; flex-direction: column; align-items: center; margin: 0; padding: 6px; overflow: hidden; }
        #status { font-size: 17px; font-weight: bold; color: #2c3e50; margin-bottom: 6px; padding: 7px 16px; background: #fff3cd; border-radius: 10px; border: 2px solid #ffeeba; z-index: 10; }
        .scene { width: 420px; height: 390px; perspective: 750px; display: flex; justify-content: center; align-items: center; }
        #board { display: grid; grid-template-columns: repeat(8, 48px); grid-template-rows: repeat(8, 48px); border: 10px solid #4e342e; border-radius: 10px; background: #3e2723; transform: rotateX(38deg); transform-style: preserve-3d; box-shadow: 0 22px 0 #3e2723, 0 30px 35px rgba(0,0,0,0.45); transition: transform 0.5s ease; user-select: none; }
        #board.flat { transform: rotateX(0deg); box-shadow: 0 6px 15px rgba(0,0,0,0.25); }
        .sq { width: 48px; height: 48px; display: flex; justify-content: center; align-items: center; cursor: pointer; position: relative; transform-style: preserve-3d; }
        .light { background: linear-gradient(145deg, #f5e6cc, #e6ccb2); }
        .dark { background: linear-gradient(145deg, #b08968, #8c6239); }
        .sel { background: #ffe066 !important; }
        .dot::after { content: ""; width: 16px; height: 16px; background: radial-gradient(circle, #2ecc71, #27ae60); border-radius: 50%; position: absolute; box-shadow: 0 3px 6px rgba(0,0,0,0.4); }
        .cap { background: radial-gradient(circle, #ff7675, #d63031) !important; }
        .piece { font-size: 38px; line-height: 1; transform: rotateX(-32deg) translateY(-6px); transition: transform 0.25s ease; pointer-events: none; }
        #board.flat .piece { transform: rotateX(0deg) translateY(0); }
        .sq:hover .piece { transform: rotateX(-32deg) translateY(-12px) scale(1.1); }
        .w { color: #ffffff; text-shadow: 0 2px 0 #bdc3c7, 0 4px 0 #7f8c8d, 0 7px 8px rgba(0,0,0,0.65); }
        .b { color: #2c3e50; text-shadow: 0 2px 0 #1a252f, 0 4px 0 #000000, 0 7px 8px rgba(0,0,0,0.75); }
        .btns { margin-top: 8px; display: flex; gap: 10px; z-index: 10; }
        button { font-size: 14px; font-weight: bold; padding: 8px 15px; border: none; border-radius: 8px; cursor: pointer; color: #fff; box-shadow: 0 3px 6px rgba(0,0,0,0.2); }
        .undo { background: #e67e22; } .reset { background: #27ae60; } .view { background: #2980b9; }
        </style></head><body>
        <div id="status">Lượt của bé (Quân Trắng) ⚪</div>
        <div class="scene"><div id="board"></div></div>
        <div class="btns">
            <button class="undo" onclick="undo()">↩️ Đi lại</button>
            <button class="view" onclick="toggle3D()">🎥 Đổi góc 3D / 2D</button>
            <button class="reset" onclick="init()">🔄 Ván mới</button>
        </div>
        <script>'''
        part2 = '''
        const LEVEL = "__LEVEL__";
        const sym = {P:'♙',R:'♖',N:'♘',B:'♗',Q:'♕',K:'♔',p:'♟',r:'♜',n:'♞',b:'♝',q:'♛',k:'♚'};
        const val = {p:10,n:30,b:30,r:50,q:90,k:900};
        let bd = [], hist = [], turn = 'w', sel = null, moves = [], over = false;
        function toggle3D() { document.getElementById('board').classList.toggle('flat'); }
        function init() {
            bd = ['rnbqkbnr'.split(''),'pppppppp'.split(''),'........'.split(''),'........'.split(''),'........'.split(''),'........'.split(''),'PPPPPPPP'.split(''),'RNBQKBNR'.split('')];
            hist = []; turn = 'w'; sel = null; moves = []; over = false;
            document.getElementById('status').textContent = "Lượt của bé (Quân Trắng) ⚪"; draw();
        }
        const isW = p => p !== '.' && p === p.toUpperCase(), isB = p => p !== '.' && p === p.toLowerCase(), ok = (r, c) => r >= 0 && r < 8 && c >= 0 && c < 8;
        function getMovesB(b, r, c) {
            const p = b[r][c]; if (p === '.') return [];
            const res = [], w = isW(p), t = p.toLowerCase(), en = x => x !== '.' && (w ? isB(x) : isW(x)), fr = x => x !== '.' && (w ? isW(x) : isB(x));
            if (t === 'p') {
                const d = w ? -1 : 1, sr = w ? 6 : 1;
                if (ok(r+d, c) && b[r+d][c] === '.') { res.push({r:r+d, c:c}); if (r === sr && b[r+2*d][c] === '.') res.push({r:r+2*d, c:c}); }
                [-1, 1].forEach(dc => { if (ok(r+d, c+dc) && en(b[r+d][c+dc])) res.push({r:r+d, c:c+dc, cap:b[r+d][c+dc]}); });
            } else if (t === 'n') {
                [[-2,-1],[-2,1],[-1,-2],[-1,2],[1,-2],[1,2],[2,-1],[2,1]].forEach(([dr,dc]) => { if (ok(r+dr, c+dc) && !fr(b[r+dr][c+dc])) res.push({r:r+dr, c:c+dc, cap:b[r+dr][c+dc] !== '.' ? b[r+dr][c+dc] : null}); });
            } else if (t === 'k') {
                for (let dr=-1; dr<=1; dr++) for (let dc=-1; dc<=1; dc++) if ((dr||dc) && ok(r+dr, c+dc) && !fr(b[r+dr][c+dc])) res.push({r:r+dr, c:c+dc, cap:b[r+dr][c+dc] !== '.' ? b[r+dr][c+dc] : null});
            } else {
                const dirs = [];
                if (t==='r'||t==='q') dirs.push([-1,0],[1,0],[0,-1],[0,1]);
                if (t==='b'||t==='q') dirs.push([-1,-1],[-1,1],[1,-1],[1,1]);
                dirs.forEach(([dr,dc]) => {
                    let nr = r+dr, nc = c+dc;
                    while (ok(nr, nc)) { if (fr(b[nr][nc])) break; res.push({r:nr, c:nc, cap:b[nr][nc] !== '.' ? b[nr][nc] : null}); if (en(b[nr][nc])) break; nr += dr; nc += dc; }
                });
            }
            return res;
        }
        function evalB(b) { let s = 0; for (let r=0; r<8; r++) for (let c=0; c<8; c++) if (b[r][c] !== '.') s += isB(b[r][c]) ? val[b[r][c].toLowerCase()] : -val[b[r][c].toLowerCase()]; return s; }
        function simB(b, m) { const nb = b.map(r => [...r]); let p = nb[m.fr][m.fc]; if (p === 'P' && m.tr === 0) p = 'Q'; if (p === 'p' && m.tr === 7) p = 'q'; nb[m.tr][m.tc] = p; nb[m.fr][m.fc] = '.'; return nb; }
        function allMovesB(b, blk) { const all = []; for (let r=0; r<8; r++) for (let c=0; c<8; c++) if (blk ? isB(b[r][c]) : isW(b[r][c])) getMovesB(b, r, c).forEach(m => all.push({fr:r, fc:c, tr:m.r, tc:m.c, cap:m.cap})); return all; }
        function draw() {
            const el = document.getElementById('board'); el.innerHTML = '';
            for (let r=0; r<8; r++) for (let c=0; c<8; c++) {
                const d = document.createElement('div'); d.className = 'sq ' + ((r+c)%2===0 ? 'light' : 'dark');
                if (sel && sel.r===r && sel.c===c) d.classList.add('sel');
                const m = moves.find(x => x.r===r && x.c===c); if (m) d.classList.add(m.cap ? 'cap' : 'dot');
                const p = bd[r][c]; if (p !== '.') { const s = document.createElement('div'); s.textContent = sym[p]; s.className = 'piece ' + (isW(p) ? 'w' : 'b'); d.appendChild(s); }
                d.onclick = () => clickSq(r, c); el.appendChild(d);
            }
        }
        function step(fr, fc, tr, tc) {
            hist.push(bd.map(r => [...r])); let p = bd[fr][fc]; const cap = bd[tr][tc];
            if (p === 'P' && tr === 0) p = 'Q'; if (p === 'p' && tr === 7) p = 'q';
            bd[tr][tc] = p; bd[fr][fc] = '.';
            if (cap === 'k') { over = true; document.getElementById('status').textContent = "🎉 HOAN HÔ! Bé đã thắng Máy rồi! 🏆"; }
            if (cap === 'K') { over = true; document.getElementById('status').textContent = "😅 Máy bắt mất Vua rồi! Bấm Ván mới nhé!"; }
        }
        function clickSq(r, c) {
            if (over || turn !== 'w') return;
            const m = moves.find(x => x.r===r && x.c===c);
            if (m) { step(sel.r, sel.c, r, c); sel = null; moves = []; draw(); if (!over) { turn = 'b'; document.getElementById('status').textContent = "🤖 Máy đang suy nghĩ..."; setTimeout(ai, 350); } return; }
            if (isW(bd[r][c])) { sel = {r, c}; moves = getMovesB(bd, r, c); } else { sel = null; moves = []; } draw();
        }
        function ai() {
            if (over) return; const all = allMovesB(bd, true); if (!all.length) { over = true; document.getElementById('status').textContent = "🎉 Bé thắng rồi!"; return; }
            let ch = all[Math.floor(Math.random() * all.length)];
            if (LEVEL === "easy") { const caps = all.filter(x => x.cap); if (caps.length && Math.random() < 0.35) ch = caps.sort((a,b) => val[b.cap.toLowerCase()] - val[a.cap.toLowerCase()])[0]; }
            else if (LEVEL === "medium") { let best = -99999; all.sort(() => Math.random() - 0.5); for (let m of all) { const sc = evalB(simB(bd, m)); if (sc > best) { best = sc; ch = m; } } }
            else { let best = -99999; all.sort(() => Math.random() - 0.5); for (let m of all) { const nb = simB(bd, m), wm = allMovesB(nb, false); let worst = 99999; for (let w of wm) { const sc = evalB(simB(nb, w)); if (sc < worst) worst = sc; } if (worst > best) { best = worst; ch = m; } } }
            step(ch.fr, ch.fc, ch.tr, ch.tc); if (!over) { turn = 'w'; document.getElementById('status').textContent = "Lượt của bé (Quân Trắng) ⚪"; } draw();
        }
        function undo() { if (turn === 'w' && hist.length >= 2) { hist.pop(); bd = hist.pop(); sel = null; moves = []; over = false; document.getElementById('status').textContent = "Lượt của bé (Quân Trắng) ⚪"; draw(); } }
        init();
        </script></body></html>'''

        chess_html = part1 + part2.replace("__LEVEL__", level_code)
        components.html(chess_html, height=520)
with tab6:
    st.markdown("### 🎯 Đuổi Hình Bắt Chữ Tiếng Anh")
    st.caption("Bé hãy nhìn hình ghép lại thành từ tiếng Anh đúng để nhận **+1 sao** nhé!")

    # Danh sách câu đố tiếng Anh cho bé
    dhbc_puzzles = [
        {"emojis": "☀️ + 🌸", "answer": "SUNFLOWER", "meaning": "Hoa hướng dương", "hint": "Loài hoa màu vàng luôn hướng về mặt trời"},
        {"emojis": "🧈 + 🪰", "answer": "BUTTERFLY", "meaning": "Con bướm", "hint": "Con vật có đôi cánh sặc sỡ biết bay"},
        {"emojis": "🌧️ + 🎀", "answer": "RAINBOW", "meaning": "Cầu vồng", "hint": "Xuất hiện trên trời sau cơn mưa với 7 màu"},
        {"emojis": "🔥 + 🐕", "answer": "HOTDOG", "meaning": "Bánh mì xúc xích", "hint": "Món ăn nhanh rất ngon có xúc xích ở giữa"},
        {"emojis": "❄️ + 👨", "answer": "SNOWMAN", "meaning": "Người tuyết", "hint": "Nhân vật được đắp bằng tuyết vào mùa đông"},
        {"emojis": "⭐ + 🐟", "answer": "STARFISH", "meaning": "Con sao biển", "hint": "Sinh vật sống dưới biển có hình ngôi sao 5 cánh"},
        {"emojis": "🌙 + 💡", "answer": "MOONLIGHT", "meaning": "Ánh trăng", "hint": "Ánh sáng dịu nhẹ từ mặt trăng vào ban đêm"},
        {"emojis": "🏀 + 🥅", "answer": "BASKETBALL", "meaning": "Bóng rổ", "hint": "Môn thể thao ném quả bóng cam vào rổ"},
        {"emojis": "🐝 + 🏠", "answer": "BEEHIVE", "meaning": "Tổ ong", "hint": "Ngôi nhà nơi những chú ong làm mật ngọt"},
        {"emojis": "🍉 + 💧", "answer": "WATERMELON", "meaning": "Quả dưa hấu", "hint": "Quả vỏ xanh ruột đỏ mọng nước mùa hè"},
        {"emojis": "🦷 + 🖌️", "answer": "TOOTHBRUSH", "meaning": "Bàn chải đánh răng", "hint": "Đồ vật bé dùng đánh răng mỗi sáng và tối"},
        {"emojis": "컵 (CỐC) + 🎂", "answer": "CUPCAKE", "meaning": "Bánh kem nhỏ", "hint": "Chiếc bánh ngọt xinh xắn đựng trong cốc giấy"}
    ]

    # Khởi tạo trạng thái riêng cho tab6
    if "stars" not in st.session_state:
        st.session_state.stars = 0
    if "t6_idx" not in st.session_state:
        st.session_state.t6_idx = 0
    if "t6_picked" not in st.session_state:
        st.session_state.t6_picked = []  # Lưu danh sách vị trí nút chữ cái đã bấm
    if "t6_solved" not in st.session_state:
        st.session_state.t6_solved = False

    # Lấy câu hỏi hiện tại
    q_data = dhbc_puzzles[st.session_state.t6_idx % len(dhbc_puzzles)]
    target_word = q_data["answer"]

    # Tạo danh sách chữ cái xáo trộn cố định cho câu hiện tại
    rng = random.Random(st.session_state.t6_idx + 100)
    shuffled_chars = list(target_word)
    rng.shuffle(shuffled_chars)

    # Hiển thị khung hình ảnh Emoji
    st.markdown(
        f"""
        <div style="
            background-color: rgba(255, 250, 230, 0.95);
            border: 3px solid #FFA726;
            border-radius: 18px;
            padding: 20px;
            text-align: center;
            margin-bottom: 15px;
        ">
            <div style="font-size: 68px; letter-spacing: 8px;">{q_data['emojis']}</div>
            <div style="font-size: 17px; color: #444; margin-top: 10px;">
                💡 <b>Gợi ý:</b> {q_data['hint']} ({len(target_word)} chữ cái)
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Hiển thị các ô chữ đáp án bé đang ghép
    current_word = "".join([shuffled_chars[i] for i in st.session_state.t6_picked])
    display_boxes = []
    for i in range(len(target_word)):
        if i < len(current_word):
            display_boxes.append(f"<span style='display:inline-block; width:38px; height:42px; line-height:42px; margin:3px; background:#4CAF50; color:white; font-weight:bold; font-size:22px; border-radius:8px;'>{current_word[i]}</span>")
        else:
            display_boxes.append("<span style='display:inline-block; width:38px; height:42px; line-height:42px; margin:3px; background:#EEEEEE; color:#999; font-weight:bold; font-size:22px; border-radius:8px; border:1px dashed #999;'>_</span>")

    st.markdown(f"<div style='text-align:center; margin: 15px 0;'>{''.join(display_boxes)}</div>", unsafe_allow_html=True)

    # Bàn phím các chữ cái để bé bấm chọn
    if not st.session_state.t6_solved:
        cols = st.columns(len(shuffled_chars))
        for idx, char in enumerate(shuffled_chars):
            with cols[idx]:
                is_used = idx in st.session_state.t6_picked
                if st.button(
                    char,
                    key=f"t6_btn_{st.session_state.t6_idx}_{idx}",
                    disabled=is_used,
                    use_container_width=True
                ):
                    st.session_state.t6_picked.append(idx)
                    st.rerun()

        # Hàng nút Xóa bớt chữ / Làm lại từ đầu / Bỏ qua câu
        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("⬅️ Xóa 1 chữ", key="t6_backspace", use_container_width=True, disabled=len(st.session_state.t6_picked) == 0):
                st.session_state.t6_picked.pop()
                st.rerun()
        with c2:
            if st.button("🔄 Xếp lại từ đầu", key="t6_reset", use_container_width=True, disabled=len(st.session_state.t6_picked) == 0):
                st.session_state.t6_picked = []
                st.rerun()
        with c3:
            if st.button("⏭️ Đổi câu khác", key="t6_skip", use_container_width=True):
                st.session_state.t6_idx += 1
                st.session_state.t6_picked = []
                st.session_state.t6_solved = False
                st.rerun()

    # Kiểm tra tự động ngay khi bé bấm đủ số lượng chữ cái
    if len(current_word) == len(target_word):
        if current_word == target_word:
            if not st.session_state.t6_solved:
                st.session_state.stars += 1
                st.session_state.t6_solved = True
                st.balloons()
            st.success(f"🎉 GIỎI QUÁ! Đáp án là **{target_word}** ({q_data['meaning']}) — Bé nhận được **+1 sao** (Tổng: ⭐ {st.session_state.stars})")
            
            # Gọi hàm phát âm có sẵn trong app.py của bạn (nếu hàm tên khác bạn đổi tên ở đây)
            try:
                speak_text(target_word) 
            except NameError:
                pass

            if st.button("➡️ Câu tiếp theo", key="t6_next", type="primary", use_container_width=True):
                st.session_state.t6_idx += 1
                st.session_state.t6_picked = []
                st.session_state.t6_solved = False
                st.rerun()
        else:
            st.error("❌ Chưa đúng rồi! Bé bấm **Xóa 1 chữ** hoặc **Xếp lại từ đầu** để thử lại nhé.")

