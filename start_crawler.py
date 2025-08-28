#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
植物图片爬虫启动脚本
专门用于从txt文件读取植物名称并爬取百度图片
"""

import os
import sys
import subprocess

def check_requirements():
    """检查必要的依赖包"""
    required_packages = [
        'requests',
        'Pillow',
        'lxml'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("缺少必要的依赖包:")
        for package in missing_packages:
            print(f"  - {package}")
        print("\n正在安装依赖包...")
        
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            print("✓ 依赖包安装完成")
            return True
        except subprocess.CalledProcessError:
            print("✗ 依赖包安装失败")
            print("请手动运行: pip install -r requirements.txt")
            return False
    
    return True

def check_files():
    """检查必要的文件"""
    required_files = [
        '植物名称列表.txt',
        'plant_image_crawler.py',
        'config.py',
        'utils.py'
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("缺少必要的文件:")
        for file in missing_files:
            print(f"  - {file}")
        return False
    
    return True

def show_plant_list():
    """显示植物列表预览"""
    try:
        with open('植物名称列表.txt', 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        if len(lines) > 1:
            print(f"\n植物列表预览（共 {len(lines)-1} 个植物）:")
            print("-" * 40)
            for i, line in enumerate(lines[1:6]):  # 显示前5个
                parts = line.strip().split()
                if len(parts) >= 2:
                    plant_name = parts[0]
                    image_name = ' '.join(parts[1:])
                    print(f"  {i+1}. {plant_name} -> {image_name}")
            
            if len(lines) > 6:
                print(f"  ... 还有 {len(lines)-6} 个植物")
            
            print("-" * 40)
    except Exception as e:
        print(f"读取植物列表失败: {e}")

def main():
    """主函数"""
    print("=" * 60)
    print("🌿 植物图片批量爬虫 - 百度图片专用版")
    print("=" * 60)
    
    # 检查文件
    if not check_files():
        print("\n请确保所有必要文件都在当前目录下")
        return
    
    # 显示植物列表
    show_plant_list()
    
    # 检查依赖
    if not check_requirements():
        return
    
    print("\n" + "=" * 60)
    print("准备就绪！开始爬取植物图片...")
    print("=" * 60)
    print("注意事项:")
    print("• 程序将从百度图片搜索每种植物")
    print("• 每种植物将下载2张图片")
    print("• 图片将按你指定的命名规则保存")
    print("• 程序会控制请求速度，避免被反爬虫检测")
    print("• 建议在网络稳定的环境下运行")
    print("=" * 60)
    
    try:
        # 询问是否继续
        choice = input("是否开始爬取？(y/n): ").lower().strip()
        if choice in ['y', 'yes', '是', 'Y']:
            print("\n启动爬虫程序...")
            subprocess.check_call([sys.executable, "plant_image_crawler.py"])
        else:
            print("\n你可以稍后手动运行: python plant_image_crawler.py")
            print("或者运行: python start_crawler.py")
    except KeyboardInterrupt:
        print("\n程序被用户中断")
    except subprocess.CalledProcessError as e:
        print(f"\n爬虫程序运行失败: {e}")

if __name__ == "__main__":
    main()
