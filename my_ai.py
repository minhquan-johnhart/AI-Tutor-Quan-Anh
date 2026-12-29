import streamlit as st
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

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📚 Lý thuyết", 
    "📝 Luyện tập (.TXT)",
    "🎬 Video nhóm", 
    "📈 Vẽ đồ thị", 
    "💬 Góc phản biện",
    "🎮 Mini Game"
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
        for item in lessons:
            with st.container(border=True):
                st.subheader(item["title"])
                st.markdown(item["content"])
                if is_teacher:
                    if st.button("🗑️ Xóa bài lý thuyết này", key=f"del_les_{item['id']}"):
                        supabase.table("physics_lessons").delete().eq("id", item["id"]).execute()
                        st.rerun()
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
        st.subheader(vid["title"])
        st.caption(f"Nhóm: **{vid['group_name']}** • Đăng lúc: {vid['created_at'][:10]}")
        if vid.get("description"):
            st.write(vid["description"])

        # Chặn tải trước video để tiết kiệm băng thông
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
                    # Nếu video cũ nằm trên Supabase thì xóa khỏi Supabase Storage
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
            uploaded_file = st.file_uploader("Chọn file video (MP4, MOV, AVI - Tối đa 35MB)", type=["mp4", "mov", "avi"])
            sub_vid = st.form_submit_button("Tải video lên")
            
            if sub_vid:
                if not group_name or not vid_title or not uploaded_file:
                    st.warning("Vui lòng nhập tên nhóm, tiêu đề và chọn file video!")
                else:
                    with st.spinner("Đang tải video lên hệ thống..."):
                        try:
                            CLOUD_NAME = "vrcokomn"
                            UPLOAD_PRESET = "videos"

                            upload_url = f"https://cloudinary.com{CLOUD_NAME}/video/upload"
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
        cols = st.columns(2)
        for idx, vid in enumerate(videos):
            with cols[idx % 2]:
                render_video_card(vid, is_teacher)
    else:
        st.info("Chưa có nhóm nào nộp video.")

# ==========================================
# TAB 4: VẼ ĐỒ THỊ VẬT LÍ (ĐA CHUYÊN ĐỀ + THẺ CARD NỔI)
# ==========================================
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
                
                x_val = np.linspace(1.0, V_max, 400) # Thể tích V (Lít) -> đổi ra m^3 nhân 1e-3
                R = 8.31
                y_val = (n_mol * R * T1) / (x_val * 1e-3) / 1e5 # Áp suất tính theo atm/bar (10^5 Pa)
                y_val2 = (n_mol * R * T2) / (x_val * 1e-3) / 1e5
                
                x_label = "Thể tích V (Lít)"
                y_label = "Áp suất p (×10⁵ Pa)"
                plot_title = "Đường đẳng nhiệt trong hệ tọa độ (p - V)"

            elif "Vật lí nhiệt" in preset:
                m_kg = st.number_input("Khối lượng nước đá m (kg)", min_value=0.1, value=1.0, step=0.1)
                t_start = st.slider("Nhiệt độ ban đầu của nước đá (°C)", -40, -5, -20)
                
                # Các hằng số nhiệt của nước: c_đá = 2100, lambda = 3.34e5, c_nước = 4180, L = 2.26e6
                Q1 = m_kg * 2100 * (0 - t_start) / 1000 # kJ
                Q2 = Q1 + (m_kg * 334) # kJ (nóng chảy xong)
                Q3 = Q2 + (m_kg * 4180 * 100) / 1000 # kJ (đạt 100°C)
                Q4 = Q3 + (m_kg * 2260) # kJ (hóa hơi hoàn toàn)
                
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
                # Đánh dấu điểm tại t = T_half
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
@st.fragment
def render_reaction_game():
    st.subheader("⚡ Đo Tốc Độ Phản Xạ Thần Kinh")
    st.caption("Liên hệ thực tế: Thời gian phản ứng của người lái xe khi gặp vật cản!")

    if "react_state" not in st.session_state:
        st.session_state.react_state = "idle"
    if "best_react" not in st.session_state:
        st.session_state.best_react = None

    if st.session_state.best_react:
        st.success(f"🏅 Kỷ lục nhanh nhất của bạn: **{st.session_state.best_react} ms**")

    if st.session_state.react_state == "idle":
        st.info("Bấm **Bắt đầu thử thách**, đợi màn hình chuyển sang **XANH LÁ** thì bấm **CHỐT NGAY!** thật nhanh.")
        if st.button("🚦 Bắt đầu thử thách", type="primary", use_container_width=True):
            st.session_state.react_state = "waiting"
            st.rerun(scope="fragment")

    elif st.session_state.react_state == "waiting":
        st.warning("🛑 ĐÈN ĐỎ! Đừng bấm vội, hãy tập trung...")
        time.sleep(random.uniform(1.5, 4.0))
        st.session_state.start_time = time.time()
        st.session_state.react_state = "ready"
        st.rerun(scope="fragment")

    elif st.session_state.react_state == "ready":
        st.success("🟢 ĐÈN XANH RỒI! BẤM NGAY!!!")
        if st.button("⚡ CHỐT NGAY!", type="primary", use_container_width=True):
            react_ms = int((time.time() - st.session_state.start_time) * 1000)
            st.session_state.last_react = react_ms
            if st.session_state.best_react is None or react_ms < st.session_state.best_react:
                st.session_state.best_react = react_ms
            st.session_state.react_state = "result"
            st.rerun(scope="fragment")

    elif st.session_state.react_state == "result":
        ms = st.session_state.last_react
        dist_m = round((60 / 3.6) * (ms / 1000), 2)
        if ms < 220:
            rank = "🚀 Phản xạ siêu phàm (Cỡ tay đua F1)!"
        elif ms < 320:
            rank = "⚡ Phản xạ rất nhanh!"
        elif ms < 450:
            rank = "👍 Tốc độ bình thường."
        else:
            rank = "🐢 Hơi chậm rồi, thử lại nhé!"

        st.metric("Thời gian phản xạ của bạn", f"{ms} ms", rank)
        st.info(f"🚗 **Góc Vật lí:** Nếu đang chạy xe máy ở tốc độ **60 km/h**, trong lúc bạn chưa kịp bóp phanh, xe đã lao đi thêm được **{dist_m} mét**!")
        if st.button("🔄 Chơi lại lần nữa", use_container_width=True):
            st.session_state.react_state = "idle"
            st.rerun(scope="fragment")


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
with tab6:
    st.header("🎮 Khu Vui Chơi & Thử Thách Vật Lí")
    game_choice = st.radio(
        "Chọn trò chơi bạn muốn thử sức:",
        [
            "🎯 Pháo Thủ Vật Lí (Ném xiên)", 
            "⚡ Đo Tốc Độ Phản Xạ", 
            "🧠 Thử Thách Đúng / Sai"
        ],
        horizontal=True
    )
    st.divider()
    
    if "Pháo Thủ" in game_choice:
        render_physics_game()
    elif "Phản Xạ" in game_choice:
        render_reaction_game()
    else:
        render_quiz_game()

