import streamlit as st
import cv2
import numpy as np
import trimesh
from PIL import Image
from scipy import ndimage

# Config
st.set_page_config(
    page_title="3D Model Creator - FREE",
    page_icon="🆓", 
    layout="centered"
)

def create_3d_model(image_array, thickness=8, resolution=80):
    """Tạo model 3D từ ảnh"""
    # Resize ảnh
    img = cv2.resize(image_array, (resolution, resolution))
    normalized = img / 255.0
    height_map = normalized * thickness
    
    # Làm mịn
    height_map = ndimage.gaussian_filter(height_map, sigma=1)
    
    # Tạo vertices
    vertices = []
    h, w = height_map.shape
    for y in range(h):
        for x in range(w):
            vertices.append([x, y, height_map[y, x]])
    
    # Tạo faces
    faces = []
    for y in range(h-1):
        for x in range(w-1):
            v1 = y * w + x
            v2 = v1 + 1
            v3 = v1 + w
            v4 = v3 + 1
            faces.append([v1, v2, v3])
            faces.append([v2, v4, v3])
    
    # Tạo mesh
    mesh = trimesh.Trimesh(vertices=vertices, faces=faces)
    mesh = mesh.smoothed()
    
    # Scale cho in 3D
    mesh.apply_scale(10.0)
    
    return mesh

# UI
st.title("🆓 Tạo Mô Hình 3D Miễn Phí")
st.markdown("**Hoàn hảo cho in sản phẩm lưu niệm!**")

uploaded_file = st.file_uploader("Tải lên ảnh PNG", type=['png', 'jpg', 'jpeg'])

if uploaded_file:
    # Hiển thị ảnh
    image = Image.open(uploaded_file).convert('L')
    st.image(image, caption="Ảnh gốc", width=300)
    
    img_array = np.array(image)
    
    # Controls
    col1, col2 = st.columns(2)
    with col1:
        thickness = st.slider("Độ dày", 3, 15, 8)
    with col2:  
        output_format = st.radio("Định dạng", ["STL", "OBJ"])
    
    if st.button("🎨 Tạo Model 3D", type="primary"):
        with st.spinner("Đang tạo model 3D..."):
            try:
                mesh = create_3d_model(img_array, thickness)
                
                # Export
                filename = f"3d_model.{output_format.lower()}"
                if output_format == "STL":
                    mesh_data = mesh.export(file_type='stl')
                else:
                    mesh_data = mesh.export(file_type='obj')
                
                st.success("✅ Thành công! Model đã sẵn sàng để in")
                
                # Download
                st.download_button(
                    label=f"📥 Tải {output_format}",
                    data=mesh_data,
                    file_name=filename,
                    mime="application/octet-stream"
                )
                
                # Thông tin
                st.info(f"""
                **Thông tin model:**
                - Vertices: {len(mesh.vertices):,}
                - Faces: {len(mesh.faces):,} 
                - Kích thước: {mesh.extents}
                """)
                
            except Exception as e:
                st.error(f"Lỗi: {str(e)}")

st.markdown("---")
st.markdown("💡 **Mẹo:** Dùng ảnh trắng đen, độ tương phản cao cho kết quả tốt nhất!")