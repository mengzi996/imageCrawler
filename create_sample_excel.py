#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建示例Excel文件，包含植物名称
"""

import pandas as pd

# 示例植物名称
plant_names = [
    "玫瑰",
    "向日葵", 
    "百合",
    "郁金香",
    "牡丹",
    "菊花",
    "兰花",
    "月季",
    "茉莉",
    "桂花"
]

# 创建DataFrame
df = pd.DataFrame({
    '植物名称': plant_names,
    '科属': ['蔷薇科', '菊科', '百合科', '百合科', '毛茛科', '菊科', '兰科', '蔷薇科', '木犀科', '木犀科'],
    '花期': ['春夏季', '夏季', '夏季', '春季', '春季', '秋季', '全年', '春夏季', '夏季', '秋季']
})

# 保存为Excel文件
excel_filename = '植物列表.xlsx'
df.to_excel(excel_filename, index=False, sheet_name='植物信息')

print(f"已创建示例Excel文件: {excel_filename}")
print(f"包含 {len(plant_names)} 个植物")
print("\n植物列表:")
for i, plant in enumerate(plant_names, 1):
    print(f"  {i}. {plant}")

print(f"\n文件已保存，现在可以运行主程序: python plant_image_crawler.py")
