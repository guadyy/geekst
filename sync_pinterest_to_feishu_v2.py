#!/usr/bin/env python3
"""
将 Pinterest 数据同步到 Feishu Bitable - 简化版
"""

import pandas as pd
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
        
        # 准备导入数据
        import_data = df[['ID', '描述', '热度(保存数)', '时间']].copy()
        
        # 添加有用的列
        import_data['Hashtag'] = 'light'
        import_data['来源'] = 'Pinterest'
        import_data['状态'] = '待分析'
        
        # 重命名列
        import_data.columns = [
            'ID', 'Hashtag', '描述', '热度(保存数)', '状态', '来源', '时间'
        ]
        
        # 转换为列表格式
        data_for_json = import_data.to_dict('records')
        
        print(f"\n2. 准备导入的数据: {len(data_for_json)} 条")
        
        # 保存为 JSON 文件
        json_output_path = '/tmp/pinterest_analysis/pinterest_for_feishu.json'
        with open(json_output_path, 'w', encoding='utf-8') as f:
            json.dump(data_for_json, f, ensure_ascii=False, indent=2)
        
        print(f"✓ JSON 文件已保存: {json_output_path}")
        
        # 生成统计
        saves = import_data['热度(保存数)'].tolist()
        # 过滤掉无效值
        valid_saves = [s for s in saves if pd.notna(s) and isinstance(s, (int, float))]
        
        print("\n3. 数据统计:")
        print(f"  总记录数: {len(data_for_json)}")
        print(f"  总热度: {sum(valid_saves):,}")
        print(f"  平均热度: {int(sum(valid_saves)/len(valid_saves)):,}")
        print(f"  最高热度: {max(valid_saves):,}")
        print(f"  最低热度: {min(valid_saves):,}")
        
        # 热度分布
        high_count = sum(1 for s in valid_saves if s >= 20000)
        medium_count = sum(1 for s in valid_saves if 5000 <= s < 20000)
        low_count = sum(1 for s in valid_saves if s < 5000)
        
        print(f"\n热度分布:")
        print(f"  高热度 (≥20k): {high_count} 条 ({high_count/len(saves)*100:.1f}%)")
        print(f"  中热度 (5k-20k): {medium_count} 条 ({medium_count/len(saves)*100:.1f}%)")
        print(f"  低热度 (<5k): {low_count} 条 ({low_count/len(saves)*100:.1f}%)")
        
        print("\n" + "="*60)
        print("✓ 数据准备完成！".center(60))
        print("="*60)
        
        print("\n📁 文件位置:")
        print(f"  Excel: {excel_path}")
        print(f"  JSON: {json_output_path}")
        print(f"  图片目录: /tmp/pinterest_analysis/images_20260224_224106/")
        
        print("\n💡 导入到 Feishu 的步骤:")
        print("  1. 打开 Feishu 网页")
        print("  2. 创建新的多维表格 (Bitable)")
        print("  3. 导入 JSON 文件")
        print(f"     文件: {json_output_path}")
        
        return json_output_path
        
    except Exception as e:
        print(f"\n✗ 处理失败: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == '__main__':
    sync_to_feishu()
