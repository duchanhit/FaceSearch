# Face Search API - Tìm kiếm khuôn mặt tương tự

API tìm kiếm khuôn mặt tương tự trong kho ảnh sử dụng thư viện DeepFace và cosine similarity.

## Tính năng mới

- **Tìm kiếm khuôn mặt**: Upload một ảnh và tìm những ảnh tương tự trong kho ảnh
- **Kho ảnh**: Quản lý kho ảnh với embeddings được tính trước
- **Giao diện web**: Trang web đơn giản để test tính năng tìm kiếm
- **Tùy chỉnh**: Điều chỉnh ngưỡng tương tự và số lượng kết quả

## Kiến trúc hệ thống

### 1. Kho ảnh (Image Repository)
- **Thư mục**: `/home/ubuntu/image_repository/`
- **Chứa**: Các file ảnh khuôn mặt (.jpg, .png, .jpeg, .gif, .bmp)
- **Tên file**: Tên file sẽ được sử dụng làm ID để nhận dạng

### 2. Embeddings Database
- **File**: `/home/ubuntu/face_comparison_api/image_embeddings.json`
- **Chứa**: Vector embeddings của tất cả ảnh trong kho
- **Format**: JSON với filename, path và embedding vector

### 3. API Endpoints

#### Tìm kiếm khuôn mặt
**POST** `/api/face/search`

**Parameters:**
- `image` (file): Ảnh cần tìm kiếm
- `threshold` (float, optional): Ngưỡng tương tự (0.0-1.0, mặc định: 0.6)
- `max_results` (int, optional): Số kết quả tối đa (mặc định: 5)

**Response:**
```json
{
  "success": true,
  "query_image": "test_image1.jpg",
  "threshold": 0.5,
  "total_found": 1,
  "results": [
    {
      "filename": "image1.jpg",
      "path": "/home/ubuntu/image_repository/image1.jpg",
      "similarity": 0.9999999999999998,
      "distance": 2.220446049250313e-16
    }
  ],
  "message": "Tìm thấy 1 ảnh tương tự"
}
```

**Curl example:**
```bash
curl -X POST \
  -F "image=@path/to/search_image.jpg" \
  -F "threshold=0.6" \
  -F "max_results=5" \
  http://127.0.0.1:5000/api/face/search
```

#### Thông tin kho ảnh
**GET** `/api/face/repository/info`

**Response:**
```json
{
  "success": true,
  "total_images": 5,
  "images": [
    {
      "filename": "image1.jpg",
      "path": "/home/ubuntu/image_repository/image1.jpg"
    }
  ],
  "message": "Kho ảnh có 5 ảnh"
}
```

#### Rebuild embeddings
**POST** `/api/face/repository/rebuild`

Tái tạo embeddings cho tất cả ảnh trong kho (sử dụng khi thêm ảnh mới).

## Cách sử dụng

### 1. Chuẩn bị kho ảnh
```bash
# Tạo thư mục kho ảnh
mkdir -p /home/ubuntu/image_repository

# Copy ảnh vào kho
cp your_images/*.jpg /home/ubuntu/image_repository/
```

### 2. Tạo embeddings
```bash
cd /home/ubuntu/face_comparison_api
source venv/bin/activate
python generate_embeddings.py
```

### 3. Chạy API
```bash
cd /home/ubuntu/face_comparison_api
source venv/bin/activate
python src/main.py
```

### 4. Sử dụng giao diện web
- **Trang chủ**: http://127.0.0.1:5000 (So sánh 2 ảnh)
- **Tìm kiếm**: http://127.0.0.1:5000/search.html (Tìm ảnh tương tự)

## Thuật toán

### 1. Tạo Embeddings
- Sử dụng model **Facenet** để tạo vector 128 chiều cho mỗi khuôn mặt
- Embeddings được lưu trong file JSON để tăng tốc độ truy vấn

### 2. Tính độ tương tự
- Sử dụng **Cosine Similarity** để so sánh vector embeddings
- Công thức: `similarity = dot(a, b) / (norm(a) * norm(b))`
- Giá trị từ 0.0 (hoàn toàn khác) đến 1.0 (giống hệt)

### 3. Lọc kết quả
- Chỉ trả về ảnh có độ tương tự >= threshold
- Sắp xếp theo độ tương tự giảm dần
- Giới hạn số lượng kết quả theo max_results

## Hiệu năng

- **Tạo embeddings**: ~2-3 giây/ảnh
- **Tìm kiếm**: ~1-2 giây (tùy thuộc số lượng ảnh trong kho)
- **Memory**: ~1-2GB (do load model AI)
- **Độ chính xác**: Cao với model Facenet

## Tối ưu hóa

### 1. Tăng tốc độ
- Cache embeddings trong memory thay vì đọc từ file
- Sử dụng vector database (Faiss, Pinecone) cho kho ảnh lớn
- Parallel processing cho việc tạo embeddings

### 2. Cải thiện độ chính xác
- Sử dụng model ArcFace thay vì Facenet
- Fine-tune model trên dataset cụ thể
- Ensemble nhiều model

### 3. Scale hệ thống
- Sử dụng Redis để cache embeddings
- Microservices architecture
- Load balancing cho multiple instances

## Troubleshooting

### 1. Không tìm thấy ảnh tương tự
- Giảm threshold (ví dụ: 0.4 thay vì 0.6)
- Kiểm tra chất lượng ảnh input
- Đảm bảo ảnh có chứa khuôn mặt rõ ràng

### 2. Lỗi khi tạo embeddings
- Kiểm tra định dạng ảnh
- Đảm bảo ảnh không bị corrupt
- Kiểm tra quyền truy cập file

### 3. API chậm
- Giảm số lượng ảnh trong kho
- Sử dụng ảnh có resolution thấp hơn
- Optimize model inference

## Ví dụ sử dụng

### Python client
```python
import requests

# Tìm kiếm ảnh tương tự
with open('search_image.jpg', 'rb') as f:
    response = requests.post(
        'http://127.0.0.1:5000/api/face/search',
        files={'image': f},
        data={'threshold': 0.6, 'max_results': 5}
    )
    
result = response.json()
print(f"Tìm thấy {result['total_found']} ảnh tương tự")
for item in result['results']:
    print(f"- {item['filename']}: {item['similarity']:.2%}")
```

### JavaScript client
```javascript
const formData = new FormData();
formData.append('image', fileInput.files[0]);
formData.append('threshold', '0.6');
formData.append('max_results', '5');

fetch('/api/face/search', {
    method: 'POST',
    body: formData
})
.then(response => response.json())
.then(data => {
    console.log(`Tìm thấy ${data.total_found} ảnh tương tự`);
    data.results.forEach(item => {
        console.log(`${item.filename}: ${(item.similarity * 100).toFixed(1)}%`);
    });
});
```

## Mở rộng

### 1. Thêm ảnh mới vào kho
```bash
# Copy ảnh mới
cp new_images/*.jpg /home/ubuntu/image_repository/

# Rebuild embeddings
curl -X POST http://127.0.0.1:5000/api/face/repository/rebuild
```

### 2. Tích hợp với database
- Lưu metadata ảnh (tên, mô tả, tags) trong SQL database
- Link với embeddings qua filename
- Tìm kiếm kết hợp text và visual

### 3. Real-time processing
- WebSocket để stream kết quả
- Background job queue cho việc tạo embeddings
- Event-driven architecture

## License

MIT License

