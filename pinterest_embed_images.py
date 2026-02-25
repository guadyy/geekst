#!/usr/bin/env python3
"""
Pinterest 图片下载并嵌入Excel
"""

import sys
import pandas as pd
import requests
import os
from PIL import Image
from io import BytesIO
from openpyxl import load_workbook
from openpyxl.drawing.image import Image as OpenpyxlImage
from openpyxl.styles import Alignment
from datetime import datetime

def download_image(url, save_dir, index):
    """下载图片"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=15)
        if response.status_code == 200:
            filename = f"pin_{index}.jpg"
            filepath = os.path.join(save_dir, filename)
            with open(filepath, 'wb') as f:
                f.write(response.content)
            return filepath
    except Exception as e:
        print(f"下载图片失败 (索引 {index}): {e}")
    return None

def embed_images_in_excel(excel_path, image_dir):
    """将图片嵌入Excel"""
    try:
        print("\n开始将图片嵌入Excel...")
        
        # 加载Excel文件
        wb = load_workbook(excel_path)
        ws = wb.active
        
        # 设置行高和列宽
        ws.row_dimensions[1].height = 30  # 标题行
        
        # 获取数据行数
        max_row = ws.max_row
        
        # 插入"本地图片"列
        ws.insert_cols(3, 1)
        ws.cell(row=1, column=3, value="本地图片")
        
        # 设置图片列宽
        ws.column_dimensions['C'].width = 20
        ws.column_dimensions['D'].width = 50  # 图片URL列
        
        print(f"开始处理 {max_row - 1} 行数据...")
        
        # 逐行处理
        for row_idx in range(2, max_row + 1):
            try:
                # 获取图片URL
                image_url = ws.cell(row=row_idx, column=4).value
                
                # 获取ID（第1列）
                pin_id = ws.cell(row=row_idx, column=1).value
                
                if image_url:
                    # 下载图片
                    image_path = download_image(image_url, image_dir, pin_id)
                    
                    if image_path:
                        # 记录本地图片路径
                        ws.cell(row=row_idx, column=3, value=image_path)
                        
                        # 嵌入图片
                        img = OpenpyxlImage(image_path)
                        
                        # 调整图片大小
                        img.width = 120
                        img.height = 120
                        
                        # 添加到Excel
                        ws.add_image(img, f'C{row_idx}')
                        
                        # 调整行高以适应图片
                        ws.row_dimensions[row_idx].height = 100
                        
                        print(f"  ✓ 第 {row_idx} 行: 图片嵌入成功")
                    else:
                        print(f"  ✗ 第 {row_idx} 行: 图片下载失败")
                
                # 每10行保存一次
                if row_idx % 10 == 0:
                    wb.save(excel_path)
                    print(f"  已保存进度...")
                    
            except Exception as e:
                print(f"  ✗ 第 {row_idx} 行处理失败: {e}")
                continue
        
        # 保存最终版本
        wb.save(excel_path)
        print("\n✓ 图片嵌入完成！")
        print(f"  Excel文件: {excel_path}")
        print(f"  图片目录: {image_dir}")
        
        return excel_path, image_dir
        
    except Exception as e:
        print(f"\n✗ 嵌入图片失败: {e}")
        import traceback
        traceback.print_exc()
        return None, None

def main():
    # 检查参数
    if len(sys.argv) < 2:
        print("使用方法: python3 pinterest_embed_images.py <excel文件路径>")
        print("示例: python3 pinterest_embed_images.py /tmp/pinterest_analysis/pinterest_light_20260224_212615.xlsx")
        sys.exit(1)
    
    excel_path = sys.argv[1]
    
    print("="*60)
    print(" Pinterest 图片嵌入Excel工具".center(60))
    print("="*60)
    
    # 创建图片保存目录
    base_dir = os.path.dirname(excel_path)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    image_dir = os.path.join(base_dir, f'images_{timestamp}')
    os.makedirs(image_dir, exist_ok=True)
    
    print(f"\nExcel文件: {excel_path}")
    print(f"图片目录: {image_dir}")
    
    # 嵌入图片
    result_excel, result_image_dir = embed_images_in_excel(excel_path, image_dir)
    
    if result_excel and result_image_dir:
        print("\n" + "="*60)
        print("✓ 处理完成！".center(60))
        print("="*60)
        print(f"\n📊 Excel文件: {result_excel}")
        print(f"📁 图片目录: {result_image_dir}")
        print(f"\n💡 提示: 打开Excel文件即可看到嵌入的图片")
    else:
        print("\n❌ 处理失败")

if __name__ == '__main__':
    main()
