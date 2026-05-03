import streamlit as st
import numpy as np
import cv2
from sklearn.cluster import KMeans
from PIL import Image, ImageDraw, ImageFilter
import random
import io

# -------------------------
# 페이지 설정 (딱 1번!)
# -------------------------
st.set_page_config(page_title="AI Design Studio", layout="wide")

# -------------------------
# 🎨 다크 테마 UI
# -------------------------
st.markdown("""
<style>

/* 전체 배경 */
html, body, [class*="css"] {
    background-color: #0b0f19 !important;
    color: #ffffff !important;
}

/* 메인 */
.block-container {
    padding: 2rem;
}

/* 카드 */
div[data-testid="stVerticalBlock"] {
    background-color: #111827;
    padding: 15px;
    border-radius: 15px;
}

/* 버튼 */
.stButton>button {
    background: linear-gradient(90deg,#6a5cff,#8f7cff);
    color: white;
    border-radius: 10px;
    height: 3em;
    width: 100%;
    border: none;
}

/* 입력 UI */
.stFileUploader, .stSelectbox, .stSlider {
    background-color: #1f2937;
    padding: 10px;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)

# -------------------------
# 제목
# -------------------------
st.markdown("<h1 style='color:#8f7cff;'>🎨 AI Design Studio</h1>", unsafe_allow_html=True)
st.caption("두 이미지를 기반으로 새로운 디자인을 생성합니다")

# -------------------------
# 레이아웃
# -------------------------
col1, col2 = st.columns([1,2])

# -------------------------
# 왼쪽 (설정)
# -------------------------
with col1:
    st.subheader("⚙️ 설정")

    img_file1 = st.file_uploader("이미지 1", type=["jpg","png"])
    img_file2 = st.file_uploader("이미지 2", type=["jpg","png"])

    complexity = st.slider("디자인 복잡도", 20, 150, 60)
    blur_strength = st.slider("블러", 0, 5, 2)

    style_mode = st.selectbox(
        "스타일",
        ["자동", "미니멀", "다이나믹", "오가닉", "블랙"]
    )

    generate_btn = st.button("✨ 디자인 생성")

# -------------------------
# 기능 함수
# -------------------------
def get_colors(img, k=4):
    img = np.array(img)
    img = cv2.resize(img, (150,150))
    pixels = img.reshape(-1,3)

    kmeans = KMeans(n_clusters=k, n_init=10)
    kmeans.fit(pixels)

    return [tuple(map(int,c)) for c in kmeans.cluster_centers_]

def get_edges(img):
    img = np.array(img)
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    return cv2.Canny(gray, 100, 200)

def create_art(img1, img2, complexity, blur_strength, style_mode):
    colors = get_colors(img1) + get_colors(img2)

    # 검은 배경일 때 색 밝게
    if style_mode == "블랙":
        colors = [tuple(min(255, c+60) for c in color) for color in colors]

    edges1 = get_edges(img1)
    edges2 = get_edges(img2)

    # 배경
    if style_mode == "블랙":
        bg = (0,0,0)
    elif style_mode == "미니멀":
        bg = (240,240,240)
    elif style_mode == "다이나믹":
        bg = (30,30,30)
    elif style_mode == "오가닉":
        bg = (220,255,220)
    else:
        bg = random.choice(colors)

    canvas = Image.new("RGB", (900,1200), bg)
    draw = ImageDraw.Draw(canvas)

    # 도형 생성
    for _ in range(complexity):
        color = random.choice(colors)
        x = random.randint(0,900)
        y = random.randint(0,1200)
        w = random.randint(50,200)
        h = random.randint(50,200)

        shape = random.choice(["ellipse","rect","triangle"])

        if shape == "ellipse":
            draw.ellipse([x,y,x+w,y+h], fill=color)
        elif shape == "rect":
            draw.rectangle([x,y,x+w,y+h], fill=color)
        else:
            draw.polygon([(x,y),(x+w,y),(x+w//2,y+h)], fill=color)

    # 엣지 반영
    def overlay(edges):
        e = Image.fromarray(edges).resize((900,1200)).convert("L")
        e = e.point(lambda x: x*0.3)
        canvas.paste(e, (0,0), e)

    overlay(edges1)
    overlay(edges2)

    # 블러
    canvas = canvas.filter(ImageFilter.GaussianBlur(blur_strength))

    return canvas

# -------------------------
# 오른쪽 (결과)
# -------------------------
with col2:
    st.subheader("🖼️ 결과")

    if generate_btn:
        if img_file1 and img_file2:
            img1 = Image.open(img_file1).convert("RGB")
            img2 = Image.open(img_file2).convert("RGB")

            result = create_art(
                img1, img2,
                complexity,
                blur_strength,
                style_mode
            )

            st.image(result, use_container_width=True)

            buf = io.BytesIO()
            result.save(buf, format="PNG")

            st.download_button(
                "📥 다운로드",
                data=buf.getvalue(),
                file_name="design.png",
                mime="image/png"
            )
        else:
            st.warning("이미지 2개 업로드 필요")
