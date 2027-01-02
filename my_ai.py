import streamlit as st
import streamlit.components.v1 as components
from supabase import create_client, Client
import numpy as np
import matplotlib.pyplot as plt
import time
import requests
import random
from datetime import datetime, timedelta

# Cấu hình trang
st.set_page_config(page_title="Học tập Vật Lí", layout="wide")

# --- TÙY CHỈNH GIAO DIỆN DẠNG CARD & NỀN HỌA TIẾT ---
st.markdown("""
<style>
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #e0f2fe 0%, #f3e8ff 50%, #eef2ff 100%);
    }
    [data-testid="stHeader"] {
        background: rgba(255, 255, 255, 0);
    }
    .bg-doodle {
        position: fixed;
        font-size: 42px;
        opacity: 0.16;
        user-select: none;
        pointer-events: none;
        z-index: 0;
    }
    .hero-card {
        background: linear-gradient(120deg, #ffffff 0%, #f8fafc 100%);
        padding: 24px 30px;
        border-radius: 22px;
        box-shadow: 0 10px 25px rgba(30, 58, 138, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.9);
        border-left: 8px solid #3b82f6;
        margin-bottom: 24px;
    }
    .hero-title {
        font-size: 30px;
        font-weight: 800;
        color: #1e293b;
        margin: 0;
    }
    .hero-sub {
        font-size: 15px;
        color: #64748b;
        margin-top: 6px;
        margin-bottom: 0;
    }
    div[data-baseweb="tab-list"] {
        gap: 8px;
        background-color: rgba(255, 255, 255, 0.65);
        padding: 8px;
        border-radius: 18px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.03);
        margin-bottom: 16px;
        flex-wrap: wrap;
    }
    button[data-baseweb="tab"] {
        background-color: transparent !important;
        border-radius: 14px !important;
        padding: 8px 18px !important;
        font-weight: 600 !important;
        color: #475569 !important;
        border: none !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(135deg, #3b82f6 0%, #6366f1 100%) !important;
        color: white !important;
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.35) !important;
    }
    div[data-baseweb="tab-highlight"] {
        display: none !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #ffffff !important;
        border-radius: 20px !important;
        padding: 14px !important;
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.06) !important;
        border: 1px solid #e2e8f0 !important;
        border-top: 5px solid #6366f1 !important;
        transition: transform 0.25s ease, box-shadow 0.25s ease !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"]:hover {
        transform: translateY(-4px) !important;
        box-shadow: 0 14px 28px rgba(59, 130, 246, 0.14) !important;
    }
    .stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
        border-radius: 20px !important;
        font-weight: 600 !important;
    }
    [data-testid="stExpander"] {
        background-color: #ffffff !important;
        border-radius: 18px !important;
        border: 1px solid #cbd5e1 !important;
    }
</style>

<div class="bg-doodle" style="top: 8%; left: 4%; transform: rotate(-15deg);">⚛️</div>
<div class="bg-doodle" style="top: 15%; right: 6%; transform: rotate(20deg);">🚀</div>
<div class="bg-doodle" style="top: 38%; left: 2%; transform: rotate(10deg);">🧲</div>
<div class="bg-doodle" style="top: 45%; right: 3%; transform: rotate(-18deg);">🪐</div>
<div class="bg-doodle" style="top: 68%; left: 5%; transform: rotate(-10deg);">⚡</div>
<div class="bg-doodle" style="top: 75%; right: 5%; transform: rotate(15deg);">🔭</div>
<div class="bg-doodle" style="top: 88%; left: 15%; font-size: 26px; font-weight: bold; color: #3b82f6;">E = mc²</div>
<div class="bg-doodle" style="top: 25%; left: 18%; font-size: 24px; font-weight: bold; color: #6366f1;">F = m.a</div>
<div class="bg-doodle" style="top: 82%; right: 18%; font-size: 24px; font-weight: bold; color: #8b5cf6;">λ = v/f</div>

<div class="hero-card">
    <p class="hero-title">⚛️ Không Gian Học Tập & Nghiên Cứu Vật Lí</p>
    <p class="hero-sub">Lý thuyết từng bài • Luyện tập (.TXT) • Video thí nghiệm nhóm • Mô phỏng đồ thị • Góc phản biện</p>
</div>
""", unsafe_allow_html=True)

# Kết nối Supabase
@st.cache_resource
def init_connection():
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)

supabase: Client = init_connection()
BUCKET_NAME = "videos"

# --- THANH THỐNG KÊ TỔNG QUAN ---
try:
    _les_cnt = len(supabase.table("physics_lessons").select("id").execute().data)
    _vid_data = supabase.table("physics_videos").select("likes").execute().data
    _vid_cnt = len(_vid_data)
    _like_cnt = sum((v.get("likes") or 0) for v in _vid_data)
except Exception:
    _les_cnt, _vid_cnt, _like_cnt = 0, 0, 0

st.markdown(f"""
<div style="display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 18px;">
    <div style="flex: 1; min-width: 140px; background: rgba(255,255,255,0.85); padding: 12px 16px; border-radius: 16px; border: 1px solid #e2e8f0; text-align: center; box-shadow: 0 4px 10px rgba(0,0,0,0.03);">
        <div style="font-size: 22px; font-weight: 800; color: #3b82f6;">📚 {_les_cnt}</div>
        <div style="font-size: 13px; color: #64748b; font-weight: 600;">Bài lý thuyết</div>
    </div>
    <div style="flex: 1; min-width: 140px; background: rgba(255,255,255,0.85); padding: 12px 16px; border-radius: 16px; border: 1px solid #e2e8f0; text-align: center; box-shadow: 0 4px 10px rgba(0,0,0,0.03);">
        <div style="font-size: 22px; font-weight: 800; color: #6366f1;">🎬 {_vid_cnt}</div>
        <div style="font-size: 13px; color: #64748b; font-weight: 600;">Video thí nghiệm</div>
    </div>
    <div style="flex: 1; min-width: 140px; background: rgba(255,255,255,0.85); padding: 12px 16px; border-radius: 16px; border: 1px solid #e2e8f0; text-align: center; box-shadow: 0 4px 10px rgba(0,0,0,0.03);">
        <div style="font-size: 22px; font-weight: 800; color: #ec4899;">❤️ {_like_cnt}</div>
        <div style="font-size: 13px; color: #64748b; font-weight: 600;">Lượt yêu thích</div>
    </div>
    <div style="flex: 1; min-width: 140px; background: rgba(255,255,255,0.85); padding: 12px 16px; border-radius: 16px; border: 1px solid #e2e8f0; text-align: center; box-shadow: 0 4px 10px rgba(0,0,0,0.03);">
        <div style="font-size: 22px; font-weight: 800; color: #10b981;">🎮 6</div>
        <div style="font-size: 13px; color: #64748b; font-weight: 600;">Thí nghiệm & Game</div>
    </div>
</div>
""", unsafe_allow_html=True)

# --- EASTER EGG & CHẾ ĐỘ QUẢN TRỊ (ADMIN) ---
# --- THANH SIDEBAR: TRẠM TIỆN ÍCH VẬT LÍ + EASTER EGG + ADMIN ---
with st.sidebar:
    st.markdown("## 🧭 Trạm Tiện Ích Vật Lí")
    
    # 1. Góc Sự thật Vật lí thú vị (Fun Facts)
    physics_facts = [
        "⚡ Một tia sét có nhiệt độ lên tới 30.000°C — nóng gấp 5 lần bề mặt Mặt Trời!",
        "🪐 Sao Thổ có khối lượng riêng nhỏ hơn nước; nếu có một bể bơi đủ lớn, Sao Thổ sẽ nổi lềnh bềnh!",
        "🚀 Ở vận tốc ánh sáng (300.000 km/s), bạn có thể bay quanh Trái Đất 7,5 vòng chỉ trong 1 giây.",
        "🍎 Quả táo của Newton không rơi trúng đầu ông, mà rơi xuống đất bên cạnh giúp ông nghĩ ra lực hấp dẫn.",
        "🌡️ Nhiệt độ không độ tuyệt đối (0 K = -273,15°C) là mức lạnh nhất vũ trụ, nơi các phân tử ngừng chuyển động nhiệt.",
        "⚛️ Nếu phóng đại hạt nhân nguyên tử to bằng quả bóng đá, các electron sẽ bay ở cách xa tới vài km!"
    ]
    if "fact_idx" not in st.session_state:
        st.session_state.fact_idx = 0

    with st.container(border=True):
        st.markdown("**💡 Có thể bạn chưa biết?**")
        st.info(physics_facts[st.session_state.fact_idx])
        if st.button("🎲 Xem sự thật khác", use_container_width=True):
            st.session_state.fact_idx = random.randint(0, len(physics_facts) - 1)
            st.rerun()

    # 2. Đổi đơn vị nhanh (Nhiệt độ & Vận tốc)
    with st.expander("🧮 Đổi đơn vị nhanh (°C ↔ K, km/h ↔ m/s)"):
        conv_type = st.radio("Chọn phép đổi:", ("°C sang Kelvin (K)", "km/h sang m/s"), horizontal=True)
        val_in = st.number_input("Nhập giá trị:", value=27.0)
        if "Kelvin" in conv_type:
            st.success(f"Kết quả: **{round(val_in + 273.15, 2)} K**")
        else:
            st.success(f"Kết quả: **{round(val_in / 3.6, 2)} m/s**")

    # 2.5. Sổ tay tra cứu nhanh công thức Vật lí 12
    with st.expander("📖 Sổ tay Công thức Vật lí 12"):
        chap = st.selectbox("Chọn chương:", [
            "1. Vật lí nhiệt",
            "2. Khí lí tưởng",
            "3. Từ trường & Cảm ứng",
            "4. Vật lí hạt nhân"
        ], label_visibility="collapsed")

        if "nhiệt" in chap:
            st.markdown("""
            * **Nhiệt lượng:** $Q = m \\cdot c \\cdot \\Delta T$
            * **Nóng chảy:** $Q = \\lambda \\cdot m$
            * **Hóa hơi:** $Q = L \\cdot m$
            * **Định luật I NĐLH:** $\\Delta U = A + Q$
            """)
        elif "Khí" in chap:
            st.markdown("""
            * **Đẳng nhiệt (Boyle):** $p_1 V_1 = p_2 V_2$
            * **Đẳng áp (Charles):** $\\frac{V_1}{T_1} = \\frac{V_2}{T_2}$
            * **PT trạng thái:** $pV = nRT$ ($R = 8,31$)
            * **Động năng TB:** $\\overline{E}_d = \\frac{3}{2}kT$
            """)
        elif "Từ trường" in chap:
            st.markdown("""
            * **Lực từ:** $F = B \\cdot I \\cdot l \\cdot \\sin\\alpha$
            * **Từ thông:** $\\Phi = N \\cdot B \\cdot S \\cdot \\cos\\alpha$
            * **Suất ĐĐ cảm ứng:** $e_c = -\\frac{\\Delta\\Phi}{\\Delta t}$
            * **Giá trị hiệu dụng:** $I = \\frac{I_0}{\\sqrt{2}}$; $U = \\frac{U_0}{\\sqrt{2}}$
            """)
        else:
            st.markdown("""
            * **Hệ thức Einstein:** $E = m \\cdot c^2$
            * **Độ hụt khối:** $\\Delta m = Z m_p + (A-Z) m_n - m_X$
            * **Năng lượng LK:** $W_{lk} = \\Delta m \\cdot c^2$
            * **Định luật phóng xạ:** $N = N_0 \\cdot 2^{-t/T}$
            """)

    st.divider()

    # 3. Khu vực Bí mật (Easter Egg & Quyền Admin)
    st.markdown("### 🔐 Khu vực Bí mật ( Fun code : newton , e=mc2 )")
    secret_code = st.text_input("Nhập mật mã khám phá / Quản trị:", type="password", placeholder="Gợi ý: e=mc2...")
    code_clean = secret_code.strip().lower()

    is_dev = (code_clean == "devclover")
    is_teacher = (code_clean == "teacher2026") or is_dev

    if is_dev:
        st.success("👑 Chế độ DEV: Toàn quyền hệ thống!")
    elif is_teacher:
        st.success("👩‍🏫 Đã bật chế độ Giáo viên (Có thể xóa bài & bình luận)!")
    if secret_code.strip().lower() in ["e=mc2", "vatli", "newton"]:
        st.toast("🎉 Chúc mừng! Bạn đã kích hoạt Mưa Vật Lí!", icon="⚛️")
        st.markdown("""
        <style>
        @keyframes physics-fall {
            0% { transform: translateY(-10vh) rotate(0deg); opacity: 1; }
            100% { transform: translateY(105vh) rotate(360deg); opacity: 0.2; }
        }
        .snowflake-phys {
            position: fixed;
            top: -10%;
            z-index: 9999;
            user-select: none;
            pointer-events: none;
            font-size: 28px;
            animation-name: physics-fall;
            animation-timing-function: linear;
            animation-iteration-count: infinite;
        }
        </style>
        <div class="snowflake-phys" style="left: 5%; animation-duration: 6s; animation-delay: 0s;">⚛️</div>
        <div class="snowflake-phys" style="left: 15%; animation-duration: 8s; animation-delay: 1s;">🍎</div>
        <div class="snowflake-phys" style="left: 25%; animation-duration: 5s; animation-delay: 2s;">⚡</div>
        <div class="snowflake-phys" style="left: 35%; animation-duration: 7s; animation-delay: 0.5s;">🚀</div>
        <div class="snowflake-phys" style="left: 48%; animation-duration: 9s; animation-delay: 1.5s;">🧲</div>
        <div class="snowflake-phys" style="left: 60%; animation-duration: 6.5s; animation-delay: 2.5s;">🪐</div>
        <div class="snowflake-phys" style="left: 72%; animation-duration: 7.5s; animation-delay: 0.2s;">💡</div>
        <div class="snowflake-phys" style="left: 83%; animation-duration: 5.5s; animation-delay: 1.8s;">🔭</div>
        <div class="snowflake-phys" style="left: 92%; animation-duration: 8.5s; animation-delay: 0.8s;">E=mc²</div>
        """, unsafe_allow_html=True)

    # 4. Phần Credits (Ghi nhận tác giả & Tester)
    with st.container(border=True):
        st.markdown("### 🏆 Credits & Đội ngũ")
        st.markdown("""
        * **Phát triển bởi:** Minh Quân
        * **Kiểm thử (Tester):** Thu Diên , Thiện Hạo & Hoàng Anh.
        * **Công nghệ:** Streamlit • Supabase • GitHub
        """)
        st.caption("© 2026 • Dự án Học tập Vật Lí")
        
if "liked_videos" not in st.session_state:
    st.session_state.liked_videos = set()
if "rated_videos" not in st.session_state:
    st.session_state.rated_videos = set()

# --- POP-UP BẢO TRÌ HẸN GIỜ MỞ LẠI 21:05 ---
@st.dialog("📢 Lưu ý trước khi nộp video thí nghiệm")
def show_upload_notice():
    st.markdown("""
    Chào mừng bạn đến với trang nộp sản phẩm Vật lí! Hệ thống đã được nâng cấp máy chủ mới rộng rãi hơn, các nhóm lưu ý quy định nộp bài:
    
    * ⏱️ **Thời lượng:** Khuyến khích video ngắn gọn, súc tích (**dưới 5 phút**).
    * 📦 **Dung lượng:** Hỗ trợ file tải lên **tối đa 90MB** (nên xuất chuẩn **720p hoặc 1080p** để hình ảnh thí nghiệm rõ nét nhất).
    * ✅ **Kiểm tra bài nộp:** Sau khi tải lên thành công sẽ có đội ngũ **Tester kiểm tra giúp**, các nhóm không cần bấm phát đi phát lại nhiều lần nhé!
    
    Chúc các nhóm hoàn thành tốt sản phẩm!
    """)
    if st.button("Đã hiểu", type="primary", use_container_width=True):
        st.rerun()

if "has_seen_notice" not in st.session_state:
    st.session_state.has_seen_notice = True
    show_upload_notice()

# --- EASTER EGG BÍ MẬT: BÓ HOA TULIP 3D (NHẬP MÃ 'tulip' HOẶC 'tangco') ---
if code_clean in ["tulip", "tangco", "hoa"]:
    st.toast("🌷 Bạn đã mở khóa món quà bí mật!", icon="🎁")
    tulip_hd_html = """
    <div style="background:#050608; border-radius:16px; padding:16px; text-align:center; box-shadow:0 10px 30px rgba(0,0,0,0.6); font-family:'Courier New', monospace; margin-bottom:16px;">
        <canvas id="hd-canvas" width="528" height="516" style="max-width:100%; height:auto; display:block; margin:0 auto;"></canvas>
        <div style="max-width:520px; margin:10px auto 0 auto; text-align:left; color:#94a3b8; font-size:11px; border-top:1px solid #1e293b; padding-top:8px;">
            <div>@ascthitics</div>
            <div>in bloom &nbsp;&nbsp;<span style="color:#e2e8f0;">tulips 15/15 &nbsp; petals 90 &nbsp; falling 14</span></div>
            <div>letters <span style="color:#e2e8f0;">14,188</span></div>
            <div style="background:#0f172a; padding:4px 8px; border-radius:4px; margin-top:4px; display:flex; justify-content:space-between;">
                <span style="color:#cbd5e1;">tulips.py</span>
                <span style="color:#f43f5e;">● running &nbsp; 30 fps</span>
            </div>
        </div>
    </div>
    <script>
    const canvas = document.getElementById("hd-canvas");
    const ctx = canvas.getContext("2d");
    const W = 132, H = 86;
    const cellW = 4, cellH = 6;
    const chars = " .,:;-~=+*#%$@";
    let t = 0, lastFrame = 0;

    const flowerSpecs = [
        {x: -0.55, y: 2.05, z:  0.25, rx: -0.25, rz: 0.22, col: "210,110,145"},
        {x:  0.35, y: 2.15, z:  0.20, rx: -0.22, rz: -0.15, col: "235,195,65"},
        {x:  1.15, y: 1.85, z:  0.10, rx: -0.30, rz: -0.35, col: "135,105,195"},
        {x: -1.25, y: 1.45, z: -0.05, rx: -0.35, rz: 0.42, col: "215,215,210"},
        {x: -0.45, y: 1.40, z: -0.20, rx: -0.38, rz: 0.15, col: "235,195,65"},
        {x:  0.45, y: 1.45, z: -0.25, rx: -0.36, rz: -0.15, col: "225,225,220"},
        {x:  1.25, y: 1.30, z: -0.15, rx: -0.42, rz: -0.40, col: "215,100,75"},
        {x: -0.95, y: 0.70, z: -0.35, rx: -0.48, rz: 0.32, col: "225,190,60"},
        {x: -0.15, y: 0.75, z: -0.48, rx: -0.45, rz: 0.05, col: "155,125,210"},
        {x:  0.65, y: 0.72, z: -0.45, rx: -0.48, rz: -0.22, col: "225,105,80"},
        {x:  1.45, y: 0.55, z: -0.25, rx: -0.52, rz: -0.48, col: "195,95,130"},
        {x: -0.55, y: -0.05, z: -0.55, rx: -0.58, rz: 0.20, col: "225,105,75"},
        {x:  0.25, y: -0.02, z: -0.62, rx: -0.55, rz: -0.10, col: "225,125,165"},
        {x:  1.05, y: -0.15, z: -0.48, rx: -0.60, rz: -0.35, col: "235,195,65"},
        {x:  0.45, y: -0.75, z: -0.68, rx: -0.68, rz: -0.18, col: "160,125,215"}
    ];

    const babies = [
        {x:-1.35, y:0.45, z:-0.45}, {x:-0.95, y:-0.35, z:-0.62}, {x:-0.15, y:-0.65, z:-0.72},
        {x:0.95, y:-0.75, z:-0.60}, {x:1.35, y:0.15, z:-0.45}, {x:0.15, y:0.25, z:-0.65}
    ];

    const falling = Array.from({length: 14}, (_, i) => ({
        x: (Math.random() - 0.5) * 4.2,
        y: Math.random() * 4.5 - 2.0,
        z: (Math.random() - 0.5) * 2.0,
        vy: 0.02 + Math.random() * 0.02,
        ph: i * 0.7,
        col: flowerSpecs[i % flowerSpecs.length].col
    }));

    const b = new Array(W * H);
    const zbuf = new Float32Array(W * H);
    const col = new Array(W * H);

    function renderHD(now) {
        requestAnimationFrame(renderHD);
        if (now - lastFrame < 33) return;
        lastFrame = now;

        b.fill(" ");
        zbuf.fill(-999);

        let sway = Math.sin(t * 0.9) * 0.12;
        const cosS = Math.cos(sway), sinS = Math.sin(sway);
        const tiltB = -0.22;
        const cosB = Math.cos(tiltB), sinB = Math.sin(tiltB);

        function plot(x3, y3, z3, rgbStr, light) {
            let tx = x3 * cosB - y3 * sinB;
            let ty = x3 * sinB + y3 * cosB;
            let rx = tx * cosS - z3 * sinS;
            let rz = tx * sinS + z3 * cosS;

            let D = 1 / (rz + 5.8);
            let sx = (W / 2 + 78 * D * rx) | 0;
            let sy = (H / 2 - 42 * D * ty + 6) | 0;
            let idx = sx + W * sy;

            if (sx >= 0 && sx < W && sy >= 0 && sy < H && D > zbuf[idx]) {
                zbuf[idx] = D;
                let l = light < 0.2 ? 0.2 : (light > 1.0 ? 1.0 : light);
                b[idx] = chars[(l * (chars.length - 1)) | 0];
                let p = rgbStr.split(",");
                col[idx] = `rgb(${(p[0]*l)|0},${(p[1]*l)|0},${(p[2]*l)|0})`;
            }
        }

        for (let y = -2.45; y <= 2.35; y += 0.036) {
            let norm = (y + 2.45) / 4.8;
            let rx = 0.22 + Math.pow(norm, 1.08) * 1.85;
            let rz = 0.18 + Math.pow(norm, 1.08) * 0.95;
            for (let a = 0; a < 6.283; a += 0.05) {
                let frontCut = 0.45 + Math.sin(a) * 1.65;
                if (y > frontCut && Math.sin(a) < 0.25) continue;
                let fold = Math.sin(a * 7 + y * 2) * 0.04;
                let px = Math.cos(a) * (rx + fold);
                let pz = Math.sin(a) * (rz + fold) + 0.15;
                let light = 0.55 + 0.4 * (-Math.cos(a) * 0.6 - Math.sin(a) * 0.4) + fold * 2;
                plot(px, y, pz, "135,165,185", light);
            }
        }

        for (let side of [-1, 1]) {
            for (let u = 0; u <= 1; u += 0.025) {
                for (let v = -1; v <= 1; v += 0.18) {
                    let lx = side * (0.12 + Math.sin(u * Math.PI) * 0.68);
                    let ly = -1.42 + v * 0.24 * Math.sin(u * Math.PI);
                    let lz = -0.45 - Math.sin(u * Math.PI) * 0.18;
                    plot(lx, ly, lz, "240,150,185", 0.6 + 0.4 * Math.sin(u * Math.PI) - Math.abs(v) * 0.2);

                    let tx = side * (0.12 + u * 0.35 + v * 0.08);
                    let ty = -1.52 - u * 0.95;
                    let tz = -0.48 - Math.sin(u * 4) * 0.05;
                    plot(tx, ty, tz, "220,125,165", 0.55 + 0.35 * (1 - u));
                }
            }
        }
        for (let dx = -0.14; dx <= 0.14; dx += 0.035) {
            for (let dy = -0.14; dy <= 0.14; dy += 0.035) {
                plot(dx, -1.42 + dy, -0.62, "250,180,210", 0.95);
            }
        }

        let bloom = Math.min(1, (t % 14) / 2.2);
        for (let idx = 0; idx < flowerSpecs.length; idx++) {
            let fl = flowerSpecs[idx];
            let open = Math.max(0.25, Math.min(1, bloom * 1.3 - idx * 0.04));
            const cx = Math.cos(fl.rx), sx = Math.sin(fl.rx);
            const cz = Math.cos(fl.rz), sz = Math.sin(fl.rz);

            for (let p = 0; p < 6; p++) {
                let pAng = (p * 6.283) / 6 + (p % 2) * 0.22;
                let rScale = (p % 2 === 0) ? 1.0 : 0.88;
                for (let v = 0; v <= 1; v += 0.05) {
                    let rad = (0.14 + Math.sin(v * Math.PI * 0.85) * 0.26 * open) * rScale;
                    let ly = v * 0.62;
                    for (let u = -0.55; u <= 0.55; u += 0.1) {
                        let a = pAng + u;
                        let lx = Math.cos(a) * rad;
                        let lz = Math.sin(a) * rad;
                        let y1 = ly * cx - lz * sx;
                        let z1 = ly * sx + lz * cx;
                        let x2 = lx * cz - y1 * sz;
                        let y2 = lx * sz + y1 * cz;
                        let light = 0.48 + 0.35 * v + 0.25 * (-Math.cos(a) * 0.5 - Math.sin(a) * 0.7);
                        plot(fl.x + x2, fl.y + y2, fl.z + z1, fl.col, light);
                    }
                }
            }
        }

        for (let bb of babies) {
            for (let k = 0; k < 14; k++) {
                let ox = Math.cos(k * 2.4) * 0.18;
                let oy = Math.sin(k * 1.9) * 0.16;
                let oz = Math.sin(k * 3.1) * 0.12;
                plot(bb.x + ox, bb.y + oy, bb.z + oz, "245,248,250", 0.95);
                plot(bb.x + ox + 0.04, bb.y + oy - 0.03, bb.z + oz + 0.02, "95,155,100", 0.7);
            }
        }

        for (let pt of falling) {
            pt.y -= pt.vy;
            if (pt.y < -2.5) pt.y = 2.4;
            let px = pt.x + Math.sin(t * 1.8 + pt.ph) * 0.25;
            plot(px, pt.y, pt.z, pt.col, 0.9);
            plot(px + 0.04, pt.y + 0.03, pt.z, pt.col, 0.75);
        }

        ctx.clearRect(0, 0, canvas.width, canvas.height);
        ctx.font = "bold 6.5px 'Courier New', monospace";
        for (let y = 0; y < H; y++) {
            let rowOffset = y * W;
            let py = y * cellH + 5;
            for (let x = 0; x < W; x++) {
                let ch = b[rowOffset + x];
                if (ch !== " ") {
                    ctx.fillStyle = col[rowOffset + x];
                    ctx.fillText(ch, x * cellW, py);
                }
            }
        }
        t += 0.04;
    }
    requestAnimationFrame(renderHD);
    </script>
    """
    components.html(tulip_hd_html, height=620)


tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📚 Lý thuyết", 
    "📝 Luyện tập (.TXT)",
    "🎬 Video nhóm", 
    "📈 Vẽ đồ thị", 
    "💬 Góc phản biện",
    "🎮 Vận dụng & Thử thách"
])

# ==========================================
# TAB 1: LÝ THUYẾT TỪNG BÀI
# ==========================================
with tab1:
    st.header("Kho tàng Lý thuyết")
    with st.expander("➕ Thêm bài học mới"):
        with st.form("add_lesson", clear_on_submit=True):
            title = st.text_input("Tên bài học (VD: Bài 16: Từ thông. Hiện tượng cảm ứng điện từ)")
            content = st.text_area("Nội dung lý thuyết (Hỗ trợ gõ công thức đặt trong dấu $...$)")
            submitted = st.form_submit_button("Lưu bài học")
            if submitted and title and content:
                supabase.table("physics_lessons").insert({"title": title, "content": content}).execute()
                st.success("Đã thêm bài học!")
                st.rerun()

    lessons = supabase.table("physics_lessons").select("*").order("id", desc=True).execute().data
    if lessons:
        # Thanh tìm kiếm bài học
        search_q = st.text_input("🔍 Tìm kiếm nhanh bài học (VD: Từ thông, Boyle, Nhiệt...):", placeholder="Nhập từ khóa để lọc bài...")
        filtered_lessons = [
            item for item in lessons 
            if search_q.lower() in item["title"].lower() or search_q.lower() in item["content"].lower()
        ] if search_q else lessons

        if filtered_lessons:
            for item in filtered_lessons:
                with st.expander(f"📖 {item['title']}", expanded=False):
                    st.markdown(item["content"])
                    if is_teacher:
                        st.divider()
                        if st.button("🗑️ Xóa bài lý thuyết này", key=f"del_les_{item['id']}"):
                            supabase.table("physics_lessons").delete().eq("id", item["id"]).execute()
                            st.rerun()
        else:
            st.warning(f"Không tìm thấy bài học nào khớp với từ khóa '{search_q}'.")
    else:
        st.info("Chưa có bài học nào. Hãy thêm bài đầu tiên!")
# ==========================================
# TAB 2: LUYỆN TẬP (FILE .TXT - XEM TRƯỚC & TẢI VỀ)
# ==========================================
with tab2:
    st.header("Kho Bài Tập & Đề Luyện Tập (.TXT)")
    with st.expander("➕ Tải lên file bài tập (.txt)"):
        with st.form("upload_txt_form", clear_on_submit=True):
            ex_title = st.text_input("Tiêu đề bộ bài tập (VD: Bài tập trắc nghiệm Từ thông)")
            uploader = st.text_input("Người đăng / Nhóm")
            txt_file = st.file_uploader("Chọn file văn bản (.txt)", type=["txt"])
            sub_txt = st.form_submit_button("Đăng bài tập")
            
            if sub_txt:
                if not ex_title or not uploader or not txt_file:
                    st.warning("Vui lòng điền đủ thông tin và chọn file .txt!")
                else:
                    with st.spinner("Đang tải file lên..."):
                        try:
                            storage_name = f"txt_{int(time.time())}.txt"
                            file_bytes = txt_file.read()
                            supabase.storage.from_(BUCKET_NAME).upload(
                                path=storage_name,
                                file=file_bytes,
                                file_options={"content-type": "text/plain;charset=UTF-8"}
                            )
                            public_url = supabase.storage.from_(BUCKET_NAME).get_public_url(storage_name)
                            supabase.table("physics_exercises").insert({
                                "title": ex_title,
                                "uploader": uploader,
                                "file_name": txt_file.name,
                                "file_url": public_url
                            }).execute()
                            st.success("Đăng bài tập thành công!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Lỗi tải file: {e}")

    st.divider()
    exercises = supabase.table("physics_exercises").select("*").order("id", desc=True).execute().data
    if exercises:
        for ex in exercises:
            with st.container(border=True):
                c1, c2 = st.columns((3, 1))
                with c1:
                    st.subheader(f"📄 {ex['title']}")
                    st.caption(f"Đăng bởi: **{ex['uploader']}** • File gốc: `{ex['file_name']}` • Ngày: {ex['created_at'][:10]}")
                with c2:
                    try:
                        res = requests.get(ex["file_url"])
                        res.encoding = "utf-8"
                        file_text = res.text
                        st.download_button(
                            label="⬇️ Tải file .TXT",
                            data=file_text.encode("utf-8"),
                            file_name=ex["file_name"],
                            mime="text/plain",
                            key=f"dl_txt_{ex['id']}",
                            use_container_width=True
                        )
                    except Exception:
                        file_text = "Không thể tải nội dung xem trước."
                
                with st.expander("👁️ Xem trước nội dung file"):
                    st.text(file_text)
                if is_teacher:
                    if st.button("🗑️ Xóa file bài tập", key=f"del_ex_{ex['id']}"):
                        try:
                            f_path = ex["file_url"].split(f"/{BUCKET_NAME}/")[-1]
                            supabase.storage.from_(BUCKET_NAME).remove([f_path])
                        except Exception:
                            pass
                        supabase.table("physics_exercises").delete().eq("id", ex["id"]).execute()
                        st.rerun()
    else:
        st.info("Chưa có file bài tập nào được đăng tải.")

# ==========================================
# TAB 3: VIDEO CỦA NHÓM (UPLOAD + TIM + SAO + XÓA)
# ==========================================
@st.fragment
def render_video_card(vid, is_teacher):
    vid_id = vid["id"]
    likes = vid.get("likes") or 0
    total_stars = vid.get("total_stars") or 0
    rating_count = vid.get("rating_count") or 0
    avg_star = round(total_stars / rating_count, 1) if rating_count > 0 else 0.0

    with st.container(border=True):
        st.subheader(vid["title"].strip().capitalize())
        st.caption(f"Nhóm: **{vid['group_name']}** • Đăng lúc: {vid['created_at'][:10]}")
        if vid.get("description"):
            st.write(vid["description"])

        video_html = f'<video width="100%" controls preload="metadata" style="border-radius: 8px; background-color: #000;"><source src="{vid["video_url"]}" type="video/mp4">Trình duyệt không hỗ trợ phát video.</video>'
        st.markdown(video_html, unsafe_allow_html=True)

        col_like, col_star_info = st.columns([1, 1.5])
        with col_like:
            is_liked = vid_id in st.session_state.liked_videos
            btn_label = f"❤️ Đã thích ({likes})" if is_liked else f"🤍 Thả tim ({likes})"
            if st.button(btn_label, key=f"like_{vid_id}", disabled=is_liked, use_container_width=True):
                supabase.table("physics_videos").update({"likes": likes + 1}).eq("id", vid_id).execute()
                st.session_state.liked_videos.add(vid_id)
                vid["likes"] = likes + 1
                st.rerun(scope="fragment")

        with col_star_info:
            if rating_count > 0:
                st.markdown(f"#### ⭐ {avg_star}/5.0 ({rating_count} lượt)")
            else:
                st.markdown("#### ⭐ Chưa có đánh giá")

        is_rated = vid_id in st.session_state.rated_videos
        if not is_rated:
            c_rate1, c_rate2 = st.columns([2, 1])
            with c_rate1:
                star_choice = st.select_slider(
                    "Chấm điểm:",
                    options=[1, 2, 3, 4, 5],
                    value=5,
                    format_func=lambda x: "⭐" * x,
                    key=f"slider_{vid_id}",
                    label_visibility="collapsed"
                )
            with c_rate2:
                if st.button("Gửi điểm", key=f"rate_btn_{vid_id}", use_container_width=True):
                    supabase.table("physics_videos").update({
                        "total_stars": total_stars + star_choice,
                        "rating_count": rating_count + 1
                    }).eq("id", vid_id).execute()
                    st.session_state.rated_videos.add(vid_id)
                    vid["total_stars"] = total_stars + star_choice
                    vid["rating_count"] = rating_count + 1
                    st.rerun(scope="fragment")
        else:
            st.success("Cảm ơn bạn đã chấm điểm!", icon="✅")

        if is_teacher:
            st.divider()
            if st.button("🗑️ Xóa video vi phạm", key=f"del_vid_{vid_id}", type="primary", use_container_width=True):
                try:
                    if "supabase.co" in vid["video_url"]:
                        file_path = vid["video_url"].split(f"/{BUCKET_NAME}/")[-1]
                        supabase.storage.from_(BUCKET_NAME).remove([file_path])
                except Exception:
                    pass
                supabase.table("physics_videos").delete().eq("id", vid_id).execute()
                st.warning("Đã xóa video!")
                st.rerun()

with tab3:
    st.header("Sản phẩm & Video thí nghiệm của nhóm")
    with st.expander("➕ Tải video của nhóm lên web"):
        with st.form("upload_video_form", clear_on_submit=True):
            group_name = st.text_input("Tên nhóm / Thành viên thực hiện")
            vid_title = st.text_input("Tên thí nghiệm / Chủ đề video")
            vid_desc = st.text_area("Mô tả ngắn gọn nội dung / kết quả thí nghiệm")
            uploaded_file = st.file_uploader("Chọn file video (MP4, MOV, AVI - Tối đa 90MB)", type=["mp4", "mov", "avi"])
            sub_vid = st.form_submit_button("Tải video lên")
            
            if sub_vid:
                if not group_name or not vid_title or not uploaded_file:
                    st.warning("Vui lòng nhập tên nhóm, tiêu đề và chọn file video!")
                else:
                    with st.spinner("Đang tải video lên hệ thống..."):
                        try:
                            CLOUD_NAME = "vrcokomn"
                            UPLOAD_PRESET = "videos"
                            parts = ["https://", "api.", "cloudinary.com", "/v1_1/", CLOUD_NAME, "/video/upload"]
                            upload_url = "".join(parts)
                            response = requests.post(
                                upload_url,
                                data={"upload_preset": UPLOAD_PRESET},
                                files={"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                            )
                            res_data = response.json()

                            if "secure_url" in res_data:
                                public_url = res_data["secure_url"]
                                supabase.table("physics_videos").insert({
                                    "group_name": group_name,
                                    "title": vid_title,
                                    "description": vid_desc,
                                    "video_url": public_url
                                }).execute()
                                st.success("Tải video lên thành công!")
                                st.rerun()
                            else:
                                st.error(f"Lỗi tải video: {res_data.get('error', {}).get('message', 'Không rõ lỗi')}")
                        except Exception as e:
                            st.error(f"Lỗi kết nối: {e}")
                            
    st.divider()
    videos = supabase.table("physics_videos").select("*").order("id", desc=True).execute().data
    if videos:
        # --- BỤC VINH DANH TOP 3 VIDEO ---
        def calc_rank_score(v):
            r_cnt = v.get("rating_count") or 0
            avg = (v.get("total_stars") or 0) / r_cnt if r_cnt > 0 else 0
            likes = v.get("likes") or 0
            return (avg * 10) + likes

        top_vids = sorted(videos, key=calc_rank_score, reverse=True)[:3]
        if len(top_vids) >= 1:
            st.subheader("🏆 Bảng Vàng Vinh Danh Top Nhóm Nổi Bật")
            medals = [
                ("🥇 HẠNG 1", "linear-gradient(135deg, #fef08a 0%, #fde047 100%)", "#ca8a04"),
                ("🥈 HẠNG 2", "linear-gradient(135deg, #f1f5f9 0%, #cbd5e1 100%)", "#475569"),
                ("🥉 HẠNG 3", "linear-gradient(135deg, #fed7aa 0%, #fdba74 100%)", "#c2410c")
            ]
            t_cols = st.columns(len(top_vids))
            for i, tv in enumerate(top_vids):
                m_title, bg_grad, border_col = medals[i]
                r_cnt = tv.get("rating_count") or 0
                avg_s = round((tv.get("total_stars") or 0) / r_cnt, 1) if r_cnt > 0 else 0.0
                lk = tv.get("likes") or 0
                with t_cols[i]:
                    st.markdown(f"""
                    <div style="background:{bg_grad}; border-left:6px solid {border_col}; border-radius:16px; padding:14px 16px; box-shadow:0 4px 12px rgba(0,0,0,0.06); margin-bottom:12px;">
                        <div style="font-weight:800; font-size:14px; color:{border_col};">{m_title}</div>
                        <div style="font-weight:700; font-size:16px; color:#1e293b; margin:4px 0; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{tv['title'].strip().capitalize()}</div>
                        <div style="font-size:13px; color:#334155;">Nhóm: <b>{tv['group_name']}</b></div>
                        <div style="font-size:13px; font-weight:600; color:#0f172a; margin-top:6px;">⭐ {avg_s}/5.0 &nbsp;•&nbsp; ❤️ {lk} tim</div>
                    </div>
                    """, unsafe_allow_html=True)
            st.divider()

        cols = st.columns(2)
        for idx, vid in enumerate(videos):
            with cols[idx % 2]:
                render_video_card(vid, is_teacher)
    else:
        st.info("Chưa có nhóm nào nộp video.")

# TAB 4: VẼ ĐỒ THỊ VẬT LÍ (ĐA CHUYÊN ĐỀ + THẺ CARD NỔI)
# ==========================================
import io

with tab4:
    st.header("📈 Công cụ Mô phỏng & Vẽ đồ thị Vật lí")
    col_ctrl, col_plot = st.columns((1, 2))
    
    with col_ctrl:
        with st.container(border=True):
            st.subheader("⚙️ Thiết lập thông số")
            preset = st.selectbox("Chọn chuyên đề / mẫu đồ thị:", (
                "Khí lí tưởng: Đường đẳng nhiệt p(V) (Định luật Boyle)",
                "Vật lí nhiệt: Đồ thị đun nóng & chuyển thể t°(Q)",
                "Vật lí hạt nhân: Đồ thị phân rã phóng xạ N(t)",
                "Dao động điều hòa: x = A*cos(omega*t + phi)",
                "Suất điện động cảm ứng: e = E0*sin(omega*t)",
                "Tự nhập hàm số f(x)"
            ))

            if "Khí lí tưởng" in preset:
                n_mol = st.number_input("Số mol khí n (mol)", min_value=0.1, value=1.0, step=0.1)
                T1 = st.slider("Nhiệt độ đẳng nhiệt T1 (K)", 100, 1000, 300)
                T2 = st.slider("Nhiệt độ so sánh T2 (K)", 100, 1000, 600)
                V_max = st.slider("Thể tích khảo sát tối đa (Lít)", 5.0, 50.0, 20.0)
                
                x_val = np.linspace(1.0, V_max, 400)
                R = 8.31
                y_val = (n_mol * R * T1) / (x_val * 1e-3) / 1e5
                y_val2 = (n_mol * R * T2) / (x_val * 1e-3) / 1e5
                
                x_label = "Thể tích V (Lít)"
                y_label = "Áp suất p (×10⁵ Pa)"
                plot_title = "Đường đẳng nhiệt trong hệ tọa độ (p - V)"

            elif "Vật lí nhiệt" in preset:
                m_kg = st.number_input("Khối lượng nước đá m (kg)", min_value=0.1, value=1.0, step=0.1)
                t_start = st.slider("Nhiệt độ ban đầu của nước đá (°C)", -40, -5, -20)
                
                Q1 = m_kg * 2100 * (0 - t_start) / 1000
                Q2 = Q1 + (m_kg * 334)
                Q3 = Q2 + (m_kg * 4180 * 100) / 1000
                Q4 = Q3 + (m_kg * 2260)
                
                x_val = np.array([0, Q1, Q2, Q3, Q4])
                y_val = np.array([t_start, 0, 0, 100, 100])
                
                x_label = "Nhiệt lượng cung cấp Q (kJ)"
                y_label = "Nhiệt độ t (°C)"
                plot_title = f"Quá trình chuyển thể của {m_kg} kg nước từ {t_start}°C"

            elif "Vật lí hạt nhân" in preset:
                N0 = st.number_input("Số hạt nhân ban đầu N0 (tỉ hạt)", min_value=1.0, value=100.0)
                T_half = st.slider("Chu kỳ bán rã T (ngày/năm)", 1.0, 50.0, 10.0)
                t_max = st.slider("Thời gian khảo sát tối đa (t)", 5.0, 150.0, 50.0)
                
                x_val = np.linspace(0, t_max, 400)
                y_val = N0 * (2 ** (-x_val / T_half))
                
                x_label = "Thời gian t"
                y_label = "Số hạt nhân còn lại N(t)"
                plot_title = f"Đồ thị phân rã phóng xạ (Chu kỳ T = {T_half})"

            elif "Dao động điều hòa" in preset:
                A = st.number_input("Biên độ A", value=5.0)
                omega = st.number_input("Tần số góc ω (rad/s)", value=2.0)
                phi = st.number_input("Pha ban đầu φ (rad)", value=0.0)
                t_max = st.slider("Thời gian khảo sát tối đa (s)", 1.0, 20.0, 10.0)
                x_val = np.linspace(0, t_max, 500)
                y_val = A * np.cos(omega * x_val + phi)
                x_label = "Thời gian t (s)"
                y_label = "Li độ x"
                plot_title = "Đồ thị Dao động điều hòa x(t)"

            elif "Suất điện động" in preset:
                E0 = st.number_input("Suất điện động cực đại E0 (V)", value=220.0)
                omega = st.number_input("Tần số góc ω (rad/s)", value=3.14)
                t_max = st.slider("Thời gian khảo sát tối đa (s)", 1.0, 20.0, 10.0)
                x_val = np.linspace(0, t_max, 500)
                y_val = E0 * np.sin(omega * x_val)
                x_label = "Thời gian t (s)"
                y_label = "Suất điện động e (V)"
                plot_title = "Đồ thị Suất điện động cảm ứng e(t)"

            else:
                func_str = st.text_input("Nhập biểu thức theo biến x (dùng np.sin, np.cos, np.exp...):", "10 * np.exp(-0.2*x) * np.cos(3*x)")
                x_max = st.slider("Giới hạn trục hoành x tối đa", 1.0, 50.0, 15.0)
                x_val = np.linspace(0, x_max, 500)
                try:
                    y_val = eval(func_str, {"np": np, "x": x_val})
                    y_label = "Giá trị f(x)"
                except Exception as e:
                    st.error(f"Lỗi cú pháp: {e}")
                    y_val = np.zeros_like(x_val)
                    y_label = "Lỗi"
                x_label = "Biến số x"
                plot_title = f"Đồ thị hàm số y = {func_str}"

    with col_plot:
        with st.container(border=True):
            st.subheader("📊 Biểu đồ trực quan")
            fig, ax = plt.subplots(figsize=(8, 4.5))
            
            if "Khí lí tưởng" in preset:
                ax.plot(x_val, y_val, color="#2563eb", linewidth=2.5, label=f"Đường đẳng nhiệt T1 = {T1} K")
                ax.plot(x_val, y_val2, color="#dc2626", linewidth=2.5, linestyle="--", label=f"Đường đẳng nhiệt T2 = {T2} K")
                ax.legend()
            elif "Vật lí nhiệt" in preset:
                ax.plot(x_val, y_val, color="#ea580c", linewidth=2.5, marker="o")
                ax.annotate("Nóng chảy (0°C)", xy=((Q1+Q2)/2, 0), xytext=((Q1+Q2)/2, 15),
                            arrowprops=dict(arrowstyle="->", color="gray"), fontsize=9, ha="center")
                ax.annotate("Sôi / Hóa hơi (100°C)", xy=((Q3+Q4)/2, 100), xytext=((Q3+Q4)/2, 80),
                            arrowprops=dict(arrowstyle="->", color="gray"), fontsize=9, ha="center")
            elif "Vật lí hạt nhân" in preset:
                ax.plot(x_val, y_val, color="#7c3aed", linewidth=2.5, label="Số hạt còn lại N(t)")
                if T_half <= t_max:
                    ax.scatter([T_half], [N0/2], color="#dc2626", zorder=5)
                    ax.vlines(T_half, 0, N0/2, colors="#dc2626", linestyles="dotted")
                    ax.hlines(N0/2, 0, T_half, colors="#dc2626", linestyles="dotted")
                    ax.annotate(f"t = T ({N0/2})", xy=(T_half, N0/2), xytext=(T_half + t_max*0.05, N0/2 + N0*0.05), fontsize=9, color="#dc2626")
                ax.legend()
            else:
                ax.plot(x_val, y_val, color="#1f77b4", linewidth=2.2)

            ax.set_xlabel(x_label, fontsize=11, fontweight="bold")
            ax.set_ylabel(y_label, fontsize=11, fontweight="bold")
            ax.set_title(plot_title, fontsize=12, fontweight="bold", color="#1e293b")
            ax.grid(True, linestyle="--", alpha=0.5)
            ax.axhline(0, color="black", linewidth=0.8)
            st.pyplot(fig)

            # --- NÚT TẢI ẢNH ĐỒ THỊ CHẤT LƯỢNG CAO ---
            buf = io.BytesIO()
            fig.savefig(buf, format="png", dpi=300, bbox_inches="tight")
            st.download_button(
                label="📥 Tải ảnh đồ thị chất lượng cao (.PNG)",
                data=buf.getvalue(),
                file_name="do_thi_vat_li.png",
                mime="image/png",
                use_container_width=True
            )
            plt.close(fig)
# ==========================================
# TAB 5: GÓC PHẢN BIỆN
# ==========================================
with tab5:
    st.header("Góc phản biện & Thảo luận học thuật")
    with st.form("chat_form", clear_on_submit=True):
        c1, c2, c3 = st.columns((1, 1.5, 3.5))
        with c1:
            avatar_choice = st.selectbox(
                "Avatar:",
                ("🧑‍🔬", "🧑‍🚀", "👩‍🏫", "⚛️", "🚀", "🍎", "⚡", "🔭", "🧲", "🪐")
            )
        with c2:
            username = st.text_input("Tên của bạn / Nhóm")
        with c3:
            message = st.text_input("Nội dung câu hỏi hoặc ý kiến phản biện")
        send_btn = st.form_submit_button("Gửi ý kiến")
        
        if send_btn and username and message:
            supabase.table("physics_comments").insert({
                "avatar": avatar_choice,
                "username": username,
                "message": message
            }).execute()
            st.rerun()

    st.divider()
    comments = supabase.table("physics_comments").select("*").order("id", desc=True).limit(50).execute().data
    if comments:
        for c in comments:
            utc_time = datetime.fromisoformat(c["created_at"].replace("Z", "+00:00"))
            vn_time = (utc_time + timedelta(hours=7)).strftime("%d/%m/%Y %H:%M")
            user_avatar = c.get("avatar") or "🧑‍🔬"

            with st.chat_message("user", avatar=user_avatar):
                st.markdown(f"**{c['username']}** • *{vn_time}*")
                st.write(c["message"])
                if is_teacher:
                    if st.button("🗑️ Xóa bình luận", key=f"del_cmt_{c['id']}"):
                        supabase.table("physics_comments").delete().eq("id", c["id"]).execute()
                        st.rerun()
    else:
        st.info("Chưa có thảo luận nào. Hãy đặt câu hỏi mở đầu!")
        
# ==========================================
# TAB 6: KHU VUI CHƠI & MINI GAME VẬT LÍ
# ==========================================

# --- GAME 1: PHÁO THỦ VẬT LÍ (NÉM XIÊN) ---
@st.fragment
def render_physics_game():
    st.subheader("🎯 Pháo Thủ Vật Lí (Căn góc & Lực bắn)")
    st.caption("Vận dụng công thức tầm xa ném xiên L = (v₀² · sin 2α) / g để bắn trúng mục tiêu!")

    if "target_x" not in st.session_state:
        st.session_state.target_x = random.randint(30, 90)
    if "game_score" not in st.session_state:
        st.session_state.game_score = 0

    col_info1, col_info2 = st.columns([2, 1])
    with col_info1:
        st.info(f"🎯 **Mục tiêu hiện tại:** Cách bệ phóng **{st.session_state.target_x} mét** (Bán kính trúng: ±3m)")
    with col_info2:
        st.success(f"🏆 **Điểm của bạn:** {st.session_state.game_score} điểm")

    c1, c2 = st.columns(2)
    with c1:
        v0 = st.slider("🚀 Vận tốc ban đầu v₀ (m/s):", min_value=10, max_value=40, value=25)
    with c2:
        angle = st.slider("📐 Góc bắn α (độ):", min_value=10, max_value=80, value=45)

    col_btn1, col_btn2 = st.columns([1, 1])
    fire = col_btn1.button("🔥 KHAI HỎA!", type="primary", use_container_width=True)
    new_target = col_btn2.button("🔄 Đổi mục tiêu khác", use_container_width=True)

    if new_target:
        st.session_state.target_x = random.randint(30, 95)
        st.rerun(scope="fragment")

    g = 9.8
    rad = np.radians(angle)
    t_flight = (2 * v0 * np.sin(rad)) / g
    t = np.linspace(0, t_flight, num=100)
    x = v0 * np.cos(rad) * t
    y = v0 * np.sin(rad) * t - 0.5 * g * (t ** 2)
    x_land = x[-1]

    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.plot(x, y, color="#3b82f6", linewidth=2.5, label="Quỹ đạo đạn")
    ax.scatter([0], [0], color="#1e293b", s=100, label="Bệ phóng", zorder=5)
    ax.scatter([st.session_state.target_x], [0], color="#ef4444", s=180, marker="X", label="Mục tiêu", zorder=5)
    
    if fire:
        ax.scatter([x_land], [0], color="#f59e0b", s=120, label=f"Điểm rơi ({x_land:.1f}m)", zorder=6)

    ax.axhline(0, color="#64748b", linewidth=1.2)
    ax.set_xlim(-5, 110)
    ax.set_ylim(-2, 45)
    ax.set_xlabel("Tầm xa x (m)")
    ax.set_ylabel("Độ cao y (m)")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(loc="upper right")
    st.pyplot(fig)
    plt.close(fig)

    if fire:
        diff = abs(x_land - st.session_state.target_x)
        if diff <= 3.0:
            st.balloons()
            st.success(f"💥 **TRÚNG HỒNG TÂM!** Đạn rơi ở **{x_land:.1f}m** (Lệch {diff:.1f}m). +10 điểm!")
            st.session_state.game_score += 10
            st.session_state.target_x = random.randint(30, 95)
        elif x_land < st.session_state.target_x:
            st.warning(f"📉 **Hơi non rồi!** Đạn rơi ở **{x_land:.1f}m** (Thiếu {diff:.1f}m nữa mới tới mục tiêu).")
        else:
            st.warning(f"📈 **Bắn lố rồi!** Đạn bay tận **{x_land:.1f}m** (Vượt quá {diff:.1f}m).")


# --- GAME 2: ĐO TỐC ĐỘ PHẢN XẠ ---
import streamlit.components.v1 as components

# --- GAME 2: ĐO TỐC ĐỘ PHẢN XẠ ---
@st.fragment
def render_reaction_game():
    st.subheader("⚡ Đo Tốc Độ Phản Xạ Thần Kinh (Độ chính xác 1ms)")
    st.caption("Liên hệ thực tế: Thời gian phản ứng của người lái xe khi gặp vật cản!")
    
    react_html = '<div id="box" onclick="handleClick()" style="width:100%; height:260px; background:#3b82f6; color:white; border-radius:16px; display:flex; flex-direction:column; align-items:center; justify-content:center; cursor:pointer; user-select:none; font-family:sans-serif; text-align:center; padding:20px; box-sizing:border-box; box-shadow: 0 8px 20px rgba(0,0,0,0.12);"><h2 id="title" style="margin:0 0 10px 0; font-size:28px;">🚦 Bấm vào khung này để bắt đầu</h2><p id="sub" style="margin:0; font-size:16px; opacity:0.95;">Khi khung chuyển sang màu XANH LÁ, hãy bấm thật nhanh!</p></div><script>let state="idle", startTime=0, timer=null, best=null; const box=document.getElementById("box"), title=document.getElementById("title"), sub=document.getElementById("sub"); function handleClick(){ if(state==="idle" || state==="result"){ state="waiting"; box.style.background="#ef4444"; title.innerText="🛑 ĐÈN ĐỎ! Đợi màu xanh..."; sub.innerText="Đừng bấm vội kẻo phạm quy!"; let delay=Math.floor(Math.random()*2500)+1500; timer=setTimeout(()=>{ state="ready"; box.style.background="#22c55e"; title.innerText="🟢 BẤM NGAY!!!"; sub.innerText=""; startTime=performance.now(); }, delay); } else if(state==="waiting"){ clearTimeout(timer); state="result"; box.style.background="#f59e0b"; title.innerText="⚠️ BẤM SỚM RỒI!"; sub.innerText="Đèn chưa xanh mà! Bấm vào đây để thử lại."; } else if(state==="ready"){ let ms=Math.round(performance.now()-startTime); if(best===null || ms<best) best=ms; let dist=((60/3.6)*(ms/1000)).toFixed(2); let rank=ms<200?"🚀 Siêu nhân (Tay đua F1)":(ms<280?"⚡ Rất nhanh":(ms<380?"👍 Bình thường":"🐢 Hơi chậm")); state="result"; box.style.background="#3b82f6"; title.innerText=ms+" ms — "+rank; sub.innerText="Kỷ lục: "+best+" ms | Ở vận tốc 60 km/h, xe đã lao đi "+dist+" mét! (Bấm để chơi lại)"; } }</script>'
    components.html(react_html, height=280)

# --- GAME 3: THỬ THÁCH ĐÚNG / SAI ---
@st.fragment
def render_quiz_game():
    st.subheader("🧠 Thử Thách Đúng / Sai Vật Lí")
    questions = [
        ("Từ thông qua một khung dây kín đạt giá trị lớn nhất khi mặt phẳng khung dây song song với các đường sức từ.", False, "Sai! Khi mặt phẳng khung dây song song với đường sức từ thì không có đường sức nào xuyên qua (Từ thông = 0)."),
        ("Nhiệt độ không độ tuyệt đối (0 K) tương ứng với -273,15°C.", True, "Đúng! Đây là mốc nhiệt độ thấp nhất về mặt lí thuyết."),
        ("Phi hành gia trên trạm vũ trụ lơ lửng là vì ở độ cao đó lực hấp dẫn của Trái Đất bằng 0.", False, "Sai! Trọng lực vẫn còn khá lớn, họ lơ lửng là do trạm vũ trụ và người đang cùng rơi tự do quanh Trái Đất."),
        ("Dòng điện cảm ứng chỉ xuất hiện trong mạch kín khi có sự biến thiên của từ thông qua mạch đó.", True, "Đúng! Nếu từ thông không đổi thì không có dòng điện cảm ứng."),
        ("Áp suất của một lượng khí lí tưởng xác định tỉ lệ nghịch với thể tích khi nhiệt độ không đổi (Định luật Boyle).", True, "Đúng! Công thức p.V = hằng số."),
        ("Trong quá trình nóng chảy của nước đá tinh khiết ở áp suất chuẩn, nhiệt độ của hỗn hợp nước và đá tăng liên tục.", False, "Sai! Trong suốt quá trình nóng chảy, nhiệt độ của nước đá tinh khiết giữ nguyên không đổi ở 0°C."),
        ("Tia phóng xạ Alpha (α) có khả năng đâm xuyên mạnh nhất, có thể xuyên qua lớp chì dày vài cm.", False, "Sai! Tia Gamma (γ) mới đâm xuyên mạnh nhất; tia Alpha bị chặn lại dễ dàng bởi một tờ giấy."),
        ("Khi đun nước trên đỉnh núi cao, nước sẽ sôi ở nhiệt độ thấp hơn 100°C.", True, "Đúng! Lên cao áp suất khí quyển giảm nên nhiệt độ sôi của nước giảm theo.")
    ]
    if "q_idx" not in st.session_state:
        st.session_state.q_idx = 0
        st.session_state.q_streak = 0
        st.session_state.q_feedback = None

    st.caption(f"🔥 Chuỗi trả lời đúng liên tiếp: **{st.session_state.q_streak} câu**")
    q_text, ans, exp = questions[st.session_state.q_idx]
    with st.container(border=True):
        st.markdown(f"#### ❓ {q_text}")

    c1, c2 = st.columns(2)
    if c1.button("✅ ĐÚNG", use_container_width=True):
        if ans is True:
            st.session_state.q_streak += 1
            st.session_state.q_feedback = ("success", f"Chính xác! {exp}")
        else:
            st.session_state.q_streak = 0
            st.session_state.q_feedback = ("error", f"Sai mất rồi! {exp}")
        st.session_state.q_idx = (st.session_state.q_idx + 1) % len(questions)
        st.rerun(scope="fragment")

    if c2.button("❌ SAI", use_container_width=True):
        if ans is False:
            st.session_state.q_streak += 1
            st.session_state.q_feedback = ("success", f"Chính xác! {exp}")
        else:
            st.session_state.q_streak = 0
            st.session_state.q_feedback = ("error", f"Sai mất rồi! {exp}")
        st.session_state.q_idx = (st.session_state.q_idx + 1) % len(questions)
        st.rerun(scope="fragment")

    if st.session_state.q_feedback:
        ftype, fmsg = st.session_state.q_feedback
        if ftype == "success":
            st.success(fmsg)
        else:
            st.error(fmsg)


# --- GIAO DIỆN CHỌN GAME TRONG TAB 6 ---
import streamlit.components.v1 as components

# ==========================================
# TAB 6: PHÒNG THÍ NGHIỆM ẢO VÀ MINI GAME VẬT LÍ 12
# ==========================================

# --- 1. PHÒNG THÍ NGHIỆM CẢM ỨNG ĐIỆN TỪ (HTML5 CANVAS) ---
@st.fragment
def render_faraday_lab():
    st.subheader("🧲 Phòng Thí Nghiệm Ảo: Cảm Ứng Điện Từ (Bài 16)")
    st.caption("Dùng chuột (hoặc ngón tay) kéo thanh nam châm chạy qua chạy lại xuyên qua ống dây để quan sát dòng điện cảm ứng!")
    
    lab_html = '<div style="background:#0f172a; border-radius:16px; padding:16px; color:white; font-family:sans-serif; text-align:center; box-shadow: 0 8px 20px rgba(0,0,0,0.15);"><canvas id="sim" width="760" height="300" style="width:100%; max-width:760px; height:auto; background:#1e293b; border-radius:12px; cursor:grab; touch-action:none;"></canvas><div style="margin-top:10px; font-size:14px; color:#cbd5e1;">💡 <b>Gợi ý quan sát:</b> Kéo nam châm càng nhanh thì từ thông biến thiên càng mạnh &rarr; <b>Đèn càng sáng rực</b> và <b>kim điện kế lệch càng nhiều</b>. Dừng tay lại &rarr; Đèn tắt!</div></div><script>const c=document.getElementById("sim"), ctx=c.getContext("2d"); let magX=140, magY=190, dragging=false, lastX=140, emf=0; function getPos(e){ const r=c.getBoundingClientRect(); const clientX=e.touches?e.touches[0].clientX:e.clientX; return (clientX-r.left)*(c.width/r.width); } c.addEventListener("mousedown", e=>{ dragging=true; c.style.cursor="grabbing"; lastX=getPos(e); }); c.addEventListener("touchstart", e=>{ dragging=true; lastX=getPos(e); }, {passive:true}); window.addEventListener("mouseup", ()=>{ dragging=false; c.style.cursor="grab"; }); window.addEventListener("touchend", ()=>{ dragging=false; }); c.addEventListener("mousemove", e=>{ if(!dragging) return; let x=getPos(e); magX=Math.max(40, Math.min(c.width-180, x-70)); }); c.addEventListener("touchmove", e=>{ if(!dragging) return; let x=getPos(e); magX=Math.max(40, Math.min(c.width-180, x-70)); }, {passive:true}); function draw(){ ctx.clearRect(0,0,c.width,c.height); let vx=magX-lastX; lastX=magX; let dist=(magX+70)-480; let factor=Math.exp(-(dist*dist)/18000); let targetEmf=vx*factor*1.8; emf=emf*0.82+targetEmf*0.18; let brightness=Math.min(1, Math.abs(emf)/18); ctx.strokeStyle="#94a3b8"; ctx.lineWidth=3; ctx.beginPath(); ctx.moveTo(410,190); ctx.lineTo(410,80); ctx.lineTo(550,80); ctx.lineTo(550,190); ctx.stroke(); if(brightness>0.05){ let grad=ctx.createRadialGradient(480,65,5,480,65,65*brightness+15); grad.addColorStop(0,"rgba(253,224,71,"+brightness+")"); grad.addColorStop(1,"rgba(253,224,71,0)"); ctx.fillStyle=grad; ctx.beginPath(); ctx.arc(480,65,80,0,Math.PI*2); ctx.fill(); } ctx.fillStyle=brightness>0.05?"rgba(254,240,138,"+(0.3+brightness*0.7)+")":"#334155"; ctx.beginPath(); ctx.arc(480,65,22,0,Math.PI*2); ctx.fill(); ctx.strokeStyle="#cbd5e1"; ctx.lineWidth=2; ctx.stroke(); ctx.fillStyle="#64748b"; ctx.fillRect(470,84,20,10); ctx.fillStyle="#0f172a"; ctx.beginPath(); ctx.arc(660,110,42,0,Math.PI*2); ctx.fill(); ctx.strokeStyle="#38bdf8"; ctx.lineWidth=3; ctx.stroke(); ctx.fillStyle="#94a3b8"; ctx.font="bold 12px sans-serif"; ctx.fillText("G (mA)",640,142); let angle=Math.max(-1.1, Math.min(1.1, emf*0.06)); ctx.strokeStyle="#ef4444"; ctx.lineWidth=3; ctx.beginPath(); ctx.moveTo(660,115); ctx.lineTo(660+Math.sin(angle)*32, 115-Math.cos(angle)*32); ctx.stroke(); for(let i=0;i<6;i++){ let cx=410+i*24; ctx.strokeStyle="#d97706"; ctx.lineWidth=6; ctx.beginPath(); ctx.ellipse(cx,190,12,48,0,Math.PI*0.5,Math.PI*1.5); ctx.stroke(); } ctx.fillStyle="#ef4444"; ctx.fillRect(magX,magY-22,70,44); ctx.fillStyle="#3b82f6"; ctx.fillRect(magX+70,magY-22,70,44); ctx.strokeStyle="#ffffff"; ctx.lineWidth=2; ctx.strokeRect(magX,magY-22,140,44); ctx.fillStyle="white"; ctx.font="bold 18px sans-serif"; ctx.fillText("N",magX+28,magY+6); ctx.fillText("S",magX+98,magY+6); for(let i=0;i<6;i++){ let cx=410+i*24; ctx.strokeStyle="#f59e0b"; ctx.lineWidth=6; ctx.beginPath(); ctx.ellipse(cx,190,12,48,0,-Math.PI*0.5,Math.PI*0.5); ctx.stroke(); } requestAnimationFrame(draw); } draw();</script>'
    components.html(lab_html, height=365)

# --- 2. GAME PHÁO THỦ VẬT LÍ (NÉM XIÊN) ---
@st.fragment
def render_physics_game():
    st.subheader("🎯 Pháo Thủ Vật Lí (Căn góc & Lực bắn)")
    st.caption("Vận dụng công thức tầm xa ném xiên L = (v0^2 * sin 2a) / g để bắn trúng mục tiêu!")

    if "target_x" not in st.session_state:
        st.session_state.target_x = random.randint(30, 90)
    if "game_score" not in st.session_state:
        st.session_state.game_score = 0

    col_info1, col_info2 = st.columns([2, 1])
    with col_info1:
        st.info(f"🎯 **Mục tiêu hiện tại:** Cách bệ phóng **{st.session_state.target_x} mét** (Bán kính trúng: ±3m)")
    with col_info2:
        st.success(f"🏆 **Điểm của bạn:** {st.session_state.game_score} điểm")

    c1, c2 = st.columns(2)
    with c1:
        v0 = st.slider("🚀 Vận tốc ban đầu v0 (m/s):", min_value=10, max_value=40, value=25)
    with c2:
        angle = st.slider("📐 Góc bắn a (độ):", min_value=10, max_value=80, value=45)

    col_btn1, col_btn2 = st.columns([1, 1])
    fire = col_btn1.button("🔥 KHAI HỎA!", type="primary", use_container_width=True)
    new_target = col_btn2.button("🔄 Đổi mục tiêu khác", use_container_width=True)

    if new_target:
        st.session_state.target_x = random.randint(30, 95)
        st.rerun(scope="fragment")

    g = 9.8
    rad = np.radians(angle)
    t_flight = (2 * v0 * np.sin(rad)) / g
    t = np.linspace(0, t_flight, num=100)
    x = v0 * np.cos(rad) * t
    y = v0 * np.sin(rad) * t - 0.5 * g * (t ** 2)
    x_land = x[-1]

    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.plot(x, y, color="#3b82f6", linewidth=2.5, label="Quỹ đạo đạn")
    ax.scatter([0], [0], color="#1e293b", s=100, label="Bệ phóng", zorder=5)
    ax.scatter([st.session_state.target_x], [0], color="#ef4444", s=180, marker="X", label="Mục tiêu", zorder=5)
    
    if fire:
        ax.scatter([x_land], [0], color="#f59e0b", s=120, label=f"Điểm rơi ({x_land:.1f}m)", zorder=6)

    ax.axhline(0, color="#64748b", linewidth=1.2)
    ax.set_xlim(-5, 110)
    ax.set_ylim(-2, 45)
    ax.set_xlabel("Tầm xa x (m)")
    ax.set_ylabel("Độ cao y (m)")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(loc="upper right")
    st.pyplot(fig)
    plt.close(fig)

    if fire:
        diff = abs(x_land - st.session_state.target_x)
        if diff <= 3.0:
            st.balloons()
            st.success(f"💥 **TRÚNG HỒNG TÂM!** Đạn rơi ở **{x_land:.1f}m** (Lệch {diff:.1f}m). +10 điểm!")
            st.session_state.game_score += 10
            st.session_state.target_x = random.randint(30, 95)
        elif x_land < st.session_state.target_x:
            st.warning(f"📉 **Hơi non rồi!** Đạn rơi ở **{x_land:.1f}m** (Thiếu {diff:.1f}m nữa mới tới mục tiêu).")
        else:
            st.warning(f"📈 **Bắn lố rồi!** Đạn bay tận **{x_land:.1f}m** (Vượt quá {diff:.1f}m).")

# --- 3. GAME ĐO TỐC ĐỘ PHẢN XẠ (1MS) ---
@st.fragment
def render_reaction_game():
    st.subheader("⚡ Đo Tốc Độ Phản Xạ Thần Kinh (Độ chính xác 1ms)")
    st.caption("Liên hệ thực tế: Thời gian phản ứng của người lái xe khi gặp vật cản!")
    
    react_html = '<div id="box" onclick="handleClick()" style="width:100%; height:260px; background:#3b82f6; color:white; border-radius:16px; display:flex; flex-direction:column; align-items:center; justify-content:center; cursor:pointer; user-select:none; font-family:sans-serif; text-align:center; padding:20px; box-sizing:border-box; box-shadow: 0 8px 20px rgba(0,0,0,0.12);"><h2 id="title" style="margin:0 0 10px 0; font-size:28px;">🚦 Bấm vào khung này để bắt đầu</h2><p id="sub" style="margin:0; font-size:16px; opacity:0.95;">Khi khung chuyển sang màu XANH LÁ, hãy bấm thật nhanh!</p></div><script>let state="idle", startTime=0, timer=null, best=null; const box=document.getElementById("box"), title=document.getElementById("title"), sub=document.getElementById("sub"); function handleClick(){ if(state==="idle" || state==="result"){ state="waiting"; box.style.background="#ef4444"; title.innerText="🛑 ĐÈN ĐỎ! Đợi màu xanh..."; sub.innerText="Đừng bấm vội kẻo phạm quy!"; let delay=Math.floor(Math.random()*2500)+1500; timer=setTimeout(()=>{ state="ready"; box.style.background="#22c55e"; title.innerText="🟢 BẤM NGAY!!!"; sub.innerText=""; startTime=performance.now(); }, delay); } else if(state==="waiting"){ clearTimeout(timer); state="result"; box.style.background="#f59e0b"; title.innerText="⚠️ BẤM SỚM RỒI!"; sub.innerText="Đèn chưa xanh mà! Bấm vào đây để thử lại."; } else if(state==="ready"){ let ms=Math.round(performance.now()-startTime); if(best===null || ms<best) best=ms; let dist=((60/3.6)*(ms/1000)).toFixed(2); let rank=ms<200?"🚀 Siêu nhân (Tay đua F1)":(ms<280?"⚡ Rất nhanh":(ms<380?"👍 Bình thường":"🐢 Hơi chậm")); state="result"; box.style.background="#3b82f6"; title.innerText=ms+" ms — "+rank; sub.innerText="Kỷ lục: "+best+" ms | Ở vận tốc 60 km/h, xe đã lao đi "+dist+" mét! (Bấm để chơi lại)"; } }</script>'
    components.html(react_html, height=280)
# --- 4. GAME LÒ PHẢN ỨNG HẠT NHÂN (VẬT LÍ 12) ---
@st.fragment
def render_nuclear_game():
    st.subheader("☢️ Lò Phản Ứng Hạt Nhân (Cân bằng phương trình phóng xạ)")
    st.caption("Áp dụng định luật bảo toàn số khối A và điện tích Z để tìm hạt nhân con X!")

    reactions = [
        {"eq": "U(238, 92)  ->  He(4, 2) [tia alpha]  +  X(A, Z)", "ans": "A = 234, Z = 90", "opts": ["A = 234, Z = 90", "A = 236, Z = 90", "A = 234, Z = 94"], "exp": "Bảo toàn số khối: 238 - 4 = 234. Bảo toàn điện tích: 92 - 2 = 90 (Thori)."},
        {"eq": "C(14, 6)  ->  e(0, -1) [tia beta-]  +  X(A, Z)", "ans": "A = 14, Z = 7", "opts": ["A = 14, Z = 5", "A = 14, Z = 7", "A = 13, Z = 7"], "exp": "Phóng xạ beta- giữ nguyên số khối A = 14 và tăng Z lên 1 đơn vị: 6 - (-1) = 7 (Nitơ)."},
        {"eq": "Ra(226, 88)  ->  He(4, 2) [tia alpha]  +  X(A, Z)", "ans": "A = 222, Z = 86", "opts": ["A = 222, Z = 86", "A = 222, Z = 90", "A = 224, Z = 86"], "exp": "A = 226 - 4 = 222; Z = 88 - 2 = 86 (Radon)."},
        {"eq": "Na(24, 11)  ->  e(0, -1) [tia beta-]  +  X(A, Z)", "ans": "A = 24, Z = 12", "opts": ["A = 24, Z = 10", "A = 24, Z = 12", "A = 23, Z = 12"], "exp": "A = 24 - 0 = 24; Z = 11 - (-1) = 12 (Magie)."},
        {"eq": "C(11, 6)  ->  e(0, +1) [tia beta+]  +  X(A, Z)", "ans": "A = 11, Z = 5", "opts": ["A = 11, Z = 7", "A = 11, Z = 5", "A = 10, Z = 5"], "exp": "Phóng xạ beta+ giữ nguyên A = 11 và giảm Z đi 1 đơn vị: 6 - 1 = 5 (Bo)."}
    ]

    if "nuc_idx" not in st.session_state:
        st.session_state.nuc_idx = 0
        st.session_state.nuc_power = 50
        st.session_state.nuc_msg = None

    st.progress(st.session_state.nuc_power / 100, text=f"⚡ Mức năng lượng lò phản ứng: {st.session_state.nuc_power}%")
    item = reactions[st.session_state.nuc_idx]

    with st.container(border=True):
        st.markdown(f"### ⚛️ Phương trình: `{item['eq']}`")

    cols = st.columns(3)
    for idx, opt in enumerate(item["opts"]):
        if cols[idx].button(opt, key=f"nuc_opt_{idx}", use_container_width=True):
            if opt == item["ans"]:
                st.session_state.nuc_power = min(100, st.session_state.nuc_power + 20)
                st.session_state.nuc_msg = ("success", f"Chính xác! +20% năng lượng. {item['exp']}")
            else:
                st.session_state.nuc_power = max(10, st.session_state.nuc_power - 15)
                st.session_state.nuc_msg = ("error", f"Sai mất rồi! -15% năng lượng. {item['exp']}")
            st.session_state.nuc_idx = (st.session_state.nuc_idx + 1) % len(reactions)
            st.rerun(scope="fragment")

    if st.session_state.nuc_msg:
        mtype, mtext = st.session_state.nuc_msg
        if mtype == "success":
            st.success(mtext)
            if st.session_state.nuc_power == 100:
                st.balloons()
                st.info("🎉 **CHÚC MỪNG!** Bạn đã nạp đầy 100% năng lượng cho Lò Phản Ứng Hạt Nhân!")
        else:
            st.error(mtext)
# --- 5. GAME THỬ THÁCH BÌNH KHÍ LÍ TƯỞNG (VẬT LÍ 12 - ĐỊNH LUẬT CHARLES) ---
@st.fragment
def render_gas_game():
    st.subheader("🎛️ Phòng Thí Nghiệm Ảo: Máy Phát Điện Xoay Chiều (Vật lí 12)")
    st.caption("Dùng chuột (hoặc ngón tay) xoay tay quay khung dây trong từ trường để tạo ra dòng điện xoay chiều hình Sin!")

    ac_html = '<div style="background:#0f172a; border-radius:16px; padding:16px; color:white; font-family:sans-serif; text-align:center; box-shadow: 0 8px 20px rgba(0,0,0,0.15);"><canvas id="accanvas" width="760" height="300" style="width:100%; max-width:760px; height:auto; background:#1e293b; border-radius:12px; cursor:grab; touch-action:none;"></canvas><div style="margin-top:10px; font-size:14px; color:#cbd5e1;">💡 <b>Gợi ý quan sát:</b> Xoay tay quay tròn đều ở bên trái &rarr; Khung dây quay cắt đường sức từ tạo ra <b>đồ thị hình Sin</b> và làm <b>bóng đèn nhấp nháy</b> theo chu kỳ!</div></div><script>const ac=document.getElementById("accanvas"), actx=ac.getContext("2d"); let theta=0, omega=0, draggingAC=false, lastAng=0, wave=[]; const cx=180, cy=165; function getAng(e){ const r=ac.getBoundingClientRect(); const mx=(e.touches?e.touches[0].clientX:e.clientX)-r.left; const my=(e.touches?e.touches[0].clientY:e.clientY)-r.top; return Math.atan2(my*(ac.height/r.height)-cy, mx*(ac.width/r.width)-cx); } ac.addEventListener("mousedown", e=>{ draggingAC=true; ac.style.cursor="grabbing"; lastAng=getAng(e); }); ac.addEventListener("touchstart", e=>{ draggingAC=true; lastAng=getAng(e); }, {passive:true}); window.addEventListener("mouseup", ()=>{ draggingAC=false; ac.style.cursor="grab"; }); window.addEventListener("touchend", ()=>{ draggingAC=false; }); ac.addEventListener("mousemove", e=>{ if(!draggingAC) return; let a=getAng(e); let da=a-lastAng; if(da>Math.PI) da-=2*Math.PI; if(da<-Math.PI) da+=2*Math.PI; theta+=da; omega=omega*0.6+da*0.4; lastAng=a; }); ac.addEventListener("touchmove", e=>{ if(!draggingAC) return; let a=getAng(e); let da=a-lastAng; if(da>Math.PI) da-=2*Math.PI; if(da<-Math.PI) da+=2*Math.PI; theta+=da; omega=omega*0.6+da*0.4; lastAng=a; }, {passive:true}); function drawAC(){ actx.clearRect(0,0,ac.width,ac.height); if(!draggingAC){ theta+=omega; omega*=0.985; if(Math.abs(omega)<0.002) omega=0; } let emf=Math.sin(theta)*omega*280; emf=Math.max(-95, Math.min(95, emf)); wave.push(emf); if(wave.length>360) wave.shift(); actx.fillStyle="#ef4444"; actx.fillRect(35,110,45,110); actx.fillStyle="#3b82f6"; actx.fillRect(280,110,45,110); actx.fillStyle="white"; actx.font="bold 20px sans-serif"; actx.fillText("N",50,172); actx.fillText("S",296,172); actx.strokeStyle="rgba(148,163,184,0.25)"; actx.lineWidth=1.5; for(let y=125;y<=205;y+=20){ actx.beginPath(); actx.moveTo(85,y); actx.lineTo(275,y); actx.stroke(); } let h=Math.cos(theta)*45; actx.strokeStyle="#f59e0b"; actx.lineWidth=5; actx.strokeRect(cx-65, cy-Math.abs(h), 130, Math.abs(h)*2+2); actx.strokeStyle="#cbd5e1"; actx.lineWidth=3; actx.beginPath(); actx.moveTo(cx,cy); let hx=cx+Math.cos(theta)*60, hy=cy+Math.sin(theta)*60; actx.lineTo(hx,hy); actx.stroke(); actx.fillStyle="#22c55e"; actx.beginPath(); actx.arc(hx,hy,11,0,Math.PI*2); actx.fill(); actx.fillStyle="#cbd5e1"; actx.font="12px sans-serif"; actx.fillText("↻ Kéo chấm xanh để quay", 110, 265); let bright=Math.min(1, Math.abs(emf)/75); actx.fillStyle=bright>0.05?"rgba(253,224,71,"+(0.25+bright*0.75)+")":"#334155"; actx.beginPath(); actx.arc(180,52,20,0,Math.PI*2); actx.fill(); actx.strokeStyle="#94a3b8"; actx.lineWidth=2; actx.stroke(); actx.fillStyle="#0f172a"; actx.fillRect(365,45,370,210); actx.strokeStyle="#334155"; actx.strokeRect(365,45,370,210); actx.strokeStyle="#475569"; actx.beginPath(); actx.moveTo(365,150); actx.lineTo(735,150); actx.stroke(); actx.strokeStyle="#38bdf8"; actx.lineWidth=2.5; actx.beginPath(); for(let i=0;i<wave.length;i++){ let wx=370+i, wy=150-wave[i]; if(i===0) actx.moveTo(wx,wy); else actx.lineTo(wx,wy); } actx.stroke(); actx.fillStyle="#94a3b8"; actx.font="bold 12px sans-serif"; actx.fillText("Đồ thị suất điện động xoay chiều e(t)", 380, 68); requestAnimationFrame(drawAC); } drawAC();</script>'
    components.html(ac_html, height=365)
    
@st.fragment
def render_gas_canvas():
    st.subheader("🧪 Phòng Thí Nghiệm Ảo: Chuyển Động Nhiệt & Áp Suất Khí (Vật lí 12)")
    st.caption("Kéo thanh pít-tông lên/xuống để thay đổi thể tích V, hoặc bấm nút đun nóng/làm lạnh để quan sát tốc độ phân tử khí!")

    gas_html = '<div style="background:#0f172a; border-radius:16px; padding:16px; color:white; font-family:sans-serif; text-align:center; box-shadow: 0 8px 20px rgba(0,0,0,0.15);"><canvas id="gcanvas" width="760" height="310" style="width:100%; max-width:760px; height:auto; background:#1e293b; border-radius:12px; cursor:ns-resize; touch-action:none;"></canvas><div style="margin-top:12px; display:flex; gap:10px; justify-content:center; flex-wrap:wrap;"><button onclick="heat(1.25)" style="background:#ef4444; color:white; border:none; padding:10px 18px; border-radius:10px; font-weight:bold; cursor:pointer;">🔥 Đun nóng (+Nhiệt)</button><button onclick="heat(0.8)" style="background:#3b82f6; color:white; border:none; padding:10px 18px; border-radius:10px; font-weight:bold; cursor:pointer;">❄️ Làm lạnh (-Nhiệt)</button><button onclick="resetGas()" style="background:#475569; color:white; border:none; padding:10px 18px; border-radius:10px; font-weight:bold; cursor:pointer;">🔄 Đặt lại</button></div></div><script>const gc=document.getElementById("gcanvas"), gctx=gc.getContext("2d"); let pistonY=110, draggingP=false, speedMult=1.0, exploded=false; const leftX=240, rightX=520, botY=275; let parts=[]; function initParts(){ parts=[]; for(let i=0;i<45;i++){ let a=Math.random()*Math.PI*2; parts.push({x:leftX+15+Math.random()*(rightX-leftX-30), y:pistonY+25+Math.random()*(botY-pistonY-35), vx:Math.cos(a)*2.5, vy:Math.sin(a)*2.5}); } } initParts(); function getY(e){ const r=gc.getBoundingClientRect(); const cy=e.touches?e.touches[0].clientY:e.clientY; return (cy-r.top)*(gc.height/r.height); } gc.addEventListener("mousedown", e=>{ if(!exploded){ draggingP=true; } }); gc.addEventListener("touchstart", e=>{ if(!exploded){ draggingP=true; } }, {passive:true}); window.addEventListener("mouseup", ()=>{ draggingP=false; }); window.addEventListener("touchend", ()=>{ draggingP=false; }); gc.addEventListener("mousemove", e=>{ if(!draggingP || exploded) return; pistonY=Math.max(55, Math.min(215, getY(e))); }); gc.addEventListener("touchmove", e=>{ if(!draggingP || exploded) return; pistonY=Math.max(55, Math.min(215, getY(e))); }, {passive:true}); function heat(f){ if(exploded) return; speedMult=Math.max(0.4, Math.min(3.2, speedMult*f)); } function resetGas(){ pistonY=110; speedMult=1.0; exploded=false; initParts(); } function loop(){ gctx.clearRect(0,0,gc.width,gc.height); let vol=Math.round((botY-pistonY)*0.5); let temp=Math.round(300*speedMult*speedMult); let press=+( (temp/300)*(82/vol) ).toFixed(2); if(press>4.5 && !exploded){ exploded=true; draggingP=false; } if(exploded){ pistonY=Math.max(-60, pistonY-8); } gctx.strokeStyle="#94a3b8"; gctx.lineWidth=5; gctx.beginPath(); gctx.moveTo(leftX,45); gctx.lineTo(leftX,botY); gctx.lineTo(rightX,botY); gctx.lineTo(rightX,45); gctx.stroke(); gctx.fillStyle=exploded?"#ef4444":"#64748b"; gctx.fillRect(leftX+3, pistonY-14, rightX-leftX-6, 14); gctx.fillRect((leftX+rightX)/2-6, pistonY-55, 12, 41); gctx.fillStyle="#cbd5e1"; gctx.font="bold 12px sans-serif"; gctx.fillText(exploded?"💥 NỔ NẮP!":"↕ Kéo pít-tông", rightX+15, pistonY); let col=speedMult>1.6?"#f87171":(speedMult>1.15?"#fbbf24":"#38bdf8"); gctx.fillStyle=col; for(let p of parts){ p.x+=p.vx*speedMult; p.y+=p.vy*speedMult; if(p.x<leftX+8){ p.x=leftX+8; p.vx*=-1; } if(p.x>rightX-8){ p.x=rightX-8; p.vx*=-1; } if(p.y>botY-8){ p.y=botY-8; p.vy*=-1; } if(!exploded && p.y<pistonY+6){ p.y=pistonY+6; p.vy=Math.abs(p.vy); } if(exploded && p.y<-20){ p.y=botY-10; } gctx.beginPath(); gctx.arc(p.x, p.y, 5, 0, Math.PI*2); gctx.fill(); } gctx.fillStyle="#1e293b"; gctx.fillRect(15, 50, 195, 150); gctx.strokeStyle="#334155"; gctx.lineWidth=2; gctx.strokeRect(15, 50, 195, 150); gctx.fillStyle="#e2e8f0"; gctx.font="bold 14px sans-serif"; gctx.fillText("📊 THÔNG SỐ KHÍ", 30, 78); gctx.fillStyle="#38bdf8"; gctx.fillText("Thể tích V: "+vol+" Lít", 30, 108); gctx.fillStyle="#fbbf24"; gctx.fillText("Nhiệt độ T: "+temp+" K", 30, 138); gctx.fillStyle=press>3.5?"#ef4444":"#4ade80"; gctx.fillText("Áp suất p: "+press+" atm", 30, 168); gctx.fillStyle="#94a3b8"; gctx.font="11px sans-serif"; gctx.fillText("(Giới hạn nổ: 4.50 atm)", 30, 188); requestAnimationFrame(loop); } loop();</script>'
    components.html(gas_html, height=380)

# --- GIAO DIỆN CHỌN CHẾ ĐỘ TRONG TAB 6 ---
with tab6:
    st.header("🎮 Phòng Thí Nghiệm Ảo & Mini Game Vật Lí 12")
    game_choice = st.radio(
        "Chọn mô phỏng hoặc trò chơi bạn muốn trải nghiệm:",
        [
            "🧲 Thí nghiệm Cảm ứng điện từ",
            "🧪 Xi-lanh Khí Lí Tưởng (Tương tác)",
            "🎛️ Máy Phát Điện Xoay Chiều (Tương tác)",
            "🎯 Pháo Thủ Ném Xiên",
            "⚡ Đo Phản Xạ (1ms)",
            "☢️ Lò Phản Ứng Hạt Nhân"
        ],
        horizontal=True
    )
    st.divider()
    
    if "Cảm ứng" in game_choice:
        render_faraday_lab()
    elif "Xi-lanh" in game_choice:
        render_gas_canvas()
    elif "Máy Phát Điện" in game_choice:
        render_gas_game()
    elif "Pháo Thủ" in game_choice:
        render_physics_game()
    elif "Phản Xạ" in game_choice:
        render_reaction_game()
    else:
        render_nuclear_game()

import streamlit.components.v1 as components

# --- LINH VẬT TRỢ LÝ ẢO GÓC MÀN HÌNH (GIỐNG BONG BÓNG MESSENGER) ---
mascot_html = """
<script>
const parentDoc = window.parent.document;
if (!parentDoc.getElementById("phys-mascot-wrap")) {
    const wrap = parentDoc.createElement("div");
    wrap.id = "phys-mascot-wrap";
    wrap.innerHTML = `
        <style>
            @keyframes floatMascot { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-6px); } }
            #mascot-btn { position: fixed; bottom: 22px; right: 22px; width: 58px; height: 58px; border-radius: 50%; background: linear-gradient(135deg, #3b82f6, #8b5cf6); color: white; font-size: 28px; border: 3px solid white; box-shadow: 0 6px 18px rgba(59,130,246,0.45); cursor: pointer; z-index: 99999; display: flex; align-items: center; justify-content: center; animation: floatMascot 2.8s ease-in-out infinite; transition: transform 0.2s; }
            #mascot-btn:hover { transform: scale(1.1); }
            #mascot-box { position: fixed; bottom: 92px; right: 22px; width: 290px; background: white; border-radius: 18px; box-shadow: 0 10px 30px rgba(0,0,0,0.18); border: 1px solid #e2e8f0; z-index: 99999; font-family: sans-serif; display: none; overflow: hidden; }
            #mascot-head { background: linear-gradient(135deg, #3b82f6, #6366f1); color: white; padding: 12px 16px; font-weight: bold; font-size: 14px; display: flex; justify-content: space-between; align-items: center; }
            #mascot-body { padding: 14px; font-size: 13px; color: #334155; line-height: 1.5; }
            .m-chip { display: inline-block; background: #eff6ff; color: #2563eb; border: 1px solid #bfdbfe; padding: 5px 10px; border-radius: 12px; font-size: 12px; font-weight: 600; margin: 4px 4px 0 0; cursor: pointer; }
            .m-chip:hover { background: #dbeafe; }
        </style>
        <div id="mascot-box">
            <div id="mascot-head">
                <span>⚛️ Bé Nguyên Tử • Trợ lí Vật lí</span>
                <span id="mascot-close" style="cursor:pointer; font-size:16px;">✕</span>
            </div>
            <div id="mascot-body">
                <div id="mascot-msg">Chào bạn! Mình là linh vật của lớp. Bạn cần mình chỉ đường hay bật mí mẹo gì nào? 👇</div>
                <div style="margin-top:10px; border-top:1px dashed #e2e8f0; padding-top:8px;">
                    <span class="m-chip" onclick="askMascot(1)">🎬 Cách nộp video</span>
                    <span class="m-chip" onclick="askMascot(2)">🎮 Chơi gì vui?</span>
                    <span class="m-chip" onclick="askMascot(3)">🔐 Mật mã bí mật</span>
                    <span class="m-chip" onclick="askMascot(4)">💡 Mẹo học Lí 12</span>
                </div>
            </div>
        </div>
        <button id="mascot-btn" title="Hỏi Bé Nguyên Tử">⚛️</button>
    `;
    parentDoc.body.appendChild(wrap);

    const btn = parentDoc.getElementById("mascot-btn");
    const box = parentDoc.getElementById("mascot-box");
    const close = parentDoc.getElementById("mascot-close");
    const msg = parentDoc.getElementById("mascot-msg");

    btn.onclick = () => { box.style.display = (box.style.display === "block") ? "none" : "block"; };
    close.onclick = () => { box.style.display = "none"; };

    window.parent.askMascot = (id) => {
        if (id === 1) msg.innerHTML = "🎬 Vào tab <b>Video nhóm</b> &rarr; mở mục <b>Tải video của nhóm lên web</b>. Nhớ video dưới <b>5 phút</b> và nhẹ hơn <b>90MB</b> nhé!";
        if (id === 2) msg.innerHTML = "🎮 Sang tab <b>Vận dụng & Thử thách</b> ở cuối cùng! Có 3 phòng thí nghiệm kéo thả tương tác cực cuốn đang chờ bạn đó!";
        if (id === 3) msg.innerHTML = "🔐 Mở thanh công cụ bên trái (Sidebar), kéo xuống ô <b>Khu vực Bí mật</b> và nhập thử chữ <b>newton</b>, <b>e=mc2</b> hoặc <b>tulip</b> xem điều kỳ diệu nhé!";
        if (id === 4) msg.innerHTML = "💡 Nhớ đổi nhiệt độ sang <b>Kelvin (T = t°C + 273)</b> trước khi thay vào công thức Khí lí tưởng kẻo bị bẫy nha!";
    };
}
</script>
"""
components.html(mascot_html, height=0, width=0)


# ==========================================
# CHÂN TRANG (FOOTER)
# ==========================================
st.markdown("""
<div style="margin-top: 40px; padding: 20px; background: rgba(255, 255, 255, 0.75); border-radius: 18px; border: 1px solid #e2e8f0; text-align: center; color: #475569; font-size: 14px;">
    <div style="font-weight: 700; color: #1e293b; font-size: 15px; margin-bottom: 4px;">⚛️ KHÔNG GIAN HỌC TẬP & NGHIÊN CỨU VẬT LÍ 12</div>
    <div>Phát triển bởi <b>Minh Quân</b> &nbsp;•&nbsp; Đội ngũ Kiểm thử: <b>Thu Diên, Thiện Hạo & Hoàng Anh</b></div>
    <div style="font-size: 12px; color: #64748b; margin-top: 6px;">Vận hành trên nền tảng Streamlit • Cloudinary Media CDN • Supabase Database</div>
</div>
""", unsafe_allow_html=True)

