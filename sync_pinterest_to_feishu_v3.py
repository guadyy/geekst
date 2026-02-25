#!/usr/bin/env python3
"""
将 Pinterest 数据同步到 Feishu Bitable - 修复版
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
        
        # 显示前3条数据
        print("\n原始数据（前3条）：")
        for i in range(min(3, len(df))):
            row = df.iloc[i]
            print(f"  第{i+1}行: {row['ID']} | {row['描述'][:50]} | {row['热度(保存数)']}")
        
        # 准备导入数据
        # 明确指定列名，确保顺序正确
        import_data = df[['ID', '描述', '热度(保存数)', '时间']].copy()
        
        # 重命名列
        import_data = import_data.rename(columns={
            'ID': 'ID',
            '描述': '描述',
            '热度(保存数)': '热度',
            '时间': '时间'
        })
        
        # 添加额外列
        import_data['Hashtag'] = 'light'
        import_data['来源'] = 'Pinterest'
        import_data['状态'] = '待分析'
        
        # 重新排列列顺序
        import_data = import_data[['ID', 'Hashtag', '描述', '热度', '状态', '来源', '时间']]
        
        # 转换为字典列表
        data_for_json = import_data.to_dict('records')
        
        print(f"\n2. 准备导入的数据: {len(data_for_json)} 条")
        print(f"✓ 列顺序: {list(import_data.columns)}")
        
        # 保存为 JSON 文件
        json_output_path = '/tmp/pinterest_analysis/pinterest_for_feishu.json'
        with open(json_output_path, 'w', encoding='utf-8') as f:
            json.dump(data_for_json, f, ensure_ascii=False, indent=2)
        
        print(f"✓ JSON 文件已保存: {json_output_path}")
        
        # 显示第1条导入数据
        print("\n第1条导入数据示例:")
        print(json.dumps(data_for_json[0], ensure_ascii=False, indent=2))
        
        # 生成统计
        saves = import_data['热度'].tolist()
        valid_saves = [int(s) for s in saves if pd.notna(s)]
        
        print("\n3. 数据统计:")
        print(f"  总记录数: {len(data_for_json)}")
        if valid_saves:
            print(f"  总热度: {sum(valid_saves):,}")
            print(f"  平均热度: {int(sum(valid_saves)/len(valid_saves)):,}")
            print(f"  最高热度: {max(valid_saves):,}")
            print(f"  最低热度: {min(valid_saves):,}")
            
            # 热度分布
            high_count = sum(1 for s in valid_saves if s >= 20000)
            medium_count = sum(1 for s in valid_saves if 5000 <= s < 20000)
            low_count = sum(1 for s in valid_saves if s < 5000)
            
            print(f"\n热度分布:")
            print(f"  高热度 (≥20k): {high_count} 条 ({high_count/len(valid_saves)*100:.1f}%)")
            print(f"  中热度 (5k-20k): {medium_count} 条 ({medium_count/len(valid_saves)*100:.1f}%)")
            print(f"  低热度 (<5k): {low_count} 条 ({low_count/len(valid_saves)*100:.1f}%)")
        
        print("\n" + "="*60)
        print("✓ 数据准备完成！".center(60))
        print("="*60)
        
        print("\n📁 文件位置:")
        print(f"  Excel: {excel_path}")
        print(f"  JSON: {json_output_path}")
        print(f"  图片: /tmp/pinterest_analysis/images_20260224_224106/ (162张)")
        
        print("\n💡 导入到 Feishu Bitable 的步骤:")
        print("  1. 打开 Feishu 网页: https://www.feishu.cn/")
        print("  2. 创建新的多维表格 (Bitable)")
        print("  3. 在表格中点击 '导入'")
        print("  4. 选择 JSON 文件并上传")
        print(f"     文件: {json_output_path}")
        
        print("\n📊 表格字段映射:")
        print("  - ID: 文本")
        print("  - Hashtag: 文本")
        print("  - 描述: 文本")
        print("  - 热度: 数字")
        print("  - 状态: 文本")
        print("  - 来源: 文本")
        print("  - 时间: 日期时间")
        
        return json_output_path
        
    except Exception as e:
        print(f"\n✗ 处理失败: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == '__main__':
    sync_to_feishu()
