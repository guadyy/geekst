#!/usr/bin/env python3
"""
Feishu Bitable 导入脚本 - 简化版
使用 requests 直接调用 API（无需 SDK）
"""

import requests
import json
import time

# Feishu Bitable API 配置
BITABLE_API_URL = "https://open.feishu.cn/open-apis/bitable/v1"
APP_ID = "cli_a916adba8938dbef"
APP_SECRET = "SFlLgzFgnXORlxnakDnzPe8euVupcxro"

def get_app_token():
    """获取 app_token"""
    print("\n获取 app_token...")
    
    url = f"{BITABLE_API_URL}/apps/{APP_ID}/token"
    headers = {
        "Content-Type": "application/json"
    }
    body = {
        "app_id": APP_ID,
        "app_secret": APP_SECRET
    }
    
    response = requests.post(url, json=body, headers=headers)
    
    if response.status_code == 200:
        result = response.json()
        app_token = result.get('app_access_token')
        print(f"✓ app_token 获取成功: {app_token[:20]}...")
        return app_token
    else:
        print(f"✗ 获取 app_token 失败: {response.status_code}")
        print(f"  响应: {response.text}")
        return None

def get_table_id(app_token):
    """获取 table_id"""
    print("\n获取 table_id...")
    
    url = f"{BITABLE_API_URL}/apps/{APP_ID}/tables"
    headers = {
        "Authorization": f"Bearer {app_token}",
        "Content-Type": "application/json"
    }
    
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        result = response.json()
        tables = result.get('data', {}).get('items', [])
        
        if tables:
            table_id = tables[0].get('table_id')
            print(f"✓ table_id 获取成功: {table_id}")
            print(f"  表名: {tables[0].get('name')}")
            return table_id
        else:
            print("✗ 没有找到任何表格")
            return None
    else:
        print(f"✗ 获取 table_id 失败: {response.status_code}")
        return None

def create_table(app_token):
    """创建新的 Bitable 表格"""
    print("\n创建 Bitable 表格...")
    
    url = f"{BITABLE_API_URL}/apps/{APP_ID}/tables"
    headers = {
        "Authorization": f"Bearer {app_token}",
        "Content-Type": "application/json"
    }
    body = {
        "name": "Pinterest Light 数据",
        "default": False,
        "tables": [{
            "name": "Pins 数据",
            "fields": [
                {
                    "field_name": "ID",
                    "type": 1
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
                    "type": 2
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
                    "type": 5
                }
            ]
        }]
    }
    
    response = requests.post(url, json=body, headers=headers)
    
    if response.status_code == 200:
        result = response.json()
        table_id = result.get('data', {}).get('table_id')
        print(f"✓ 表格创建成功: {table_id}")
        print(f"  table_id: {table_id}")
        return table_id
    else:
        print(f"✗ 创建表格失败: {response.status_code}")
        print(f"  响应: {response.text}")
        return None

def import_records(app_token, table_id, json_file):
    """导入数据"""
    print(f"\n导入数据到表格...")
    print(f"  文件: {json_file}")
    
    # 读取 JSON 数据
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"  总记录数: {len(data)}")
    
    # 分批导入（每次最多 500 条）
    batch_size = 500
    total_imported = 0
    
    for i in range(0, len(data), batch_size):
        batch = data[i:i+batch_size]
        
        # 构建 records 数组
        records = []
        for item in batch:
            record = {
                "fields": [
                    {
                        "field_name": "ID",
                        "value": str(item.get('ID', ''))
                    },
                    {
                        "field_name": "Hashtag",
                        "value": str(item.get('Hashtag', 'light'))
                    },
                    {
                        "field_name": "描述",
                        "value": str(item.get('描述', ''))[:2000]  # 限制长度
                    },
                    {
                        "field_name": "热度",
                        "value": int(item.get('热度', 0)) if item.get('热度') else 0
                    },
                    {
                        "field_name": "状态",
                        "value": str(item.get('状态', '待分析'))
                    },
                    {
                        "field_name": "来源",
                        "value": str(item.get('来源', 'Pinterest'))
                    },
                    {
                        "field_name": "时间",
                        "value": str(item.get('时间', ''))[:500]
                    }
                ]
            }
            records.append(record)
        
        # 发送 API 请求
        url = f"{BITABLE_API_URL}/apps/{APP_ID}/tables/{table_id}/records"
        headers = {
            "Authorization": f"Bearer {app_token}",
            "Content-Type": "application/json"
        }
        body = {
            "records": records
        }
        
        response = requests.post(url, json=body, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print(f"  ✓ 第 {i+1}-{min(i+batch_size, len(data))} 批次导入成功: {len(batch_size)} 条")
            total_imported += len(batch_size)
        else:
            print(f"  ✗ 第 {i+1} 批次导入失败: {response.status_code}")
            print(f"  响应: {response.text[:500]}")
        
        # 等待一下，避免频率限制
        time.sleep(1)
    
    print(f"\n✓ 导入完成！总共导入 {total_imported} 条记录")

def main():
    """主函数"""
    print("="*60)
    print(" Feishu Bitable 自动化导入".center(60))
    print("="*60)
    
    # 1. 获取 app_token
    app_token = get_app_token()
    if not app_token:
        print("\n✗ 无法获取 app_token，退出...")
        return
    
    # 2. 检查是否已有表格
    table_id = get_table_id(app_token)
    
    if not table_id:
        # 3. 创建新表格
        table_id = create_table(app_token)
        if not table_id:
            print("\n✗ 无法创建表格，退出...")
            return
    
    # 4. 导入数据
    json_file = '/tmp/pinterest_analysis/pinterest_for_feishu.json'
    import_records(app_token, table_id, json_file)
    
    print("\n" + "="*60)
    print("✓ 全部完成！".center(60))
    print("="*60)
    
    print(f"\n💡 表格信息:")
    print(f"  App ID: {APP_ID}")
    print(f"  Table ID: {table_id}")
    print(f"\n在 Feishu 网页查看数据:")
    print(f"  https://www.feishu.cn/bitable/app/{APP_ID}/table/{table_id}")

if __name__ == '__main__':
    main()
