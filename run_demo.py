#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速演示脚本
自动创建示例Excel文件并运行爬虫程序
"""

import os
import subprocess
import sys

def check_python_version():
    """检查Python版本"""
    if sys.version_info < (3, 7):
        print("错误: 需要Python 3.7或更高版本")
        print(f"当前版本: {sys.version}")
        return False
    return True

def install_requirements():
    """安装依赖包"""
    print("正在安装Python依赖包...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ 依赖包安装完成")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ 依赖包安装失败: {e}")
        return False

def create_sample_excel():
    """创建示例Excel文件"""
    print("正在创建示例Excel文件...")
    try:
        subprocess.check_call([sys.executable, "create_sample_excel.py"])
        print("✓ 示例Excel文件创建完成")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ 示例Excel文件创建失败: {e}")
        return False

def run_crawler():
    """运行爬虫程序"""
    print("正在启动爬虫程序...")
    try:
        subprocess.check_call([sys.executable, "plant_image_crawler.py"])
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ 爬虫程序运行失败: {e}")
        return False
    except KeyboardInterrupt:
        print("\n程序被用户中断")
        return True

def main():
    """主函数"""
    print("=" * 50)
    print("植物图片批量爬虫 - 快速演示")
    print("=" * 50)
    
    # 检查Python版本
    if not check_python_version():
        return
    
    # 检查必要文件
    required_files = ['requirements.txt', 'plant_image_crawler.py', 'config.py', 'utils.py']
    missing_files = [f for f in required_files if not os.path.exists(f)]
    
    if missing_files:
        print(f"错误: 缺少必要文件: {missing_files}")
        return
    
    # 安装依赖
    if not install_requirements():
        print("请手动安装依赖包: pip install -r requirements.txt")
        return
    
    # 创建示例Excel文件
    if not create_sample_excel():
        print("请手动创建Excel文件或检查create_sample_excel.py脚本")
        return
    
    # 运行爬虫程序
    print("\n" + "=" * 50)
    print("准备就绪！开始运行爬虫程序...")
    print("=" * 50)
    
    run_crawler()

if __name__ == "__main__":
    main()
