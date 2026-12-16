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
    st.subheader("🏮 Đấu Cờ Tướng với Máy")

    SAO_CAN_DAT = 8
    sao_hien_tai = st.session_state.get("stars", 0)

    if sao_hien_tai < SAO_CAN_DAT:
        st.warning(f"🔒 **Trò chơi đang khóa!** Bé cần đạt **{SAO_CAN_DAT} ⭐** để mở khóa bàn cờ tướng.")
        st.progress(min(sao_hien_tai / SAO_CAN_DAT, 1.0))
        st.info(f"👉 Hiện tại bé đang có **{sao_hien_tai}/{SAO_CAN_DAT} ⭐**. Hãy quay lại các tab học tiếng Anh làm bài tập để kiếm thêm **{SAO_CAN_DAT - sao_hien_tai} ⭐** nữa nhé!")
    else:
        st.success(f"🎉 Chúc mừng bé đã đạt **{sao_hien_tai} ⭐** và mở khóa thành công trò chơi Cờ Tướng!")
        cap_do = st.selectbox(
            "🎯 Chọn cấp độ thử thách cho bé:",
            ["🟢 Dễ (Làm quen)", "🟡 Trung bình (Biết ăn quân)", "🔴 Khó (Tính trước 2 nước)"],
            index=0
        )
        level_code = "easy" if "Dễ" in cap_do else ("medium" if "Trung bình" in cap_do else "hard")
        st.info("💡 **Cách chơi:** Bé cầm quân **Đỏ** đi trước. Bấm vào quân cờ, các điểm đi được sẽ hiện chấm xanh!")

        part1 = '''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
        body { font-family: sans-serif; display: flex; flex-direction: column; align-items: center; margin: 0; padding: 6px; }
        #status { font-size: 17px; font-weight: bold; color: #2c3e50; margin-bottom: 10px; padding: 8px 16px; background: #fff3cd; border-radius: 10px; border: 2px solid #ffeeba; }
        #wrap { position: relative; width: 414px; height: 460px; background: #f3c677; border: 4px solid #6d4c41; border-radius: 8px; user-select: none; }
        svg { position: absolute; top: 0; left: 0; width: 414px; height: 460px; pointer-events: none; }
        #grid { position: absolute; top: 0; left: 0; display: grid; grid-template-columns: repeat(9, 46px); grid-template-rows: repeat(10, 46px); }
        .cell { width: 46px; height: 46px; display: flex; justify-content: center; align-items: center; cursor: pointer; position: relative; }
        .piece { width: 38px; height: 38px; border-radius: 50%; background: #fff8e7; display: flex; justify-content: center; align-items: center; font-size: 21px; font-weight: bold; box-shadow: 0 2px 4px rgba(0,0,0,0.35); border: 2px solid; }
        .red { color: #c0392b; border-color: #c0392b; } .blk { color: #1a1a1a; border-color: #1a1a1a; }
        .sel .piece { background: #fff176; transform: scale(1.1); }
        .dot::after { content: ""; width: 14px; height: 14px; background: rgba(39,174,96,0.85); border-radius: 50%; position: absolute; }
        .cap .piece { background: #ffcdd2; box-shadow: 0 0 8px #e53935; }
        .btns { margin-top: 12px; display: flex; gap: 10px; }
        button { font-size: 15px; font-weight: bold; padding: 9px 18px; border: none; border-radius: 8px; cursor: pointer; color: #fff; }
        .undo { background: #e67e22; } .reset { background: #27ae60; }
        </style></head><body>
        <div id="status">Lượt của bé (Quân Đỏ) 🔴</div>
        <div id="wrap"><svg id="lines"></svg><div id="grid"></div></div>
        <div class="btns"><button class="undo" onclick="undo()">↩️ Đi lại</button><button class="reset" onclick="init()">🔄 Ván mới</button></div>
        <script>'''
        part2 = '''
        const LEVEL = "__LEVEL__";
        const names = {R:'俥',N:'傌',B:'相',A:'仕',K:'帥',C:'炮',P:'兵',r:'車',n:'馬',b:'象',a:'士',k:'將',c:'砲',p:'卒'};
        const val = {p:10,a:20,b:20,n:45,c:50,r:90,k:9000};
        let bd = [], hist = [], turn = 'r', sel = null, moves = [], over = false;
        function drawLines() {
            let s = '';
            for (let r=0; r<10; r++) s += `<line x1="23" y1="${23+r*46}" x2="391" y2="${23+r*46}" stroke="#5d4037" stroke-width="1.5"/>`;
            for (let c=0; c<9; c++) {
                if (c===0 || c===8) s += `<line x1="${23+c*46}" y1="23" x2="${23+c*46}" y2="437" stroke="#5d4037" stroke-width="1.5"/>`;
                else { s += `<line x1="${23+c*46}" y1="23" x2="${23+c*46}" y2="207" stroke="#5d4037" stroke-width="1.5"/><line x1="${23+c*46}" y1="253" x2="${23+c*46}" y2="437" stroke="#5d4037" stroke-width="1.5"/>`; }
            }
            s += `<line x1="161" y1="23" x2="253" y2="115" stroke="#5d4037" stroke-width="1.5"/><line x1="253" y1="23" x2="161" y2="115" stroke="#5d4037" stroke-width="1.5"/><line x1="161" y1="345" x2="253" y2="437" stroke="#5d4037" stroke-width="1.5"/><line x1="253" y1="345" x2="161" y2="437" stroke="#5d4037" stroke-width="1.5"/><text x="115" y="236" font-size="18" fill="#6d4c41" font-weight="bold">SỞ HÀ</text><text x="245" y="236" font-size="18" fill="#6d4c41" font-weight="bold">HÁN GIỚI</text>`;
            document.getElementById('lines').innerHTML = s;
        }
        function init() {
            bd = ['rnbakabnr'.split(''),'.........'.split(''),'.c.....c.'.split(''),'p.p.p.p.p'.split(''),'.........'.split(''),'.........'.split(''),'P.P.P.P.P'.split(''),'.C.....C.'.split(''),'.........'.split(''),'RNBAKABNR'.split('')];
            hist = []; turn = 'r'; sel = null; moves = []; over = false;
            document.getElementById('status').textContent = "Lượt của bé (Quân Đỏ) 🔴"; draw();
        }
        const isR = p => p !== '.' && p === p.toUpperCase(), isB = p => p !== '.' && p === p.toLowerCase(), ok = (r, c) => r >= 0 && r < 10 && c >= 0 && c < 9;
        function getMovesB(b, r, c) {
            const p = b[r][c]; if (p === '.') return [];
            const res = [], red = isR(p), t = p.toLowerCase(), en = x => x !== '.' && (red ? isB(x) : isR(x)), fr = x => x !== '.' && (red ? isR(x) : isB(x));
            const add = (nr, nc) => { if (ok(nr, nc) && !fr(b[nr][nc])) res.push({r:nr, c:nc, cap:b[nr][nc]!=='.'?b[nr][nc]:null}); };
            if (t === 'r' || t === 'c') {
                [[-1,0],[1,0],[0,-1],[0,1]].forEach(([dr,dc]) => {
                    let nr = r+dr, nc = c+dc, jumped = false;
                    while (ok(nr, nc)) {
                        if (b[nr][nc] === '.') { if (!jumped) res.push({r:nr, c:nc, cap:null}); }
                        else if (t === 'r') { if (en(b[nr][nc])) res.push({r:nr, c:nc, cap:b[nr][nc]}); break; }
                        else { if (!jumped) jumped = true; else { if (en(b[nr][nc])) res.push({r:nr, c:nc, cap:b[nr][nc]}); break; } }
                        nr += dr; nc += dc;
                    }
                });
            } else if (t === 'n') { [[-2,-1,-1,0],[-2,1,-1,0],[2,-1,1,0],[2,1,1,0],[-1,-2,0,-1],[1,-2,0,-1],[-1,2,0,1],[1,2,0,1]].forEach(([dr,dc,lr,lc]) => { if (ok(r+dr, c+dc) && b[r+lr][c+lc] === '.') add(r+dr, c+dc); }); }
            else if (t === 'b') { [[-2,-2,-1,-1],[-2,2,-1,1],[2,-2,1,-1],[2,2,1,1]].forEach(([dr,dc,er,ec]) => { const nr = r+dr, nc = c+dc; if (ok(nr, nc) && (red ? nr >= 5 : nr <= 4) && b[r+er][c+ec] === '.') add(nr, nc); }); }
            else if (t === 'a') { [[-1,-1],[-1,1],[1,-1],[1,1]].forEach(([dr,dc]) => { const nr = r+dr, nc = c+dc; if (nc>=3 && nc<=5 && (red ? (nr>=7 && nr<=9) : (nr>=0 && nr<=2))) add(nr, nc); }); }
            else if (t === 'k') { [[-1,0],[1,0],[0,-1],[0,1]].forEach(([dr,dc]) => { const nr = r+dr, nc = c+dc; if (nc>=3 && nc<=5 && (red ? (nr>=7 && nr<=9) : (nr>=0 && nr<=2))) add(nr, nc); }); }
            else if (t === 'p') { const d = red ? -1 : 1; add(r+d, c); if (red ? r <= 4 : r >= 5) { add(r, c-1); add(r, c+1); } }
            return res;
        }
        function evalB(b) { let s = 0; for (let r=0; r<10; r++) for (let c=0; c<9; c++) if (b[r][c] !== '.') s += isB(b[r][c]) ? val[b[r][c].toLowerCase()] : -val[b[r][c].toLowerCase()]; return s; }
        function simB(b, m) { const nb = b.map(r => [...r]); nb[m.tr][m.tc] = nb[m.fr][m.fc]; nb[m.fr][m.fc] = '.'; return nb; }
        function allMovesB(b, blk) { const all = []; for (let r=0; r<10; r++) for (let c=0; c<9; c++) if (blk ? isB(b[r][c]) : isR(b[r][c])) getMovesB(b, r, c).forEach(m => all.push({fr:r, fc:c, tr:m.r, tc:m.c, cap:m.cap})); return all; }
        function draw() {
            const g = document.getElementById('grid'); g.innerHTML = '';
            for (let r=0; r<10; r++) for (let c=0; c<9; c++) {
                const d = document.createElement('div'); d.className = 'cell';
                if (sel && sel.r===r && sel.c===c) d.classList.add('sel');
                const m = moves.find(x => x.r===r && x.c===c); if (m) d.classList.add(m.cap ? 'cap' : 'dot');
                const p = bd[r][c]; if (p !== '.') { const sp = document.createElement('div'); sp.className = 'piece ' + (isR(p) ? 'red' : 'blk'); sp.textContent = names[p]; d.appendChild(sp); }
                d.onclick = () => clickSq(r, c); g.appendChild(d);
            }
        }
        function step(fr, fc, tr, tc) {
            hist.push(bd.map(r => [...r])); const cap = bd[tr][tc]; bd[tr][tc] = bd[fr][fc]; bd[fr][fc] = '.';
            if (cap === 'k') { over = true; document.getElementById('status').textContent = "🎉 HOAN HÔ! Bé đã thắng Máy rồi! 🏆"; }
            if (cap === 'K') { over = true; document.getElementById('status').textContent = "😅 Máy bắt mất Tướng rồi! Bấm Ván mới nhé!"; }
        }
        function clickSq(r, c) {
            if (over || turn !== 'r') return;
            const m = moves.find(x => x.r===r && x.c===c);
            if (m) { step(sel.r, sel.c, r, c); sel = null; moves = []; draw(); if (!over) { turn = 'b'; document.getElementById('status').textContent = "🤖 Máy đang suy nghĩ..."; setTimeout(ai, 350); } return; }
            if (isR(bd[r][c])) { sel = {r, c}; moves = getMovesB(bd, r, c); } else { sel = null; moves = []; } draw();
        }
        function ai() {
            if (over) return; const all = allMovesB(bd, true); if (!all.length) { over = true; document.getElementById('status').textContent = "🎉 Bé thắng rồi!"; return; }
            let ch = all[Math.floor(Math.random() * all.length)];
            if (LEVEL === "easy") { const caps = all.filter(x => x.cap); if (caps.length && Math.random() < 0.35) ch = caps.sort((a,b) => val[b.cap.toLowerCase()] - val[a.cap.toLowerCase()])[0]; }
            else if (LEVEL === "medium") { let best = -99999; all.sort(() => Math.random() - 0.5); for (let m of all) { const sc = evalB(simB(bd, m)); if (sc > best) { best = sc; ch = m; } } }
            else { let best = -99999; all.sort(() => Math.random() - 0.5); for (let m of all) { const nb = simB(bd, m), rm = allMovesB(nb, false); let worst = 99999; for (let r of rm) { const sc = evalB(simB(nb, r)); if (sc < worst) worst = sc; } if (worst > best) { best = worst; ch = m; } } }
            step(ch.fr, ch.fc, ch.tr, ch.tc); if (!over) { turn = 'r'; document.getElementById('status').textContent = "Lượt của bé (Quân Đỏ) 🔴"; } draw();
        }
        function undo() { if (turn === 'r' && hist.length >= 2) { hist.pop(); bd = hist.pop(); sel = null; moves = []; over = false; document.getElementById('status').textContent = "Lượt của bé (Quân Đỏ) 🔴"; draw(); } }
        drawLines(); init();
        </script></body></html>'''

        xiangqi_html = part1 + part2.replace("__LEVEL__", level_code)
        components.html(xiangqi_html, height=580)

