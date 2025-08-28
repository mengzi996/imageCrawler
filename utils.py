# 工具函数
import os
import requests
import time
from PIL import Image
from io import BytesIO
import hashlib
from urllib.parse import urlparse, unquote
import re

def sanitize_filename(filename):
    """清理文件名，移除非法字符"""
    # 移除或替换Windows文件名中的非法字符
    illegal_chars = r'[<>:"/\\|?*]'
    filename = re.sub(illegal_chars, '_', filename)
    # 限制文件名长度
    if len(filename) > 200:
        filename = filename[:200]
    return filename

def get_file_extension(url, content_type=None):
    """从URL或Content-Type获取文件扩展名"""
    # 从URL路径获取扩展名
    parsed_url = urlparse(url)
    path = unquote(parsed_url.path)
    ext = os.path.splitext(path)[1].lower()
    
    if ext and ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
        return ext
    
    # 从Content-Type获取扩展名
    if content_type:
        content_type = content_type.lower()
        if 'jpeg' in content_type or 'jpg' in content_type:
            return '.jpg'
        elif 'png' in content_type:
            return '.png'
        elif 'gif' in content_type:
            return '.gif'
        elif 'bmp' in content_type:
            return '.bmp'
    
    return '.jpg'  # 默认扩展名

def download_image(url, save_path, timeout=10, max_retries=3):
    """下载图片到指定路径"""
    for attempt in range(max_retries):
        try:
            response = requests.get(url, timeout=timeout, stream=True)
            response.raise_for_status()
            
            # 检查内容类型
            content_type = response.headers.get('content-type', '')
            if not any(img_type in content_type.lower() for img_type in ['image', 'jpeg', 'png', 'gif', 'bmp']):
                print(f"警告: {url} 可能不是图片文件 (Content-Type: {content_type})")
            
            # 保存图片
            with open(save_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            # 验证图片文件
            try:
                with Image.open(save_path) as img:
                    img.verify()
                return True
            except Exception as e:
                print(f"图片验证失败: {save_path}, 错误: {e}")
                os.remove(save_path)
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"下载失败 (尝试 {attempt + 1}/{max_retries}): {url}, 错误: {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # 指数退避
            else:
                return False
    
    return False

def get_image_size(file_path):
    """获取图片文件大小（KB）"""
    try:
        return os.path.getsize(file_path) / 1024
    except:
        return 0

def is_valid_image(file_path, min_size_kb=10):
    """验证图片文件是否有效"""
    try:
        # 检查文件大小
        if get_image_size(file_path) < min_size_kb:
            return False
        
        # 尝试打开图片
        with Image.open(file_path) as img:
            img.verify()
            return True
    except Exception:
        return False

def create_plant_directory(plant_name, base_dir):
    """为植物创建专门的目录"""
    plant_dir = os.path.join(base_dir, sanitize_filename(plant_name))
    os.makedirs(plant_dir, exist_ok=True)
    return plant_dir

def generate_unique_filename(base_path, extension):
    """生成唯一的文件名，避免重复"""
    counter = 1
    file_path = base_path + extension
    
    while os.path.exists(file_path):
        name_without_ext = base_path.rstrip('0123456789_')
        file_path = f"{name_without_ext}_{counter}{extension}"
        counter += 1
    
    return file_path
