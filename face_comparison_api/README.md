# Face Comparison API

API so sánh khuôn mặt sử dụng thư viện DeepFace với nhiều model nhận dạng khác nhau.

## Tính năng

- So sánh hai ảnh khuôn mặt để xác định xem có phải cùng một người hay không
- Hỗ trợ 9 model nhận dạng khác nhau (Facenet, VGG-Face, OpenFace, v.v.)
- Giao diện web đơn giản để test API
- RESTful API với JSON response
- Hỗ trợ nhiều định dạng ảnh (PNG, JPG, JPEG, GIF, BMP)

## Cài đặt và chạy

### Yêu cầu hệ thống
- Python 3.11+
- Tensorflow 2.19+
- Flask
- DeepFace

### Cài đặt
```bash
# Clone project
cd face_comparison_api

# Kích hoạt virtual environment
source venv/bin/activate

# Cài đặt dependencies
pip install -r requirements.txt

# Chạy server
python src/main.py
```

Server sẽ chạy tại: http://127.0.0.1:5000

## API Endpoints

### 1. So sánh khuôn mặt
**POST** `/api/face/compare`

**Parameters:**
- `image1` (file): Ảnh khuôn mặt thứ nhất
- `image2` (file): Ảnh khuôn mặt thứ hai  
- `model` (string, optional): Model nhận dạng (mặc định: Facenet)

**Response:**
```json
{
  "success": true,
  "verified": false,
  "distance": 1.0544955425651328,
  "threshold": 0.4,
  "model": "Facenet",
  "detector_backend": "opencv",
  "similarity_metric": "cosine",
  "similarity_percentage": 0,
  "message": "Không phải cùng một người"
}
```

**Curl example:**
```bash
curl -X POST \
  -F "image1=@path/to/image1.jpg" \
  -F "image2=@path/to/image2.jpg" \
  -F "model=Facenet" \
  http://127.0.0.1:5000/api/face/compare
```

### 2. Lấy danh sách models
**GET** `/api/face/models`

**Response:**
```json
{
  "success": true,
  "models": [
    "VGG-Face",
    "Facenet", 
    "Facenet512",
    "OpenFace",
    "DeepFace",
    "DeepID",
    "Dlib",
    "ArcFace",
    "SFace"
  ],
  "default": "Facenet",
  "description": "Danh sách các model nhận dạng khuôn mặt có sẵn"
}
```

### 3. Health check
**GET** `/api/face/health`

**Response:**
```json
{
  "success": true,
  "status": "healthy",
  "message": "Face comparison API đang hoạt động bình thường"
}
```

## Models nhận dạng

| Model | Mô tả | Độ chính xác |
|-------|-------|-------------|
| Facenet | Google FaceNet (khuyến nghị) | Cao |
| VGG-Face | VGG-Face model | Trung bình |
| Facenet512 | FaceNet với 512 dimensions | Cao |
| OpenFace | OpenFace model | Trung bình |
| DeepFace | Facebook DeepFace | Cao |
| DeepID | DeepID model | Trung bình |
| Dlib | Dlib face recognition | Thấp |
| ArcFace | ArcFace model | Rất cao |
| SFace | SFace model | Cao |

## Giao diện web

Truy cập http://127.0.0.1:5000 để sử dụng giao diện web đơn giản:
- Upload 2 ảnh khuôn mặt
- Chọn model nhận dạng
- Xem kết quả so sánh

## Lỗi thường gặp

### 1. ModuleNotFoundError: No module named 'deepface'
```bash
pip install deepface
```

### 2. ValueError: You have tensorflow 2.19.0 and this requires tf-keras package
```bash
pip install tf-keras
```

### 3. File upload error
- Kiểm tra định dạng file (chỉ hỗ trợ: png, jpg, jpeg, gif, bmp)
- Kiểm tra kích thước file (không quá lớn)
- Đảm bảo ảnh có chứa khuôn mặt rõ ràng

## Triển khai production

Để triển khai production, sử dụng WSGI server như Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 src.main:app
```

## Bảo mật

- API không yêu cầu authentication (có thể thêm nếu cần)
- File upload được validate định dạng
- Sử dụng temporary directory để xử lý file
- CORS được enable cho phép cross-origin requests

## Hiệu năng

- Thời gian xử lý: 2-5 giây/request (tùy thuộc model và kích thước ảnh)
- Memory usage: ~1-2GB (do load model AI)
- Có thể cache model để tăng tốc độ

## License

MIT License

