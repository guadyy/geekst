#!/usr/bin/env python3
"""
获取 Feishu Bitable 信息
提供手动获取 Bitable Token 和 Table ID 的步骤
"""

def bitable_guide():
    """Bitable 获取指南"""
    
    print("="*60)
    print(" Feishu Bitable 信息获取指南".center(60))
    print("="*60)
    
    print("\n" + "📚"*60)
    print(" 方法 1: 从 Feishu 网页创建新 Bitable（推荐）".center(60))
    print("📚"*60)
    
    print("\n步骤 1: 打开 Feishu 多维表格 (Bitable)")
    print("  - 访问: https://www.feishu.cn/")
    print("  - 点击左侧菜单 '多维表格' 或 'Bitable'")
    print("  - 或直接访问: https://www.feishu.cn/bitable/")
    
    print("\n步骤 2: 创建新的 Bitable 应用")
    print("  - 点击'创建应用'按钮")
    print("  - 输入应用名称: Pinterest Light 数据库")
    print("  - 选择图标: 选一个 Pinterest 相关的图标")
    print("  - 点击'创建'完成")
    
    print("\n步骤 3: 获取 app_token")
    print("  - 创建完成后，在应用详情页可以看到")
    print("  - 复制 'App ID'")
    print("  - 这个就是 APP_TOKEN")
    
    print("\n步骤 4: 获取 table_id")
    print("  - 打开刚刚创建的 Bitable 应用")
    print("  - 在应用内点击'打开'")
    print("  - 进入数据表")
    print("  - 复制浏览器 URL 中的 table_id")
    print("  - URL 格式类似: https://www.feishu.cn/bitable/app/xxxxxxxxx/table/tblxxxxxxxxx")
    print("  - table_id 是 URL 中的最后一部分 (tblxxxxxxxxx)")
    
    print("\n" + "-"*60)
    
    print("\n" + "🔧"*60)
    print(" 方法 2: 使用现有的 Bitable 应用".center(60))
    print("🔧"*60)
    
    print("\n如果已有 Bitable 应用：")
    print("  1. 在 Bitable 中点击'+'创建数据表'")
    print("  2. 输入表名: Pins 数据")
    print("  3. 创建后，获取 table_id")
    
    print("\n" + "-"*60)
    
    print("\n📝 保存信息格式：")
    print("  APP_ID=你的app_id")
    print("  APP_SECRET=你的app_secret (如需高级功能)")
    print("  BITABLE_APP_TOKEN=你的bitable_app_token")
    print("  BITABLE_TABLE_ID=你的table_id")
    
    print("\n" + "="*60)
    
    print("💡 使用这些信息配置 OpenClaw 后：".center(60))
    print("="*60)
    print("  openclaw feishu_bitable_create_app \\")
    print("  openclaw feishu_bitable_create_field ...")
    print("  openclaw feishu_bitable_create_record ...")
    
    print("\n" + "-"*60)
    print("或者手动导入到现有 Bitable：")
    print("  1. 复制 BITABLE_APP_TOKEN 和 BITABLE_TABLE_ID")
    print("  2. 打开 Bitable 应用")
    print("  3. 点击'导入数据'")
    print("  4. 上传 JSON 文件")
    print("     文件: /tmp/pinterest_analysis/pinterest_for_feishu.json")
    
    print("\n" + "="*60)

if __name__ == '__main__':
    bitable_guide()
