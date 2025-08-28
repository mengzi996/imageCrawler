#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
处理植物名称列表文件，转换为Excel格式并运行爬虫程序
"""

import pandas as pd
import os
import subprocess
import sys

def read_plant_list_txt(txt_file_path):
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

def create_excel_from_plant_list(plant_data, excel_filename):
    """根据植物数据创建Excel文件"""
    try:
        df = pd.DataFrame(plant_data)
        df.to_excel(excel_filename, index=False, sheet_name='植物信息')
        print(f"Excel文件创建成功: {excel_filename}")
        return True
    except Exception as e:
        print(f"创建Excel文件失败: {e}")
        return False

def run_crawler():
    """运行爬虫程序"""
    print("正在启动爬虫程序...")
    try:
        subprocess.check_call([sys.executable, "plant_image_crawler.py"])
        return True
    except subprocess.CalledProcessError as e:
        print(f"爬虫程序运行失败: {e}")
        return False
    except KeyboardInterrupt:
        print("\n程序被用户中断")
        return True

def main():
    """主函数"""
    print("=" * 50)
    print("植物名称列表处理程序")
    print("=" * 50)
    
    # 检查植物名称列表文件
    txt_file = "植物名称列表.txt"
    if not os.path.exists(txt_file):
        print(f"错误: 找不到文件 {txt_file}")
        print("请确保植物名称列表.txt文件在当前目录下")
        return
    
    # 读取植物名称列表
    print(f"正在读取文件: {txt_file}")
    plant_data = read_plant_list_txt(txt_file)
    
    if not plant_data:
        print("没有读取到植物数据，程序退出")
        return
    
    # 显示前几个植物信息
    print("\n前5个植物信息:")
    for i, plant in enumerate(plant_data[:5]):
        print(f"  {i+1}. {plant['植物名称']} -> {plant['目标图片名称']}")
    
    if len(plant_data) > 5:
        print(f"  ... 还有 {len(plant_data) - 5} 个植物")
    
    # 创建Excel文件
    excel_filename = "植物名称列表.xlsx"
    if create_excel_from_plant_list(plant_data, excel_filename):
        print(f"\n✓ Excel文件已创建: {excel_filename}")
        print(f"✓ 包含 {len(plant_data)} 个植物")
        
        # 询问是否立即运行爬虫
        print("\n" + "=" * 50)
        print("Excel文件创建完成！")
        print("现在可以运行爬虫程序来下载植物图片")
        print("=" * 50)
        
        try:
            choice = input("是否立即运行爬虫程序？(y/n): ").lower().strip()
            if choice in ['y', 'yes', '是', 'Y']:
                run_crawler()
            else:
                print(f"\n你可以稍后手动运行: python plant_image_crawler.py")
                print(f"Excel文件: {excel_filename}")
        except KeyboardInterrupt:
            print("\n程序退出")
    else:
        print("Excel文件创建失败，请检查错误信息")

if __name__ == "__main__":
    main()
