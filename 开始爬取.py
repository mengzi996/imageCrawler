#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
植物图片爬虫 - 一键启动脚本
双击此文件即可开始爬取植物图片
"""

import os
import sys
import subprocess

def main():
    print("🌿 植物图片批量爬虫启动中...")
    print("=" * 50)
    
    # 检查Python版本
    if sys.version_info < (3, 7):
        print("❌ 错误: 需要Python 3.7或更高版本")
        print(f"当前版本: {sys.version}")
        input("按回车键退出...")
        return
    
    # 检查必要文件
    required_files = ['植物名称列表.txt', 'plant_image_crawler.py']
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("❌ 缺少必要文件:")
        for file in missing_files:
            print(f"  - {file}")
        input("按回车键退出...")
        return
    
    # 显示植物列表预览
    try:
        with open('植物名称列表.txt', 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        if len(lines) > 1:
            print(f"📋 找到 {len(lines)-1} 个植物:")
            print("-" * 30)
            for i, line in enumerate(lines[1:6]):  # 显示前5个
                parts = line.strip().split()
                if len(parts) >= 2:
                    plant_name = parts[0]
                    image_name = ' '.join(parts[1:])
                    print(f"  {i+1}. {plant_name}")
            
            if len(lines) > 6:
                print(f"  ... 还有 {len(lines)-6} 个植物")
            print("-" * 30)
    except Exception as e:
        print(f"⚠️ 读取植物列表失败: {e}")
    
    print("\n🚀 准备开始爬取...")
    print("• 来源: 百度图片")
    print("• 数量: 每种植物2张图片")
    print("• 保存: images/ 文件夹")
    print("• 命名: 按你的规则自动命名")
    print("=" * 50)
    
    try:
        # 自动开始爬取
        print("正在启动爬虫程序...")
        subprocess.check_call([sys.executable, "plant_image_crawler.py"])
    except KeyboardInterrupt:
        print("\n⏹️ 程序被用户中断")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ 爬虫程序运行失败: {e}")
    except Exception as e:
        print(f"\n❌ 程序运行出错: {e}")
    
    print("\n程序结束")
    input("按回车键退出...")

if __name__ == "__main__":
    main()
