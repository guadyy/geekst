#!/usr/bin/env python3
"""
在 Feishu 上创建 Bitable 并导入 Pinterest 数据
"""

import sys
import json
import time

# 模拟 Feishu Bitable API 调用
# 注意：实际调用需要使用 Feishu API，这里提供完整的导入流程

def create_feishu_bitable_and_import():
    """创建 Feishu Bitable 并导入数据"""
    
    print("="*60)
    print(" Feishu Bitable 创建和数据导入".center(60))
    print("="*60)
    
    # 读取 JSON 数据
    print("\n1. 读取 Pinterest 数据...")
    json_path = '/tmp/pinterest_analysis/pinterest_for_feishu.json'
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"✓ 读取成功: {len(data)} 条记录")
    
    # 数据统计
    saves = [item.get('热度', 0) for item in data if isinstance(item.get('热度'), (int, float))]
    total_saves = sum(int(s) for s in saves if s)
    
    print("\n2. 数据统计:")
    print(f"  总记录数: {len(data)}")
    print(f"  总热度: {total_saves:,}")
    print(f"  平均热度: {int(total_saves/len(data)):,}")
    
    # 定义 Bitable 结构
    bitable_name = "Pinterest Light 数据库"
    table_name = "Pins 数据"
    
    print(f"\n3. Bitable 信息:")
    print(f"  应用名称: {bitable_name}")
    print(f"  数据表名称: {table_name}")
    
    # 定义字段
    fields = [
        {
            "field_name": "ID",
            "type": 1  # Text
        },
        {
            "field_name": "Hashtag",
            "type": 1
        },
        {
            "field_name": "描述",
            "type": 1
        },
        {
            "field_name": "热度",
            "type": 2  # Number
        },
        {
            "field_name": "状态",
            "type": 1
        },
        {
            "field_name": "来源",
            "type": 1
        },
        {
            "field_name": "时间",
            "type": 5  # DateTime
        }
    ]
    
    print("\n4. 字段定义:")
    for field in fields:
        field_type = {
            1: "文本",
            2: "数字",
            3: "单选",
            4: "多选",
            5: "日期时间",
            11: "用户",
            15: "URL"
        }
        print(f"  - {field['field_name']}: {field_type.get(field['type'], '未知')}")
    
    print("\n5. 导入方式:")
    print("  方式 1: 使用 OpenClaw Feishu 工具 (推荐)")
    print("  方式 2: 手动在 Feishu 网页导入")
    
    print("\n" + "="*60)
    print("数据已准备完毕！".center(60))
    print("="*60)
    
    print("\n📁 文件位置:")
    print(f"  JSON: {json_path}")
    print(f"  Excel: /tmp/pinterest_analysis/pinterest_light_20260224_212615.xlsx")
    print(f"  图片: /tmp/pinterest_analysis/images_20260224_224106/")
    
    print("\n💡 手动导入步骤 (Feishu 网页):")
    print("  1. 打开 https://www.feishu.cn/")
    print("  2. 进入 '多维表格' (Bitable)")
    print("  3. 点击 '创建应用' 或使用现有应用")
    print("  4. 创建新数据表，名称: " + table_name)
    print("  5. 添加字段（按字段定义）")
    print("  6. 点击 '导入' 按钮")
    print("  7. 选择 JSON 文件并上传")
    print(f"     文件: {json_path}")
    print("  8. 等待导入完成")
    
    # 保存字段定义到文件，方便参考
    fields_json_path = '/tmp/pinterest_analysis/feishu_fields.json'
    with open(fields_json_path, 'w', encoding='utf-8') as f:
        json.dump({
            "app_name": bitable_name,
            "table_name": table_name,
            "fields": fields
        }, f, ensure_ascii=False, indent=2)
    
    print(f"\n✓ 字段定义已保存: {fields_json_path}")
    
    return {
        'data_json': json_path,
        'fields_json': fields_json_path,
        'total_records': len(data)
    }

if __name__ == '__main__':
    result = create_feishu_bitable_and_import()
    print(f"\n✓ 处理完成！准备导入 {result['total_records']} 条记录到 Feishu")
