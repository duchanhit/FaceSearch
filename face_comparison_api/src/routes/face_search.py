from flask import Blueprint, jsonify, request
from werkzeug.utils import secure_filename
import os
import json
import tempfile
import numpy as np
from deepface import DeepFace
import logging

face_search_bp = Blueprint('face_search', __name__)

# Cấu hình logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Các định dạng file được phép
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

# Đường dẫn file embeddings
from flask import current_app

def get_embeddings_file():
    return current_app.config.get('EMBEDDINGS_FILE', '/home/ubuntu/face_comparison_api/image_embeddings.json')

def get_image_repository_dir():
    return current_app.config.get('IMAGE_REPOSITORY_DIR', '/home/ubuntu/image_repository')

def allowed_file(filename):
    """Kiểm tra xem file có định dạng được phép không"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def cosine_similarity(a, b):
    """Tính độ tương tự cosine giữa hai vector"""
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def load_embeddings():
    """Load embeddings từ file JSON"""
    try:
        embeddings_file = get_embeddings_file()
        with open(embeddings_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.error(f"Embeddings file not found: {get_embeddings_file()}")
        return []
    except Exception as e:
        logger.error(f"Error loading embeddings: {e}")
        return []

@face_search_bp.route('/search', methods=['POST'])
def search_similar_faces():
    """
    API endpoint để tìm kiếm khuôn mặt tương tự trong kho ảnh
    Nhận một file ảnh và trả về danh sách ảnh tương tự
    """
    try:
        # Kiểm tra xem có file ảnh không
        if 'image' not in request.files:
            return jsonify({
                'error': 'Vui lòng cung cấp ảnh cần tìm kiếm (image)'
            }), 400
        
        file = request.files['image']
        
        # Kiểm tra xem file có được chọn không
        if file.filename == '':
            return jsonify({
                'error': 'Vui lòng chọn file ảnh hợp lệ'
            }), 400
        
        # Kiểm tra định dạng file
        if not allowed_file(file.filename):
            return jsonify({
                'error': 'Định dạng file không được hỗ trợ. Vui lòng sử dụng: png, jpg, jpeg, gif, bmp'
            }), 400
        
        # Lấy threshold từ request (mặc định là 0.6)
        threshold = float(request.form.get('threshold', 0.6))
        
        # Lấy số lượng kết quả tối đa (mặc định là 5)
        max_results = int(request.form.get('max_results', 5))
        
        # Load embeddings từ kho ảnh
        embeddings_data = load_embeddings()
        if not embeddings_data:
            return jsonify({
                'error': 'Không thể load dữ liệu kho ảnh'
            }), 500
        
        # Tạo thư mục tạm để lưu file
        with tempfile.TemporaryDirectory() as temp_dir:
            # Lưu file tạm thời
            filename = secure_filename(file.filename)
            filepath = os.path.join(temp_dir, filename)
            file.save(filepath)
            
            logger.info(f"Đã lưu file tạm: {filepath}")
            
            # Tạo embedding cho ảnh input
            try:
                input_embedding = DeepFace.represent(
                    img_path=filepath, 
                    model_name="Facenet",
                    enforce_detection=False
                )[0]["embedding"]
            except Exception as e:
                return jsonify({
                    'error': f'Không thể xử lý ảnh: {str(e)}'
                }), 400
            
            # So sánh với tất cả embeddings trong kho
            similarities = []
            for item in embeddings_data:
                try:
                    similarity = cosine_similarity(input_embedding, item["embedding"])
                    similarities.append({
                        "filename": item["filename"],
                        "path": item["path"],
                        "similarity": float(similarity),
                        "distance": float(1 - similarity)
                    })
                except Exception as e:
                    logger.error(f"Error comparing with {item['filename']}: {e}")
                    continue
            
            # Sắp xếp theo độ tương tự giảm dần
            similarities.sort(key=lambda x: x["similarity"], reverse=True)
            
            # Lọc theo threshold và giới hạn số lượng kết quả
            results = [item for item in similarities if item["similarity"] >= threshold][:max_results]
            
            logger.info(f"Tìm thấy {len(results)} ảnh tương tự")
            
            # Trả về kết quả
            return jsonify({
                'success': True,
                'query_image': filename,
                'threshold': threshold,
                'total_found': len(results),
                'results': results,
                'message': f'Tìm thấy {len(results)} ảnh tương tự'
            })
            
    except Exception as e:
        logger.error(f"Lỗi khi tìm kiếm khuôn mặt: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Lỗi xử lý: {str(e)}'
        }), 500

@face_search_bp.route('/repository/info', methods=['GET'])
def get_repository_info():
    """
    API endpoint để lấy thông tin về kho ảnh
    """
    try:
        embeddings_data = load_embeddings()
        
        return jsonify({
            'success': True,
            'total_images': len(embeddings_data),
            'images': [
                {
                    'filename': item['filename'],
                    'path': item['path']
                } for item in embeddings_data
            ],
            'message': f'Kho ảnh có {len(embeddings_data)} ảnh'
        })
        
    except Exception as e:
        logger.error(f"Lỗi khi lấy thông tin kho ảnh: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Lỗi xử lý: {str(e)}'
        }), 500

@face_search_bp.route('/repository/rebuild', methods=['POST'])
def rebuild_embeddings():
    """
    API endpoint để rebuild embeddings cho kho ảnh
    """
    try:
        import subprocess
        result = subprocess.run([
            'python', 
            '/home/ubuntu/face_comparison_api/generate_embeddings.py'
        ], capture_output=True, text=True, cwd='/home/ubuntu/face_comparison_api')
        
        if result.returncode == 0:
            return jsonify({
                'success': True,
                'message': 'Đã rebuild embeddings thành công',
                'output': result.stdout
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Lỗi khi rebuild embeddings',
                'output': result.stderr
            }), 500
            
    except Exception as e:
        logger.error(f"Lỗi khi rebuild embeddings: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Lỗi xử lý: {str(e)}'
        }), 500

