from flask import Blueprint, jsonify, request
from werkzeug.utils import secure_filename
import os
import tempfile
from deepface import DeepFace
import logging

face_bp = Blueprint('face', __name__)

# Cấu hình logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Các định dạng file được phép
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

def allowed_file(filename):
    """Kiểm tra xem file có định dạng được phép không"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@face_bp.route('/compare', methods=['POST'])
def compare_faces():
    """
    API endpoint để so sánh hai khuôn mặt
    Nhận hai file ảnh và trả về kết quả so sánh
    """
    try:
        # Kiểm tra xem có đủ 2 file ảnh không
        if 'image1' not in request.files or 'image2' not in request.files:
            return jsonify({
                'error': 'Vui lòng cung cấp cả hai ảnh (image1 và image2)'
            }), 400
        
        file1 = request.files['image1']
        file2 = request.files['image2']
        
        # Kiểm tra xem file có được chọn không
        if file1.filename == '' or file2.filename == '':
            return jsonify({
                'error': 'Vui lòng chọn file ảnh hợp lệ'
            }), 400
        
        # Kiểm tra định dạng file
        if not (allowed_file(file1.filename) and allowed_file(file2.filename)):
            return jsonify({
                'error': 'Định dạng file không được hỗ trợ. Vui lòng sử dụng: png, jpg, jpeg, gif, bmp'
            }), 400
        
        # Tạo thư mục tạm để lưu file
        with tempfile.TemporaryDirectory() as temp_dir:
            # Lưu file tạm thời
            filename1 = secure_filename(file1.filename)
            filename2 = secure_filename(file2.filename)
            
            filepath1 = os.path.join(temp_dir, filename1)
            filepath2 = os.path.join(temp_dir, filename2)
            
            file1.save(filepath1)
            file2.save(filepath2)
            
            logger.info(f"Đã lưu file tạm: {filepath1}, {filepath2}")
            
            # Lấy model từ request (mặc định là Facenet)
            model_name = request.form.get('model', 'Facenet')
            
            # Thực hiện so sánh khuôn mặt
            result = DeepFace.verify(
                img1_path=filepath1, 
                img2_path=filepath2, 
                model_name=model_name
            )
            
            logger.info(f"Kết quả so sánh: {result}")
            
            # Trả về kết quả
            return jsonify({
                'success': True,
                'verified': result['verified'],
                'distance': result['distance'],
                'threshold': result['threshold'],
                'model': result['model'],
                'detector_backend': result['detector_backend'],
                'similarity_metric': result['similarity_metric'],
                'similarity_percentage': round((1 - result['distance']) * 100, 2) if result['distance'] <= 1 else 0,
                'message': 'Cùng một người' if result['verified'] else 'Không phải cùng một người'
            })
            
    except Exception as e:
        logger.error(f"Lỗi khi so sánh khuôn mặt: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Lỗi xử lý: {str(e)}'
        }), 500

@face_bp.route('/models', methods=['GET'])
def get_available_models():
    """
    API endpoint để lấy danh sách các model có sẵn
    """
    models = [
        'VGG-Face',
        'Facenet',
        'Facenet512', 
        'OpenFace',
        'DeepFace',
        'DeepID',
        'Dlib',
        'ArcFace',
        'SFace'
    ]
    
    return jsonify({
        'success': True,
        'models': models,
        'default': 'Facenet',
        'description': 'Danh sách các model nhận dạng khuôn mặt có sẵn'
    })

@face_bp.route('/health', methods=['GET'])
def health_check():
    """
    API endpoint để kiểm tra trạng thái hoạt động của service
    """
    return jsonify({
        'success': True,
        'status': 'healthy',
        'message': 'Face comparison API đang hoạt động bình thường'
    })

