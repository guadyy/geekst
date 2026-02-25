#!/usr/bin/env python3
"""
使用 Feishu SDK 导入 Pinterest 数据到 Bitable
需要安装 Feishu SDK: pip3 install lark-oapi-sdk
"""

import json
import time

def import_guide():
    """提供导入指南"""
    
    print("="*60)
    print(" Feishu SDK 自动化导入方案".center(60))
    print("="*60)
    
    print("\n由于 OpenClaw Bitable 工具限制，推荐使用以下方法：")
    
    print("\n方案 1: 安装 Feishu SDK 并运行脚本（推荐）")
    print("-" * 60)
    print("\n1. 安装 Feishu Python SDK:")
    print("   pip3 install lark-oapi-sdk")
    
    print("\n2. 配置环境变量:")
    print("   export FEISHU_APP_ID=<你的app_id>")
    print("   export FEISHU_APP_SECRET=<你的app_secret>")
    print("   export FEISHU_BITABLE_APP_TOKEN=<your_bitable_token>")
    
    print("\n3. 运行导入脚本:")
    print("   python3 /root/import_to_feishu_bitable.py")
    
    print("\n" + "-"*60)
    print("方案 2: 手动导入到现有 Bitable（简单快速）")
    print("-" * 60)
    
    print("\n1. 打开 Feishu:")
    print("   https://www.feishu.cn/")
    
    print("\n2. 进入多维表格 (Bitable)")
    
    print("\n3. 点击'导入数据'")
    
    print("\n4. 上传 JSON 文件:")
    print("   /tmp/pinterest_analysis/pinterest_for_feishu.json")
    
    print("\n5. 映射字段:")
    print("   ID → ID (文本)")
    print("   Hashtag → Hashtag (文本)")
    print("   描述 → 描述 (文本)")
    print("   热度 → 热度 (数字)")
    print("   状态 → 状态 (文本)")
    print("   来源 → 来源 (文本)")
    print("   时间 → 时间 (日期)")
    
    print("\n" + "="*60)
    
    # 显示文件信息
    print("\n📁 准备导入的数据文件:")
    print("   JSON: /tmp/pinterest_analysis/pinterest_for_feishu.json")
    
    with open('/tmp/pinterest_analysis/pinterest_for_feishu.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"   记录数: {len(data)} 条")
    print(f"   总热度: {sum(item.get('热度', 0) for item in data)}")
    
    # 显示前3条
    print("\n📋 数据示例（前3条）：")
    for i, item in enumerate(data[:3]):
        print(f"\n记录 {i+1}:")
        for key, value in item.items():
            print(f"  {key}: {value}")
    
    print("\n" + "="*60)
    
    print("\n💡 推荐方案：")
    print("  • 方式1: SDK 自动化（需要配置环境变量）")
    print("  • 方式2: 手动导入（快速，无需配置）")
    
    print("\n选择方案后，请告诉我，我可以帮你完成！")

if __name__ == '__main__':
    import_guide()
