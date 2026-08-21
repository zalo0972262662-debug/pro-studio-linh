import streamlit as st
from PIL import Image, ImageEnhance, ImageOps, ImageFilter
import numpy as np
import io
import cv2
from streamlit_image_coordinates import streamlit_image_coordinates

# Cấu hình app
st.set_page_config(page_title="Pro Studio của Mỹ Linh", page_icon="✨", layout="wide")

st.title("✨ Pro Studio của Mỹ Linh")
st.markdown("##### *Master Edition: 30 Styles, Advanced Color Grading & Pro-Manual Control*")
st.markdown("*Developed with ❤️ by Mạnh Linh*")
st.write("---")

# ==========================================
# CÁC HÀM HỖ TRỢ XỬ LÝ (KHÔNG CẮT GỌT)
# ==========================================

def apply_vignette(image, intensity=0.4):
    img_np = np.array(image).astype(float)
    rows, cols = img_np.shape[:2]
    X = np.linspace(-1, 1, cols)
    Y = np.linspace(-1, 1, rows)
    xx, yy = np.meshgrid(X, Y)
    mask = np.sqrt(xx**2 + yy**2)
    mask = np.clip(1 - mask * intensity, 0, 1)
    for i in range(3):
        img_np[:,:,i] *= mask
    return Image.fromarray(np.clip(img_np, 0, 255).astype('uint8'))

def apply_film_grain(image, intensity=15):
    img_np = np.array(image).astype(float)
    noise = np.random.normal(0, intensity, img_np.shape)
    img_np = np.clip(img_np + noise, 0, 255)
    return Image.fromarray(img_np.astype('uint8'))

def apply_color_adjustments(image, temp, tint):
    """Xử lý Nhiệt độ màu và Tint"""
    arr = np.array(image).astype(float)
    # Temperature
    arr[:,:,0] += temp # Red
    arr[:,:,2] -= temp # Blue
    # Tint
    arr[:,:,1] += tint # Green
    arr[:,:,0] -= tint # Magenta
    return Image.fromarray(np.clip(arr, 0, 255).astype('uint8'))

def apply_split_toning(image, shadow_color, highlight_color, shadow_strength, highlight_strength):
    """Kỹ thuật Tách màu chuyên nghiệp (Split Toning)"""
    arr = np.array(image).astype(float)
    luminance = 0.299 * arr[:,:,0] + 0.587 * arr[:,:,1] + 0.114 * arr[:,:,2]
    
    # Shadow tinting
    shadow_mask = (1 - (luminance / 255.0)) * shadow_strength
    arr[:,:,0] += (shadow_color[0] - 128) * shadow_mask / 128
    arr[:,:,1] += (shadow_color[1] - 128) * shadow_mask / 128
    arr[:,:,2] += (shadow_color[2] - 128) * shadow_mask / 128
    
    # Highlight tinting
    highlight_mask = (luminance / 255.0) * highlight_strength
    arr[:,:,0] += (highlight_color[0] - 128) * highlight_mask / 128
    arr[:,:,1] += (highlight_color[1] - 128) * highlight_mask / 128
    arr[:,:,2] += (highlight_color[2] - 128) * highlight_mask / 128
    
    return Image.fromarray(np.clip(arr, 0, 255).astype('uint8'))

def apply_vibrance(image, amount):
    """Vibrance: Tăng bão hòa thông minh (bảo vệ màu da)"""
    img_hsv = image.convert("HSV")
    h, s, v = img_hsv.split()
    s = s.point(lambda i: i + (amount * (255 - i) / 255))
    return Image.merge("HSV", (h, s, v)).convert("RGB")

# ==========================================
# ĐẦY ĐỦ 30 STYLES PRESET (KHÔNG THIẾU 1 DÒNG)
# ==========================================
def apply_preset(image, style):
    img = image.convert("RGB")
    if style == "1. Glow Peach (Hồng đào)":
        img = ImageEnhance.Brightness(img).enhance(1.1)
        arr = np.array(img); arr[:, :, 0] = np.clip(arr[:, :, 0].astype(int) + 15, 0, 255)
        return Image.fromarray(arr.astype('uint8'))
    elif style == "2. Milk Tea (Trà sữa)":
        img = ImageEnhance.Color(img).enhance(0.9)
        arr = np.array(img); arr[:, :, 0] = np.clip(arr[:, :, 0].astype(int) + 20, 0, 255); arr[:, :, 2] = np.clip(arr[:, :, 2].astype(int) - 10, 0, 255)
        return Image.fromarray(arr.astype('uint8'))
    elif style == "3. Bright Airy (Sáng trong)": return ImageEnhance.Brightness(img).enhance(1.18)
    elif style == "4. Cherry Blossom (Hoa anh đào)":
        img = ImageEnhance.Color(img).enhance(1.2); arr = np.array(img); arr[:, :, 0] = np.clip(arr[:, :, 0].astype(int) + 25, 0, 255)
        return Image.fromarray(arr.astype('uint8'))
    elif style == "5. Soft Pastel (Kẹo ngọt)": return ImageEnhance.Contrast(img).enhance(0.85)
    elif style == "6. Sweet Berry (Đỏ mọng)": return ImageEnhance.Color(img).enhance(1.3)
    elif style == "7. Subject Pop (Tập trung chủ thể)":
        img = ImageEnhance.Sharpness(img).enhance(1.5); return apply_vignette(img, intensity=0.5)
    elif style == "8. Portrait Focus (Chân dung HD)":
        img = ImageEnhance.Contrast(img).enhance(1.2); return ImageEnhance.Sharpness(img).enhance(2.2)
    elif style == "9. Center Glow (Tỏa sáng)":
        img = ImageEnhance.Brightness(img).enhance(1.1); return apply_vignette(img, intensity=0.6)
    elif style == "10. Studio Lighting (Ánh sáng Studio)":
        img = ImageEnhance.Contrast(img).enhance(1.3); return ImageEnhance.Color(img).enhance(1.1)
    elif style == "11. Pet & Cute (Nịnh lông)":
        img = ImageEnhance.Sharpness(img).enhance(2.0); return ImageEnhance.Color(img).enhance(1.2)
    elif style == "12. Golden Hour (Nắng chiều)":
        arr = np.array(img); arr[:, :, 0] = np.clip(arr[:, :, 0].astype(int) + 30, 0, 255); arr[:, :, 1] = np.clip(arr[:, :, 1].astype(int) + 15, 0, 255)
        return apply_vignette(Image.fromarray(arr.astype('uint8')), intensity=0.4)
    elif style == "13. Cinematic Hollywood (Điện ảnh)":
        img = ImageEnhance.Contrast(img).enhance(1.35); return ImageEnhance.Color(img).enhance(1.15)
    elif style == "14. Vintage Film 90s (Phim cổ)":
        img = ImageOps.colorize(ImageOps.grayscale(img), '#2c1d0c', '#e6cca8'); return apply_film_grain(img, intensity=10)
    elif style == "15. Moody Dark (Trầm lắng)":
        img = ImageEnhance.Brightness(img).enhance(0.8); return ImageEnhance.Contrast(img).enhance(1.3)
    elif style == "16. Teal & Orange (Xanh cam)":
        img = ImageEnhance.Contrast(img).enhance(1.2); arr = np.array(img); arr[:, :, 2] = np.clip(arr[:, :, 2].astype(int) + 20, 0, 255)
        return Image.fromarray(arr.astype('uint8'))
    elif style == "17. Retro Polaroid (Ảnh lấy ngay)":
        img = ImageEnhance.Brightness(img).enhance(1.1); return ImageEnhance.Contrast(img).enhance(0.9)
    elif style == "18. Warm Honey (Mật ong)":
        arr = np.array(img); arr[:, :, 0] = np.clip(arr[:, :, 0].astype(int) + 25, 0, 255); return Image.fromarray(arr.astype('uint8'))
    elif style == "19. Autumn Romance (Mùa thu)":
        arr = np.array(img); arr[:, :, 0] = np.clip(arr[:, :, 0].astype(int) + 35, 0, 255); arr[:, :, 1] = np.clip(arr[:, :, 1].astype(int) + 10, 0, 255); return Image.fromarray(arr.astype('uint8'))
    elif style == "20. Nordic White (Trắng tinh)": return ImageEnhance.Brightness(img).enhance(1.2)
    elif style == "21. Chocolate Brown (Nâu đậm)":
        img = ImageEnhance.Contrast(img).enhance(1.25); arr = np.array(img); arr[:, :, 0] = np.clip(arr[:, :, 0].astype(int) + 15, 0, 255); return Image.fromarray(arr.astype('uint8'))
    elif style == "22. Mono Classic (Đen trắng)": return ImageOps.autocontrast(ImageOps.grayscale(img).convert("RGB"))
    elif style == "23. Cyberpunk Neon (Neon)":
        img = ImageEnhance.Contrast(img).enhance(1.4); return ImageEnhance.Color(img).enhance(1.8)
    elif style == "24. Ocean Breeze (Gió biển)":
        arr = np.array(img); arr[:, :, 2] = np.clip(arr[:, :, 2].astype(int) + 35, 0, 255); return Image.fromarray(arr.astype('uint8'))
    elif style == "25. Matcha Latte (Matcha)":
        arr = np.array(img); arr[:, :, 1] = np.clip(arr[:, :, 1].astype(int) + 20, 0, 255); return Image.fromarray(arr.astype('uint8'))
    elif style == "26. Emerald Forest (Rừng)":
        img = ImageEnhance.Contrast(img).enhance(1.2); arr = np.array(img); arr[:, :, 1] = np.clip(arr[:, :, 1].astype(int) + 25, 0, 255); arr[:, :, 2] = np.clip(arr[:, :, 2].astype(int) + 15, 0, 255); return Image.fromarray(arr.astype('uint8'))
    elif style == "27. Cool Mint (Bạc hà)":
        arr = np.array(img); arr[:, :, 1] = np.clip(arr[:, :, 1].astype(int) + 15, 0, 255); arr[:, :, 2] = np.clip(arr[:, :, 2].astype(int) + 25, 0, 255); return Image.fromarray(arr.astype('uint8'))
    elif style == "28. Vivid Pop (Tươi tắn)": return ImageEnhance.Color(img).enhance(1.5)
    elif style == "29. Soft Dream (Mờ ảo)": return img.filter(ImageFilter.GaussianBlur(2))
    elif style == "30. High Contrast HD (Độ nét cao)": return ImageEnhance.Sharpness(img).enhance(2.5)
    return img

# ==========================================
# GIAO DIỆN CHÍNH
# ==========================================
uploaded_file = st.file_uploader("Tải ảnh cần chỉnh sửa (Portrait/Pet):", type=["jpg", "jpeg", "png"])

if uploaded_file:
    if "current_file" not in st.session_state or st.session_state.current_file != uploaded_file.name:
        st.session_state.current_file = uploaded_file.name
        st.session_state.acne_history = [Image.open(uploaded_file).convert("RGB")]
        st.session_state.last_click = None

    tab_acne, tab_pro = st.tabs(["🪄 1. Chấm Xóa Mụn", "🎨 2. Master Color Grading & Pro Tools"])
    
    # --- TAB 1: XÓA MỤN ---
    with tab_acne:
        st.subheader("🪄 Công cụ Xóa Mụn")
        radius = st.slider("Kích thước đầu xóa mụn:", 5, 30, 10, key="acne_rad")
        
        c1, c2 = st.columns(2)
        with c1:
            if st.button("↩️ Undo (Hoàn tác)") and len(st.session_state.acne_history) > 1:
                st.session_state.acne_history.pop()
                st.rerun()
        with c2:
            if st.button("🔄 Reset (Làm lại từ đầu)"):
                st.session_state.acne_history = [Image.open(uploaded_file).convert("RGB")]
                st.rerun()
        
        current_img = st.session_state.acne_history[-1]
        coords = streamlit_image_coordinates(current_img, key="acne_click")
        if coords:
            pos = (coords["x"], coords["y"])
            if st.session_state.last_click != pos:
                st.session_state.last_click = pos
                img_bcv = cv2.cvtColor(np.array(current_img), cv2.COLOR_RGB2BGR)
                mask = np.zeros(img_bcv.shape[:2], dtype="uint8")
                cv2.circle(mask, (int(pos[0]), int(pos[1])), radius, 255, -1)
                dest = cv2.inpaint(img_bcv, mask, inpaintRadius=3, flags=cv2.INPAINT_TELEA)
                st.session_state.acne_history.append(Image.fromarray(cv2.cvtColor(dest, cv2.COLOR_BGR2RGB)))
                st.rerun()
        st.image(current_img, use_container_width=True)

    # --- TAB 2: PRO TOOLS & 30 STYLES ---
    with tab_pro:
        col_ctrl, col_prev = st.columns([1, 2])
        
        with col_ctrl:
            with st.expander("🎯 Chọn Preset Nhanh", expanded=True):
                styles_list = ["Mặc định", "1. Glow Peach (Hồng đào)", "2. Milk Tea (Trà sữa)", "3. Bright Airy (Sáng trong)", "4. Cherry Blossom (Hoa anh đào)", "5. Soft Pastel (Kẹo ngọt)", "6. Sweet Berry (Đỏ mọng)", "7. Subject Pop (Tập trung chủ thể)", "8. Portrait Focus (Chân dung HD)", "9. Center Glow (Tỏa sáng)", "10. Studio Lighting (Ánh sáng Studio)", "11. Pet & Cute (Nịnh lông)", "12. Golden Hour (Nắng chiều)", "13. Cinematic Hollywood (Điện ảnh)", "14. Vintage Film 90s (Phim cổ)", "15. Moody Dark (Trầm lắng)", "16. Teal & Orange (Xanh cam)", "17. Retro Polaroid (Ảnh lấy ngay)", "18. Warm Honey (Mật ong)", "19. Autumn Romance (Mùa thu)", "20. Nordic White (Trắng tinh)", "21. Chocolate Brown (Nâu đậm)", "22. Mono Classic (Đen trắng)", "23. Cyberpunk Neon (Neon)", "24. Ocean Breeze (Gió biển)", "25. Matcha Latte (Matcha)", "26. Emerald Forest (Rừng)", "27. Cool Mint (Bạc hà)", "28. Vivid Pop (Tươi tắn)", "29. Soft Dream (Mờ ảo)", "30. High Contrast HD (Độ nét cao)"]
                selected_style = st.selectbox("Chọn Preset màu:", styles_list)

            with st.expander("🎛️ Cân bằng & Cơ bản (Basic)", expanded=True):
                b = st.slider("Độ sáng (Exposure)", 0.5, 2.0, 1.0, 0.05)
                c = st.slider("Tương phản (Contrast)", 0.5, 2.0, 1.0, 0.05)
                s = st.slider("Bão hòa (Saturation)", 0.0, 2.5, 1.0, 0.05)
                vibrance = st.slider("Độ sống động (Vibrance - Bảo vệ da)", -100, 100, 0)

            with st.expander("🌡️ Advanced Color & Split Toning", expanded=False):
                temp = st.slider("Nhiệt độ (Temperature)", -50, 50, 0)
                tint = st.slider("Sắc độ (Tint)", -50, 50, 0)
                st.markdown("**Split Toning (Tách màu)**")
                s_color = st.color_picker("Màu vùng tối (Shadows Tint)", "#000000")
                s_str = st.slider("Cường độ vùng tối", 0.0, 1.0, 0.0)
                h_color = st.color_picker("Màu vùng sáng (Highlights Tint)", "#FFFFFF")
                h_str = st.slider("Cường độ vùng sáng", 0.0, 1.0, 0.0)

            with st.expander("🔍 Chi tiết & Hiệu ứng (Details)", expanded=False):
                sharp = st.slider("Độ nét (Sharpness)", 0.0, 3.0, 1.0, 0.1)
                clarity = st.slider("Độ đanh (Clarity)", 1.0, 2.0, 1.0, 0.1)
                dehaze = st.slider("Khử sương mù (Dehaze)", 0.0, 1.0, 0.0, 0.05)

        with col_prev:
            # Lấy ảnh từ lịch sử chấm mụn làm ảnh gốc
            img = st.session_state.acne_history[-1].copy()
            
            # 1. Apply Preset 30 styles
            if selected_style != "Mặc định": 
                img = apply_preset(img, selected_style)
            
            # 2. Apply Nhiệt độ và Tint
            if temp != 0 or tint != 0:
                img = apply_color_adjustments(img, temp, tint)
                
            # 3. Apply Split Toning (nếu có chỉnh)
            if s_str > 0 or h_str > 0:
                rgb_s = tuple(int(s_color.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
                rgb_h = tuple(int(h_color.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
                img = apply_split_toning(img, rgb_s, rgb_h, s_str, h_str)
                
            # 4. Apply Vibrance
            if vibrance != 0: 
                img = apply_vibrance(img, vibrance)
                
            # 5. Apply Basic Adjustments (PIL Enhance)
            img = ImageEnhance.Brightness(img).enhance(b)
            img = ImageEnhance.Contrast(img).enhance(c)
            img = ImageEnhance.Color(img).enhance(s)
            img = ImageEnhance.Sharpness(img).enhance(sharp)
            
            # 6. Apply Clarity & Dehaze
            if clarity > 1.0: 
                img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=int((clarity-1)*100), threshold=3))
            if dehaze > 0: 
                img = ImageEnhance.Contrast(img).enhance(1 + dehaze)

            # Hiển thị ảnh và Nút tải xuống
            st.image(img, use_container_width=True)
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=100) # Xuất chất lượng cao nhất 100%
            st.download_button(
                label="📥 Xuất ảnh Master Pro (Chất lượng cao)", 
                data=buf.getvalue(), 
                file_name=f"MasterPro_Final_{uploaded_file.name}", 
                mime="image/jpeg"
            )

st.markdown("---")
st.markdown("<p style='text-align: center; color: gray;'>© 2026 Pro Studio của Mỹ Linh — Developed with ❤️ by Mạnh Linh</p>", unsafe_allow_html=True)