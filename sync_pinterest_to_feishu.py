#!/usr/bin/env python3
"""
将 Pinterest 数据同步到 Feishu Bitable
"""

import sys
import pandas as pd
from openpyxl import load_workbook
import json

def sync_to_feishu():
    """同步数据到 Feishu"""
    try:
        print("="*60)
        print(" Pinterest 数据同步到 Feishu".center(60))
        print("="*60)
        
        # 读取 Excel 文件
        print("\n1. 读取 Excel 文件...")
        excel_path = '/tmp/pinterest_analysis/pinterest_light_20260224_212615.xlsx'
        df = pd.read_excel(excel_path)
        
        print(f"✓ 读取成功: {len(df)} 条数据")
        print(f"✓ 列名: {list(df.columns)}")
        
        # 打印数据示例
        print("\n数据示例（前3条）：")
        print(df.head(3).to_string(index=False))
        
        # 准备导入数据
        # 移除空列和图片URL列（太长）
        import_data = df[['ID', '描述', '热度(保存数)', '时间']].copy()
        
        # 确保热度列是数字类型
        import_data['热度(保存数)'] = pd.to_numeric(import_data['热度(保存数)'], errors='coerce').fillna(0).astype(int)
        
        # 添加一些有用的列
        import_data['Hashtag'] = 'light'
        import_data['来源'] = 'Pinterest'
        import_data['状态'] = '待分析'
        
        # 重命名列（中英文对照）
        import_data.columns = [
            'ID', 'Hashtag', '描述', '热度(保存数)', '状态', '来源', '时间'
        ]
        
        # 转换为列表格式（JSON可序列化）
        data_for_json = import_data.to_dict('records')
        
        print(f"\n准备导入的数据: {len(data_for_json)} 条")
        
        # 保存为 JSON 文件（方便查看和调试）
        json_output_path = '/tmp/pinterest_analysis/pinterest_for_feishu.json'
        import_data.to_json(json_output_path, orient='records', force_ascii=False, indent=2)
        print(f"✓ 数据已保存到: {json_output_path}")
        
        # 生成统计信息
        print("\n" + "="*60)
        print("数据统计".center(60))
        print("="*60)
        
        # 热度统计
        saves = import_data['热度(保存数)']
        saves = pd.to_numeric(saves, errors='coerce').fillna(0).astype(int).tolist()
        print(f"\n热度统计:")
        print(f"  总计: {sum(saves):,}")
        print(f"  平均: {int(sum(saves)/len(saves)):,}")
        print(f"  最高: {max(saves):,}")
        print(f"  最低: {min(saves):,}")
        
        # 热度分布
        high_count = sum(1 for s in saves if s >= 20000)
        medium_count = sum(1 for s in saves if 5000 <= s < 20000)
        low_count = sum(1 for s in saves if s < 5000)
        
        print(f"\n热度分布:")
        print(f"  高热度 (≥20k): {high_count} ({high_count/len(saves)*100:.1f}%)")
        print(f"  中热度 (5k-20k): {medium_count} ({medium_count/len(saves)*100:.1f}%)")
        print(f"  低热度 (<5k): {low_count} ({low_count/len(saves)*100:.1f}%)")
        
        print("\n" + "="*60)
        print("✓ 数据准备完成！".center(60))
        print("="*60)
        
        print("\n📁 文件位置:")
        print(f"  Excel: {excel_path}")
        print(f"  JSON: {json_output_path}")
        
        print("\n💡 下一步操作:")
        print("  1. 登录 Feishu 网页")
        print("  2. 创建新的 Bitable 应用")
        print("  3. 导入 JSON 文件: " + json_output_path)
        
        return json_output_path
        
    except Exception as e:
        print(f"\n✗ 处理失败: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == '__main__':
    sync_to_feishu()
