#!/usr/bin/env python3
"""
Pinterest 图片下载并嵌入Excel v2
修复图片下载问题
"""

import sys
import pandas as pd
import requests
import os
import urllib.parse
from openpyxl import load_workbook
from openpyxl.drawing.image import Image as OpenpyxlImage
from datetime import datetime

def download_image(url, save_dir, index):
    """下载图片 - 改进版"""
    try:
        # 清理URL
        url = url.strip()
        if not url or not url.startswith('http'):
            return None
        
        # 添加请求头
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': 'https://www.pinterest.com/',
            'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9,zh-CN;q=0.8',
        }
        
        print(f"  正在下载: {url[:80]}...")
        
        # 下载图片
        response = requests.get(url, headers=headers, timeout=20)
        
        if response.status_code == 200:
            # 获取文件扩展名
            content_type = response.headers.get('content-type', '')
            if 'jpeg' in content_type or 'jpg' in content_type:
                ext = 'jpg'
            elif 'png' in content_type:
                ext = 'png'
            elif 'webp' in content_type:
                ext = 'webp'
            else:
                ext = 'jpg'
            
            filename = f"pin_{index:04d}.{ext}"
            filepath = os.path.join(save_dir, filename)
            
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            print(f"  ✓ 下载成功: {filename}")
            return filepath
        else:
            print(f"  ✗ HTTP错误: {response.status_code}")
            return None
            
    except requests.exceptions.Timeout:
        print(f"  ✗ 下载超时")
        return None
    except requests.exceptions.RequestException as e:
        print(f"  ✗ 请求错误: {e}")
        return None
    except Exception as e:
        print(f"  ✗ 未知错误: {e}")
        return None

def embed_images_in_excel(excel_path, image_dir):
    """将图片嵌入Excel"""
    try:
        print("\n开始将图片嵌入Excel...")
        
        # 加载Excel文件
        wb = load_workbook(excel_path)
        ws = wb.active
        
        # 设置图片列宽
        if '本地图片' not in ws.cell(row=1, column=1).value:
            ws.insert_cols(3, 1)
            ws.cell(row=1, column=3, value="本地图片")
        
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 60
        
        # 获取数据行数
        max_row = ws.max_row
        print(f"开始处理 {max_row - 1} 行数据...")
        
        # 逐行处理
        success_count = 0
        for row_idx in range(2, max_row + 1):
            try:
                # 获取图片URL（第2列）
                image_url = ws.cell(row=row_idx, column=2).value
                
                # 获取ID（第1列）
                pin_id = ws.cell(row=row_idx, column=1).value
                
                if image_url and isinstance(image_url, str) and image_url.startswith('http'):
                    # 下载图片
                    image_path = download_image(image_url, image_dir, pin_id)
                    
                    if image_path:
                        # 记录本地图片路径
                        ws.cell(row=row_idx, column=3, value=f"pin_{pin_id:04d}")
                        
                        # 嵌入图片
                        try:
                            img = OpenpyxlImage(image_path)
                            img.width = 120
                            img.height = 120
                            ws.add_image(img, f'C{row_idx}')
                            ws.row_dimensions[row_idx].height = 90
                            success_count += 1
                        except Exception as img_e:
                            print(f"  ✗ 嵌入图片失败: {img_e}")
                
                # 每处理10行保存一次
                if row_idx % 10 == 0:
                    wb.save(excel_path)
                    print(f"  已保存进度: {row_idx}/{max_row}")
                    
            except Exception as e:
                print(f"  ✗ 第 {row_idx} 行处理失败: {e}")
                continue
        
        # 保存最终版本
        wb.save(excel_path)
        
        print(f"\n✓ 图片嵌入完成！")
        print(f"  成功下载: {success_count}/{max_row-1} 张图片")
        print(f"  Excel文件: {excel_path}")
        print(f"  图片目录: {image_dir}")
        
        return excel_path, image_dir, success_count
        
    except Exception as e:
        print(f"\n✗ 嵌入图片失败: {e}")
        import traceback
        traceback.print_exc()
        return None, None, 0

def main():
    # 检查参数
    if len(sys.argv) < 2:
        print("使用方法: python3 pinterest_embed_images_v2.py <excel文件路径>")
        print("示例: python3 pinterest_embed_images_v2.py /tmp/pinterest_analysis/pinterest_light_20260224_212615.xlsx")
        sys.exit(1)
    
    excel_path = sys.argv[1]
    
    print("="*60)
    print(" Pinterest 图片嵌入Excel工具 v2".center(60))
    print("="*60)
    
    # 创建图片保存目录
    base_dir = os.path.dirname(excel_path)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    image_dir = os.path.join(base_dir, f'images_{timestamp}')
    os.makedirs(image_dir, exist_ok=True)
    
    print(f"\nExcel文件: {excel_path}")
    print(f"图片目录: {image_dir}")
    
    # 嵌入图片
    result_excel, result_image_dir, success_count = embed_images_in_excel(excel_path, image_dir)
    
    if result_excel and success_count > 0:
        print("\n" + "="*60)
        print("✓ 处理完成！".center(60))
        print("="*60)
        print(f"\n📊 Excel文件: {result_excel}")
        print(f"📁 图片目录: {result_image_dir}")
        print(f"📈 成功下载: {success_count} 张图片")
        print(f"\n💡 提示: 打开Excel文件即可看到嵌入的图片")
    else:
        print("\n❌ 处理失败或没有下载到图片")

if __name__ == '__main__':
    main()
