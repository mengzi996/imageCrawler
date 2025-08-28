#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
植物图片批量爬虫程序
功能：从txt文件读取植物名称，批量从百度图片搜索并下载植物图片
"""

import os
import time
import json
import requests
from urllib.parse import quote
import re
from config import DOWNLOAD_CONFIG, IMAGES_DIR
from utils import (
    sanitize_filename, get_file_extension, download_image, 
    create_plant_directory, generate_unique_filename, is_valid_image
)

class PlantImageCrawler:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Referer': 'https://image.baidu.com/',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
            # 注意：不设置Accept-Encoding，让requests自动处理压缩
        })
        
    def read_plant_list_txt(self, txt_file_path):
        """读取植物名称列表.txt文件"""
        plant_data = []
        
        try:
            with open(txt_file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # 跳过第一行（标题行）
            for line in lines[1:]:
                line = line.strip()
                if line:
                    # 分割植物名称和图片名称
                    parts = line.split()
                    if len(parts) >= 2:
                        plant_name = parts[0]
                        # 图片名称可能包含空格，所以取剩余部分
                        image_name = ' '.join(parts[1:])
                        plant_data.append({
                            '植物名称': plant_name,
                            '目标图片名称': image_name
                        })
            
            print(f"成功读取 {len(plant_data)} 个植物信息")
            return plant_data
            
        except Exception as e:
            print(f"读取文件失败: {e}")
            return []
    
    def search_images_baidu(self, plant_name, max_images=2):
        """使用百度图片搜索植物图片"""
        # 尝试第一个搜索方法
        image_urls = self._search_baidu_method1(plant_name, max_images)
        
        # 如果第一个方法失败，尝试第二个方法
        if not image_urls:
            print(f"第一个搜索方法失败，尝试备用方法...")
            image_urls = self._search_baidu_method2(plant_name, max_images)
        
        return image_urls
    
    def _search_baidu_method1(self, plant_name, max_images):
        """百度图片搜索方法1：使用acjson API"""
        try:
            # 使用正确的百度图片搜索API参数，根据真实API结构
            search_url = "https://image.baidu.com/search/acjson"
            params = {
                'tn': 'resultjson_com',
                'word': plant_name,  # 植物名称，会自动进行URL编码
                'pn': '0',  # 从第一页开始
                'rn': max_images * 8  # 多搜索一些，因为有些可能无效
            }
            
            print(f"正在搜索 '{plant_name}' 的图片...")
            print(f"请求URL: {search_url}")
            print(f"请求参数: {params}")
            print(f"请求头: {dict(self.session.headers)}")
            
            # 移除Accept-Encoding头，让requests自动处理压缩
            headers = self.session.headers.copy()
            if 'Accept-Encoding' in headers:
                del headers['Accept-Encoding']
            
            response = self.session.get(search_url, params=params, headers=headers, timeout=15)
            print(f"响应状态码: {response.status_code}")
            print(f"响应头: {dict(response.headers)}")
            
            response.raise_for_status()
            
            # 获取响应内容，requests会自动处理压缩
            content = response.text
            print(f"响应内容长度: {len(content)} 字符")
            print(f"响应内容前200字符: {content[:200]}")
            
            try:
                data = json.loads(content)
                print(f"JSON解析成功，数据类型: {type(data)}")
                print(f"JSON数据结构: {list(data.keys()) if isinstance(data, dict) else '非字典类型'}")
                
                image_urls = []
                
                # 根据真实API结构，图片在 data 数组中
                if 'data' in data and isinstance(data['data'], list):
                    images_array = data['data']
                    print(f"找到data数组，包含 {len(images_array)} 个图片项目")
                    
                    for i, image_item in enumerate(images_array):
                        if isinstance(image_item, dict):
                            print(f"  图片项目 {i}: {list(image_item.keys())}")
                            
                            # 优先使用 thumbURL 字段，这通常是可访问的百度图片
                            if 'thumbURL' in image_item and image_item['thumbURL']:
                                url = image_item['thumbURL']
                                if url.startswith('http') and self._is_downloadable_url(url):
                                    image_urls.append(url)
                                    print(f"    找到thumbURL: {url}")
                                    if len(image_urls) >= max_images * 2:  # 收集更多URL作为备用
                                        break
                            
                            # 备用字段：middleURL（中等尺寸）
                            elif 'middleURL' in image_item and image_item['middleURL']:
                                url = image_item['middleURL']
                                if url.startswith('http') and self._is_downloadable_url(url):
                                    image_urls.append(url)
                                    print(f"    找到middleURL: {url}")
                                    if len(image_urls) >= max_images * 2:  # 收集更多URL作为备用
                                        break
                            
                            # 最后使用 objURL 字段，但需要过滤
                            elif 'objURL' in image_item and image_item['objURL']:
                                url = image_item['objURL']
                                if url.startswith('http') and self._is_downloadable_url(url):
                                    image_urls.append(url)
                                    print(f"    找到objURL: {url}")
                                    if len(image_urls) >= max_images * 2:  # 收集更多URL作为备用
                                        break
                        else:
                            print(f"  图片项目 {i} 不是字典类型: {type(image_item)}")
                else:
                    print("未找到data字段或data不是数组类型")
                    if 'data' in data:
                        print(f"data字段类型: {type(data['data'])}")
                        if isinstance(data['data'], dict):
                            print(f"data字段内容: {list(data['data'].keys())}")
                    print(f"可用字段: {list(data.keys()) if isinstance(data, dict) else '非字典类型'}")
                
                print(f"百度搜索方法1 '{plant_name}' 找到 {len(image_urls)} 张图片")
                return image_urls
                
            except json.JSONDecodeError as e:
                print(f"JSON解析失败: {e}")
                print(f"尝试解析的内容: {content[:500]}...")
                # 如果JSON解析失败，尝试正则表达式提取
                return self.extract_urls_regex(content, max_images * 2)
            
        except Exception as e:
            print(f"百度图片搜索方法1失败 '{plant_name}': {e}")
            print(f"异常类型: {type(e)}")
            import traceback
            print(f"异常堆栈: {traceback.format_exc()}")
            return []
    
    def _is_downloadable_url(self, url):
        """检查URL是否可下载，过滤掉有访问限制的图片源"""
        # 过滤掉抖音等有访问限制的图片源
        blocked_domains = [
            'douyinpic.com',
            'douyin.com',
            'p3-pc-sign.douyinpic.com',
            'p9-pc-sign.douyinpic.com'
        ]
        
        for domain in blocked_domains:
            if domain in url:
                print(f"    过滤掉受限图片源: {url}")
                return False
        
        # 优先选择百度自己的图片源
        preferred_domains = [
            'img0.baidu.com',
            'img1.baidu.com', 
            'img2.baidu.com',
            'img3.baidu.com',
            'img4.baidu.com',
            'img5.baidu.com',
            'img6.baidu.com',
            'img7.baidu.com',
            'img8.baidu.com',
            'img9.baidu.com',
            'pics0.baidu.com',
            'pics1.baidu.com',
            'pics2.baidu.com',
            'pics3.baidu.com',
            'pics4.baidu.com',
            'pics5.baidu.com',
            'pics6.baidu.com',
            'pics7.baidu.com',
            'safe-img.xhscdn.com'  # 小红书图片源，通常可访问
        ]
        
        for domain in preferred_domains:
            if domain in url:
                print(f"    优先选择图片源: {url}")
                return True
        
        # 其他图片源也允许，但标记为普通优先级
        print(f"    普通优先级图片源: {url}")
        return True
    
    def _search_baidu_method2(self, plant_name, max_images):
        """百度图片搜索方法2：使用备用API"""
        try:
            search_url = "https://image.baidu.com/search/acjson"
            params = {
                'tn': 'resultjson_com',
                'word': plant_name,
                'pn': '0',
                'rn': max_images * 5  # 增加搜索数量
            }
            
            print(f"尝试备用搜索方法...")
            print(f"请求URL: {search_url}")
            print(f"请求参数: {params}")
            
            # 移除Accept-Encoding头，让requests自动处理压缩
            headers = self.session.headers.copy()
            if 'Accept-Encoding' in headers:
                del headers['Accept-Encoding']
            
            response = self.session.get(search_url, params=params, headers=headers, timeout=15)
            print(f"响应状态码: {response.status_code}")
            
            response.raise_for_status()
            
            # 获取响应内容，requests会自动处理压缩
            content = response.text
            print(f"备用方法响应内容长度: {len(content)} 字符")
            print(f"备用方法响应内容前200字符: {content[:200]}")
            
            try:
                # 尝试JSON解析
                data = json.loads(content)
                print(f"备用方法JSON解析成功")
                
                image_urls = []
                
                # 检查是否有 data 数组结构
                if 'data' in data and isinstance(data['data'], list):
                    images_array = data['data']
                    print(f"备用方法找到data数组，包含 {len(images_array)} 个图片项目")
                    
                    for i, image_item in enumerate(images_array):
                        if isinstance(image_item, dict):
                            # 优先使用 thumbURL 字段
                            if 'thumbURL' in image_item and image_item['thumbURL']:
                                url = image_item['thumbURL']
                                if url and url.startswith('http') and self._is_downloadable_url(url):
                                    image_urls.append(url)
                                    print(f"    备用方法找到thumbURL: {url}")
                                    if len(image_urls) >= max_images:
                                        break
                            
                            # 备用字段：middleURL
                            elif 'middleURL' in image_item and image_item['middleURL']:
                                url = image_item['middleURL']
                                if url and url.startswith('http') and self._is_downloadable_url(url):
                                    image_urls.append(url)
                                    print(f"    备用方法找到middleURL: {url}")
                                    if len(image_urls) >= max_images:
                                        break
                            
                            # 最后使用 objURL 字段
                            elif 'objURL' in image_item and image_item['objURL']:
                                url = image_item['objURL']
                                if url and url.startswith('http') and self._is_downloadable_url(url):
                                    image_urls.append(url)
                                    print(f"    备用方法找到objURL: {url}")
                                    if len(image_urls) >= max_images:
                                        break
                
                if image_urls:
                    print(f"备用方法成功找到 {len(image_urls)} 张图片")
                    return image_urls[:max_images]
                else:
                    print("备用方法JSON解析成功但未找到图片，使用正则表达式")
                    return self.extract_urls_regex(content, max_images)
                    
            except json.JSONDecodeError as e:
                print(f"备用方法JSON解析失败: {e}")
                print(f"备用方法尝试解析的内容: {content[:500]}...")
                return self.extract_urls_regex(content, max_images)
            
        except Exception as e:
            print(f"百度图片搜索方法2失败 '{plant_name}': {e}")
            return []
    
    def extract_urls_regex(self, content, max_images, exclude_urls=None):
        """使用正则表达式提取图片URL（备用方法）"""
        if exclude_urls is None:
            exclude_urls = []
            
        try:
            print("使用正则表达式提取图片URL...")
            # 查找图片URL模式，优先使用objURL字段
            url_patterns = [
                r'"objURL":"([^"]+)"',      # 主要字段：直接图片URL
                r'"thumbURL":"([^"]+)"',    # 备用字段：缩略图
                r'"middleURL":"([^"]+)"',   # 备用字段：中等尺寸
                r'"hoverURL":"([^"]+)"',    # 备用字段：悬停图
                r'"objurl":"([^"]+)"',      # 备用字段：小写版本
                r'"thumburl":"([^"]+)"'     # 备用字段：小写版本
            ]
            
            all_urls = []
            for pattern in url_patterns:
                print(f"  尝试模式: {pattern}")
                matches = re.findall(pattern, content)
                print(f"    找到 {len(matches)} 个匹配")
                for match in matches:
                    if match.startswith('http'):
                        all_urls.append(match)
            
            # 过滤和排序URL，排除已失败的URL
            filtered_urls = []
            for url in all_urls:
                if (url not in exclude_urls and 
                    self._is_downloadable_url(url)):
                    filtered_urls.append(url)
                    if len(filtered_urls) >= max_images:
                        break
            
            print(f"正则表达式提取完成，共找到 {len(filtered_urls)} 个可下载的图片URL")
            return filtered_urls[:max_images]
            
        except Exception as e:
            print(f"正则表达式提取失败: {e}")
            import traceback
            print(f"异常堆栈: {traceback.format_exc()}")
            return []
    
    def download_plant_images(self, plant_name, target_image_name, image_urls, max_images=2):
        """下载植物图片"""
        if not image_urls:
            print(f"没有找到 '{plant_name}' 的图片URL")
            return 0
        
        # 直接使用images目录，不创建子目录
        plant_dir = IMAGES_DIR
        downloaded_count = 0
        failed_urls = []
        
        # 尝试下载图片，如果失败则继续尝试下一个
        for i, url in enumerate(image_urls):
            try:
                # 获取文件扩展名
                extension = get_file_extension(url)
                
                # 使用目标图片名称作为基础文件名
                base_filename = target_image_name.replace('.jpg', '').replace('.png', '').replace('.jpeg', '')
                if downloaded_count > 0:
                    # 如果不是第一张图片，添加序号
                    filename = generate_unique_filename(
                        os.path.join(plant_dir, f"{base_filename}_{downloaded_count + 1}"), 
                        extension
                    )
                else:
                    # 第一张图片使用原始名称
                    filename = generate_unique_filename(
                        os.path.join(plant_dir, base_filename), 
                        extension
                    )
                
                print(f"正在下载: {plant_name} - 图片 {downloaded_count + 1}/{max_images}")
                print(f"URL: {url}")
                print(f"保存到: {filename}")
                
                # 下载图片
                if download_image(url, filename, 
                                timeout=DOWNLOAD_CONFIG['timeout'],
                                max_retries=DOWNLOAD_CONFIG['max_retries']):
                    
                    # 验证下载的图片
                    if is_valid_image(filename, DOWNLOAD_CONFIG['min_image_size']):
                        downloaded_count += 1
                        print(f"✓ 成功下载: {filename}")
                        
                        # 如果已经下载够了，就停止
                        if downloaded_count >= max_images:
                            break
                    else:
                        print(f"✗ 图片验证失败: {filename}")
                        if os.path.exists(filename):
                            os.remove(filename)
                        failed_urls.append(url)
                else:
                    print(f"✗ 下载失败: {url}")
                    failed_urls.append(url)
                
                # 请求间隔
                if i < len(image_urls) - 1:
                    time.sleep(DOWNLOAD_CONFIG['delay_between_requests'])
                    
            except Exception as e:
                print(f"下载图片时出错: {e}")
                failed_urls.append(url)
                continue
        
        # 如果下载的图片不够，尝试搜索更多图片
        if downloaded_count < max_images:
            print(f"当前只下载了 {downloaded_count} 张图片，需要 {max_images} 张，尝试搜索更多图片...")
            additional_urls = self._search_more_images(plant_name, max_images - downloaded_count, failed_urls)
            
            if additional_urls:
                print(f"找到 {len(additional_urls)} 个额外的图片URL，继续下载...")
                for i, url in enumerate(additional_urls):
                    try:
                        # 获取文件扩展名
                        extension = get_file_extension(url)
                        
                        # 生成文件名
                        filename = generate_unique_filename(
                            os.path.join(plant_dir, f"{base_filename}_{downloaded_count + 1}"), 
                            extension
                        )
                        
                        print(f"正在下载额外图片: {plant_name} - 图片 {downloaded_count + 1}/{max_images}")
                        print(f"URL: {url}")
                        print(f"保存到: {filename}")
                        
                        # 下载图片
                        if download_image(url, filename, 
                                        timeout=DOWNLOAD_CONFIG['timeout'],
                                        max_retries=DOWNLOAD_CONFIG['max_retries']):
                            
                            # 验证下载的图片
                            if is_valid_image(filename, DOWNLOAD_CONFIG['min_image_size']):
                                downloaded_count += 1
                                print(f"✓ 成功下载额外图片: {filename}")
                                
                                # 如果已经下载够了，就停止
                                if downloaded_count >= max_images:
                                    break
                            else:
                                print(f"✗ 额外图片验证失败: {filename}")
                                if os.path.exists(filename):
                                    os.remove(filename)
                        else:
                            print(f"✗ 额外图片下载失败: {url}")
                        
                        # 请求间隔
                        if i < len(additional_urls) - 1:
                            time.sleep(DOWNLOAD_CONFIG['delay_between_requests'])
                            
                    except Exception as e:
                        print(f"下载额外图片时出错: {e}")
                        continue
        
        return downloaded_count
    
    def _search_more_images(self, plant_name, needed_count, exclude_urls=None):
        """搜索更多图片，用于补充下载失败的图片"""
        if exclude_urls is None:
            exclude_urls = []
        
        print(f"为 '{plant_name}' 搜索更多图片，需要 {needed_count} 张...")
        
        # 尝试使用不同的搜索参数
        search_url = "https://image.baidu.com/search/acjson"
        params = {
            'tn': 'resultjson_com',
            'word': plant_name,
            'pn': '1',  # 尝试第二页
            'rn': needed_count * 3  # 多搜索一些
        }
        
        try:
            # 移除Accept-Encoding头，让requests自动处理压缩
            headers = self.session.headers.copy()
            if 'Accept-Encoding' in headers:
                del headers['Accept-Encoding']
            
            response = self.session.get(search_url, params=params, headers=headers, timeout=15)
            response.raise_for_status()
            
            content = response.text
            print(f"额外搜索响应内容长度: {len(content)} 字符")
            
            try:
                data = json.loads(content)
                additional_urls = []
                
                if 'data' in data and isinstance(data['data'], list):
                    images_array = data['data']
                    print(f"额外搜索找到data数组，包含 {len(images_array)} 个图片项目")
                    
                    for i, image_item in enumerate(images_array):
                        if isinstance(image_item, dict):
                            # 优先使用 thumbURL 字段
                            if 'thumbURL' in image_item and image_item['thumbURL']:
                                url = image_item['thumbURL']
                                if (url.startswith('http') and 
                                    self._is_downloadable_url(url) and 
                                    url not in exclude_urls):
                                    additional_urls.append(url)
                                    print(f"    找到额外thumbURL: {url}")
                                    if len(additional_urls) >= needed_count:
                                        break
                            
                            # 备用字段：middleURL
                            elif 'middleURL' in image_item and image_item['middleURL']:
                                url = image_item['middleURL']
                                if (url.startswith('http') and 
                                    self._is_downloadable_url(url) and 
                                    url not in exclude_urls):
                                    additional_urls.append(url)
                                    print(f"    找到额外middleURL: {url}")
                                    if len(additional_urls) >= needed_count:
                                        break
                            
                            # 最后使用 objURL 字段
                            elif 'objURL' in image_item and image_item['objURL']:
                                url = image_item['objURL']
                                if (url.startswith('http') and 
                                    self._is_downloadable_url(url) and 
                                    url not in exclude_urls):
                                    additional_urls.append(url)
                                    print(f"    找到额外objURL: {url}")
                                    if len(additional_urls) >= needed_count:
                                        break
                
                print(f"额外搜索找到 {len(additional_urls)} 个新的图片URL")
                return additional_urls
                
            except json.JSONDecodeError:
                print("额外搜索JSON解析失败，使用正则表达式")
                return self.extract_urls_regex(content, needed_count, exclude_urls)
                
        except Exception as e:
            print(f"额外搜索失败: {e}")
            return []
    
    def crawl_all_plants(self, txt_file_path):
        """批量爬取所有植物的图片"""
        print("=" * 50)
        print("开始植物图片批量爬取（百度图片）")
        print("=" * 50)
        
        # 读取txt文件
        plant_data = self.read_plant_list_txt(txt_file_path)
        if not plant_data:
            print("没有找到植物数据，程序退出")
            return
        
        total_downloaded = 0
        
        for i, plant_info in enumerate(plant_data):
            plant_name = plant_info['植物名称']
            target_image_name = plant_info['目标图片名称']
            
            print(f"\n[{i+1}/{len(plant_data)}] 处理植物: {plant_name}")
            print(f"目标图片名称: {target_image_name}")
            print("-" * 30)
            
            # 搜索图片
            image_urls = self.search_images_baidu(plant_name, 2)  # 每种植物2张图片
            
            # 下载图片
            downloaded = self.download_plant_images(
                plant_name, 
                target_image_name,
                image_urls, 
                2  # 每种植物2张图片
            )
            
            total_downloaded += downloaded
            print(f"植物 '{plant_name}' 下载完成，共下载 {downloaded} 张图片")
            
            # 植物之间的间隔
            if i < len(plant_data) - 1:
                print("等待 3 秒后处理下一个植物...")
                time.sleep(3)
        
        print("\n" + "=" * 50)
        print(f"批量爬取完成！")
        print(f"总共处理了 {len(plant_data)} 个植物")
        print(f"总共下载了 {total_downloaded} 张图片")
        print(f"图片保存在: {IMAGES_DIR}")
        print("=" * 50)

def main():
    """主函数"""
    print("植物图片批量爬虫程序（百度图片）")
    print("=" * 30)
    
    # 检查txt文件
    txt_file = "植物名称列表.txt"
    if not os.path.exists(txt_file):
        print(f"错误: 找不到文件 {txt_file}")
        print("请确保植物名称列表.txt文件在当前目录下")
        return
    
    print(f"找到植物名称列表文件: {txt_file}")
    
    # 创建爬虫实例并开始爬取
    crawler = PlantImageCrawler()
    crawler.crawl_all_plants(txt_file)

if __name__ == "__main__":
    main()
