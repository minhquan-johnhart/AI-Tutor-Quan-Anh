import streamlit as st
from supabase import create_client, Client
import numpy as np
import matplotlib.pyplot as plt
import time
import requests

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
        padding: 12px !important;
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.06) !important;
        border: 1px solid #e2e8f0 !important;
        border-top: 5px solid #6366f1 !important;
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
# --- EASTER EGG & CHẾ ĐỘ QUẢN TRỊ (ADMIN) ---
with st.sidebar:
    st.markdown("### 🔐 Khu vực Bí mật")
    secret_code = st.text_input("Nhập mật mã khám phá / Quản trị:", type="password", placeholder="Gợi ý: e=mc2...")
    
    # Kiểm tra quyền Admin (Bạn tự đổi mật khẩu này theo ý muốn)
    is_admin = (secret_code.strip().lower() == "admin2026")
    if is_admin:
        st.success("🔓 Đã bật chế độ Quản trị viên (Có thể xóa video)!")

    # Kiểm tra Easter Egg (Mưa Vật lí rơi như tuyết)
    if secret_code.strip().lower() in ["e=mc2", "vatli", "newton", "admin2026"]:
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
if "liked_videos" not in st.session_state:
    st.session_state.liked_videos = set()
if "rated_videos" not in st.session_state:
    st.session_state.rated_videos = set()

# 5 Tab chức năng chính
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📚 Lý thuyết", 
    "📝 Luyện tập (.TXT)",
    "🎬 Video nhóm", 
    "📈 Vẽ đồ thị", 
    "💬 Góc phản biện"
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
                            storage_name = f"txt_{int(time.time())}_{txt_file.name}"
                            file_bytes = txt_file.read()
                            supabase.storage.from_("group-videos").upload(
                                path=storage_name,
                                file=file_bytes,
                                file_options={"content-type": "text/plain;charset=UTF-8"}
                            )
                            public_url = supabase.storage.from_("GROUPS-").get_public_url(storage_name)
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
                c1, c2 = st.columns([3, 1])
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
    else:
        st.info("Chưa có file bài tập nào được đăng tải.")
# ==========================================
# TAB 3: VIDEO CỦA NHÓM (UPLOAD + TIM + SAO)
# ==========================================
with tab3:
    st.header("Sản phẩm & Video thí nghiệm của nhóm")
    st.write("🔗 URL đang dùng:", st.secrets["SUPABASE_URL"])
    try:
        st.write("📦 Các Bucket tìm thấy:", [b.name for b in supabase.storage.list_buckets()])
    except Exception as e:
        st.write("⚠️ Lỗi list_buckets:", e)
    with st.expander("➕ Tải video của nhóm lên web"):
        with st.form("upload_video_form", clear_on_submit=True):
            group_name = st.text_input("Tên nhóm / Thành viên thực hiện")
            vid_title = st.text_input("Tên thí nghiệm / Chủ đề video")
            vid_desc = st.text_area("Mô tả ngắn gọn nội dung / kết quả thí nghiệm")
            uploaded_file = st.file_uploader("Chọn file video (MP4, MOV, AVI - Tối đa 50MB)", type=["mp4", "mov", "avi"])
            sub_vid = st.form_submit_button("Tải video lên")
            
            if sub_vid:
                if not group_name or not vid_title or not uploaded_file:
                    st.warning("Vui lòng nhập tên nhóm, tiêu đề và chọn file video!")
                else:
                    with st.spinner("Đang tải video lên hệ thống..."):
                        try:
                            file_name = f"vid_{int(time.time())}_{uploaded_file.name}"
                            file_bytes = uploaded_file.read()
                            supabase.storage.from_("group-").upload(
                                path=file_name,
                                file=file_bytes,
                                file_options={"content-type": uploaded_file.type}
                            )
                            public_url = supabase.storage.from_("GROUPS-").get_public_url(file_name)
                            supabase.table("physics_videos").insert({
                                "group_name": group_name,
                                "title": vid_title,
                                "description": vid_desc,
                                "video_url": public_url
                            }).execute()
                            st.success("Tải video lên thành công!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Lỗi tải video: {e}")

    st.divider()
    videos = supabase.table("physics_videos").select("*").order("id", desc=True).execute().data
    if videos:
        cols = st.columns(2)
        for idx, vid in enumerate(videos):
            vid_id = vid["id"]
            likes = vid.get("likes") or 0
            total_stars = vid.get("total_stars") or 0
            rating_count = vid.get("rating_count") or 0
            avg_star = round(total_stars / rating_count, 1) if rating_count > 0 else 0.0

            with cols[idx % 2]:
                with st.container(border=True):
                    st.subheader(vid["title"])
                    st.caption(f"Nhóm: **{vid['group_name']}** • Đăng lúc: {vid['created_at'][:10]}")
                    if vid.get("description"):
                        st.write(vid["description"])
                    st.video(vid["video_url"])
                    
                    col_like, col_star_info = st.columns([1, 1.5])
                    with col_like:
                        is_liked = vid_id in st.session_state.liked_videos
                        btn_label = f"❤️ Đã thích ({likes})" if is_liked else f"🤍 Thả tim ({likes})"
                        if st.button(btn_label, key=f"like_{vid_id}", disabled=is_liked, use_container_width=True):
                            supabase.table("physics_videos").update({"likes": likes + 1}).eq("id", vid_id).execute()
                            st.session_state.liked_videos.add(vid_id)
                            st.rerun()
                            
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
                                st.rerun()
                    else:
                        st.success("Cảm ơn bạn đã chấm điểm!", icon="✅")
                    # --- NÚT XÓA VIDEO (CHỈ HIỆN KHI ĐĂNG NHẬP ADMIN) ---
                    if is_admin:
                        st.divider()
                        if st.button("🗑️ Xóa video vi phạm", key=f"del_vid_{vid_id}", type="primary", use_container_width=True):
                            try:
                                # 1. Xóa file video trong Supabase Storage
                                file_path = vid["video_url"].split("/group-/")[-1]
                                supabase.storage.from_("GROUPS-").remove([file_path])
                            except Exception:
                                pass
                            # 2. Xóa dữ liệu trong bảng physics_videos
                            supabase.table("physics_videos").delete().eq("id", vid_id).execute()
                            st.warning("Đã xóa video!")
                            st.rerun()                        
    else:
        st.info("Chưa có nhóm nào nộp video.")

# ==========================================
# TAB 4: VẼ ĐỒ THỊ VẬT LÍ
# ==========================================
with tab4:
    st.header("Công cụ mô phỏng & Vẽ đồ thị hàm số")
    col_ctrl, col_plot = st.columns([1, 2])
    with col_ctrl:
        st.subheader("Thiết lập thông số")
        preset = st.selectbox("Chọn mẫu đồ thị Vật lí:", [
            "Dao động điều hòa: x = A*cos(omega*t + phi)",
            "Chuyển động thẳng biến đổi đều: x = x0 + v0*t + 0.5*a*t^2",
            "Suất điện động cảm ứng: e = E0*sin(omega*t)",
            "Tự nhập hàm số f(t)"
        ])
        t_max = st.slider("Thời gian khảo sát tối đa (t)", 1.0, 20.0, 10.0)
        t = np.linspace(0, t_max, 500)
        
        if "Dao động điều hòa" in preset:
            A = st.number_input("Biên độ A", value=5.0)
            omega = st.number_input("Tần số góc ω (rad/s)", value=2.0)
            phi = st.number_input("Pha ban đầu φ (rad)", value=0.0)
            y = A * np.cos(omega * t + phi)
            y_label = "Li độ x"
        elif "Chuyển động" in preset:
            x0 = st.number_input("Tọa độ đầu x0", value=0.0)
            v0 = st.number_input("Vận tốc đầu v0", value=2.0)
            a = st.number_input("Gia tốc a", value=1.5)
            y = x0 + v0 * t + 0.5 * a * (t**2)
            y_label = "Tọa độ x"
        elif "Suất điện động" in preset:
            E0 = st.number_input("Suất điện động cực đại E0 (V)", value=220.0)
            omega = st.number_input("Tần số góc ω (rad/s)", value=3.14)
            y = E0 * np.sin(omega * t)
            y_label = "Suất điện động e (V)"
        else:
            func_str = st.text_input("Nhập biểu thức theo biến t (dùng np.sin, np.cos, np.exp...):", "10 * np.exp(-0.2*t) * np.cos(3*t)")
            try:
                y = eval(func_str, {"np": np, "t": t})
                y_label = "Giá trị y"
            except Exception as e:
                st.error(f"Lỗi cú pháp: {e}")
                y = np.zeros_like(t)
                y_label = "Lỗi"

    with col_plot:
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(t, y, color="#1f77b4", linewidth=2)
        ax.set_xlabel("Thời gian t (s)")
        ax.set_ylabel(y_label)
        ax.set_title("Đồ thị khảo sát đại lượng Vật lí")
        ax.grid(True, linestyle="--", alpha=0.6)
        ax.axhline(0, color="black", linewidth=0.8)
        st.pyplot(fig)

# ==========================================
# TAB 5: GÓC PHẢN BIỆN
# ==========================================
with tab5:
    st.header("Góc phản biện & Thảo luận học thuật")
    with st.form("chat_form", clear_on_submit=True):
        c1, c2 = st.columns([1, 3])
        with c1:
            username = st.text_input("Tên của bạn / Nhóm")
        with c2:
            message = st.text_input("Nội dung câu hỏi hoặc ý kiến phản biện")
        send_btn = st.form_submit_button("Gửi ý kiến")
        
        if send_btn and username and message:
            supabase.table("physics_comments").insert({
                "username": username,
                "message": message
            }).execute()
            st.rerun()

    st.divider()
    comments = supabase.table("physics_comments").select("*").order("id", desc=True).limit(50).execute().data
    if comments:
        for c in comments:
            with st.chat_message("user"):
                st.markdown(f"**{c['username']}** • *{c['created_at'][:16].replace('T', ' ')}*")
                st.write(c["message"])
    else:
        st.info("Chưa có thảo luận nào. Hãy đặt câu hỏi mở đầu!")
