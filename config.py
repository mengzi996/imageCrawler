# 配置文件
import os

# 项目配置
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(PROJECT_ROOT, 'images')

# 百度图片爬取配置
BAIDU_IMAGE_CONFIG = {
    'base_url': 'https://image.baidu.com/',
    'search_url': 'https://image.baidu.com/search/acjson',
    'headers': {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Referer': 'https://image.baidu.com/',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    },
    'search_params': {
        'tn': 'resultjson_com',
        'ipn': 'rj',
        'ct': '201326592',
        'fp': 'result',
        'gsm': '1e',
        'cb': 'callback'
    }
}

# 图片下载配置
DOWNLOAD_CONFIG = {
    'timeout': 15,                    # 下载超时时间（秒）
    'max_retries': 3,                 # 下载失败重试次数
    'delay_between_requests': 2,      # 请求间隔（秒）- 百度图片建议2秒以上
    'max_images_per_plant': 2,        # 每个植物最多下载的图片数量
    'min_image_size': 50,             # 最小图片尺寸（KB）- 降低要求以获取更多图片
    'supported_formats': ['.jpg', '.jpeg', '.png', '.gif', '.bmp'],
    'plant_delay': 3                  # 植物之间的间隔时间（秒）
}

# 创建必要的目录
os.makedirs(IMAGES_DIR, exist_ok=True)
