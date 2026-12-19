import streamlit as st
from supabase import create_client, Client
import numpy as np
import matplotlib.pyplot as plt
import time

# Cấu hình trang
st.set_page_config(page_title="Học tập Vật Lí", layout="wide")
# --- TÙY CHỈNH GIAO DIỆN DẠNG CARD HIỆN ĐẠI ---
st.markdown("""
<style>
     /* 1. Phông nền chuyển sắc kết hợp họa tiết Vật lí vui nhộn chìm */
    [data-testid="stAppViewContainer"] {
        background-color: #eef2ff;
        background-image: 
            url("data:image/svg+xml,%3Csvg width='180' height='180' viewBox='0 0 180 180' xmlns='http://w3.org fill='none' stroke='%236366f1' stroke-width='1.5' stroke-opacity='0.14'%3E%3C!-- Nguyên tử --%3E%3Cellipse cx='45' cy='45' rx='22' ry='8' transform='rotate(30 45 45)'/%3E%3Cellipse cx='45' cy='45' rx='22' ry='8' transform='rotate(-30 45 45)'/%3E%3Cellipse cx='45' cy='45' rx='22' ry='8' transform='rotate(90 45 45)'/%3E%3Ccircle cx='45' cy='45' r='3' fill='%236366f1'/%3E%3C!-- Hành tinh có vành đai --%3E%3Ccircle cx='135' cy='45' r='11'/%3E%3Cellipse cx='135' cy='45' rx='22' ry='6' transform='rotate(-20 135 45)'/%3E%3C!-- Sóng sin --%3E%3Cpath d='M 20 135 Q 32 115, 45 135 T 70 135'/%3E%3C!-- Nam châm chữ U --%3E%3Cpath d='M 125 120 v 15 a 10 10 0 0 0 20 0 v -15'/%3E%3C/g%3E%3Ctext x='85' y='95' font-family='sans-serif' font-size='13' font-weight='bold' fill='%233b82f6' fill-opacity='0.16' transform='rotate(-12 85 95)'%3EE = mc²%3C/text%3E%3Ctext x='15' y='95' font-family='sans-serif' font-size='14' fill='%238b5cf6' fill-opacity='0.18'%3E⚡%3C/text%3E%3Ctext x='145' y='165' font-family='sans-serif' font-size='14' fill='%23ec4899' fill-opacity='0.18'%3E🚀%3C/text%3E%3C/svg%3E"),
            linear-gradient(135deg, #e0f2fe 0%, #f3e8ff 50%, #eef2ff 100%);
        background-repeat: repeat, no-repeat;
    }
    /* 2. Thẻ Banner Tiêu đề chính (Hero Card) */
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
        font-size: 32px;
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

    /* 3. Biến thanh Tab thành các thẻ nút bấm (Pill Tabs) */
    div[data-baseweb="tab-list"] {
        gap: 10px;
        background-color: rgba(255, 255, 255, 0.6);
        padding: 8px;
        border-radius: 18px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.03);
        margin-bottom: 16px;
    }
    button[data-baseweb="tab"] {
        background-color: transparent !important;
        border-radius: 14px !important;
        padding: 10px 20px !important;
        font-weight: 600 !important;
        color: #475569 !important;
        border: none !important;
        transition: all 0.2s ease !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(135deg, #3b82f6 0%, #6366f1 100%) !important;
        color: white !important;
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.35) !important;
    }
    div[data-baseweb="tab-highlight"] {
        display: none !important; /* Ẩn gạch chân đỏ mặc định */
    }

    /* 4. Thiết kế thẻ Card nổi cho từng Bài học & Video */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #ffffff !important;
        border-radius: 20px !important;
        padding: 12px !important;
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.06) !important;
        border: 1px solid #e2e8f0 !important;
        border-top: 5px solid #6366f1 !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"]:hover {
        transform: translateY(-4px) !important;
        box-shadow: 0 14px 28px rgba(59, 130, 246, 0.14) !important;
    }

    /* 5. Bo tròn các nút bấm và thanh Expander */
    .stButton > button, .stFormSubmitButton > button {
        border-radius: 20px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
    }
    [data-testid="stExpander"] {
        background-color: #ffffff !important;
        border-radius: 18px !important;
        border: 1px solid #cbd5e1 !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.04) !important;
    }
</style>

<div class="hero-card">
    <p class="hero-title">⚛️ Không Gian Học Tập & Nghiên Cứu Vật Lí</p>
    <p class="hero-sub">Hệ thống lưu trữ lý thuyết • Chia sẻ video thí nghiệm nhóm • Mô phỏng đồ thị • Thảo luận phản biện</p>
</div>
""", unsafe_allow_html=True)
# Kết nối Supabase (Dùng lại Secrets cũ của bạn)
@st.cache_resource
def init_connection():
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)

supabase: Client = init_connection()

# Bộ nhớ tạm trong phiên để tránh bấm tim/chấm sao trùng lặp
if "liked_videos" not in st.session_state:
    st.session_state.liked_videos = set()
if "rated_videos" not in st.session_state:
    st.session_state.rated_videos = set()

# 4 Tab chức năng chính
tab1, tab2, tab3, tab4 = st.tabs([
    "📚 Lý thuyết từng bài", 
    "🎬 Video của nhóm", 
    "📈 Vẽ đồ thị Vật lí", 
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
            content = st.text_area("Nội dung lý thuyết (Hỗ trợ gõ công thức toán/lý đặt trong dấu $...$)")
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
# TAB 2: VIDEO CỦA NHÓM (UPLOAD + TIM + SAO)
# ==========================================
with tab2:
    st.header("Sản phẩm & Video thí nghiệm của nhóm")
    
    with st.expander("➕ Tải video của nhóm lên web", expanded=False):
        with st.form("upload_video_form", clear_on_submit=True):
            group_name = st.text_input("Tên nhóm / Thành viên thực hiện")
            vid_title = st.text_input("Tên thí nghiệm / Chủ đề video")
            vid_desc = st.text_area("Mô tả ngắn gọn nội dung / kết quả thí nghiệm (không bắt buộc)")
            uploaded_file = st.file_uploader("Chọn file video (MP4, MOV, AVI - Tối đa 50MB)", type=["mp4", "mov", "avi"])
            
            sub_vid = st.form_submit_button("Tải video lên")
            
            if sub_vid:
                if not group_name or not vid_title or not uploaded_file:
                    st.warning("Vui lòng nhập tên nhóm, tiêu đề và chọn file video!")
                else:
                    with st.spinner("Đang tải video lên hệ thống, vui lòng đợi..."):
                        try:
                            file_name = f"{int(time.time())}_{uploaded_file.name}"
                            file_bytes = uploaded_file.read()
                            
                            # Đẩy file lên Supabase Storage
                            supabase.storage.from_("group-videos").upload(
                                path=file_name,
                                file=file_bytes,
                                file_options={"content-type": uploaded_file.type}
                            )
                            
                            # Lấy link công khai
                            public_url = supabase.storage.from_("group-videos").get_public_url(file_name)
                            
                            # Lưu vào bảng physics_videos
                            supabase.table("physics_videos").insert({
                                "group_name": group_name,
                                "title": vid_title,
                                "description": vid_desc,
                                "video_url": public_url
                            }).execute()
                            
                            st.success("Tải video lên thành công!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Có lỗi xảy ra khi tải video: {e}")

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
                    st.caption(f"Nhóm thực hiện: **{vid['group_name']}** • Đăng lúc: {vid['created_at'][:10]}")
                    if vid.get("description"):
                        st.write(vid["description"])
                    
                    st.video(vid["video_url"])
                    
                    # Khu vực thả tim & hiển thị điểm sao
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
                            st.markdown(f"#### ⭐ {avg_star}/5.0 <span style='font-size:14px; color:gray'>({rating_count} lượt)</span>", unsafe_allow_html=True)
                        else:
                            st.markdown("#### ⭐ Chưa có đánh giá")

                    # Thanh chọn điểm sao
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
                        st.success("Cảm ơn bạn đã chấm điểm video này!", icon="✅")
    else:
        st.info("Chưa có nhóm nào nộp video. Hãy là nhóm đầu tiên chia sẻ sản phẩm!")

# ==========================================
# TAB 3: VẼ ĐỒ THỊ VẬT LÍ
# ==========================================
with tab3:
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
# TAB 4: GÓC PHẢN BIỆN
# ==========================================
with tab4:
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
