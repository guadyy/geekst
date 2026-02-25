import json
import time
from lark_oapi.api.bitable.v1 import CreateAppTableRecordRequest, CreateAppTableRecordResponse
from lark_oapi.core import *

# 飞书凭证
APP_ID = "cli_a916adba8938dbef"
APP_SECRET = "SFlLgzFgnXORlxnakDnzPe8euVupcxro"
BITABLE_TOKEN = "pt-R-RwFobsyAdkB0L_Lt8ITQnDAktfGIUhZ1LDnWmcAQAABADTHdlLAKXfXkaQ"

# 创建客户端
client = Client.builder() \
    .app_id(APP_ID) \
    .app_secret(APP_SECRET) \
    .log_level(LogLevel.INFO) \
    .build()

# 获取访问令牌
def get_tenant_access_token():
    try:
        request = GetTenantAccessTokenRequest()
        request.app_id = APP_ID
        request.app_secret = APP_SECRET
        
        response = client.auth.v3.tenant_access_token.get(request)
        
        if response.code == 0:
            return response.tenant_access_token
        else:
            print(f"获取访问令牌失败: {response.msg}")
            return None
    except Exception as e:
        print(f"获取访问令牌异常: {e}")
        return None

# 读取Pinterest数据
def load_pinterest_data():
    try:
        with open('/tmp/pinterest_analysis/pinterest_for_feishu.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        print(f"✅ 成功读取 {len(data)} 条Pinterest数据")
        return data
    except Exception as e:
        print(f"读取数据失败: {e}")
        return None

# 导入数据到飞书
def import_to_feishu(token, data):
    success_count = 0
    fail_count = 0
    
    for index, item in enumerate(data, 1):
        try:
            # 构建记录数据
            record = {
                "fields": {
                    "ID": str(item.get("id", "")),
                    "Hashtag": str(item.get("hashtag", "")),
                    "描述": str(item.get("description", "")),
                    "热度": int(item.get("saves", 0)),
                    "状态": str(item.get("status", "")),
                    "来源": str(item.get("source", "")),
                    "时间": str(item.get("created_at", ""))
                }
            }
            
            # 创建记录请求
            request = CreateAppTableRecordRequest.builder() \
                .app_token(BITABLE_TOKEN) \
                .table_id("tbl") \
                .request_body(AppTableRecord.builder().fields(record["fields"]).build()) \
                .build()
            
            request.headers = {"Authorization": f"Bearer {token}"}
            
            # 发送请求
            response = client.bitable.v1.app_table_record.create(request)
            
            if response.code == 0:
                success_count += 1
                print(f"✅ [{index}/{len(data)}] 导入成功: {item.get('hashtag', 'N/A')}")
            else:
                fail_count += 1
                print(f"❌ [{index}/{len(data)}] 导入失败: {response.msg}")
            
            # 避免请求过快
            time.sleep(0.1)
            
        except Exception as e:
            fail_count += 1
            print(f"❌ [{index}/{len(data)}] 导入异常: {e}")
    
    return success_count, fail_count

if __name__ == "__main__":
    print("🚀 开始导入Pinterest数据到飞书多维表格...\n")
    
    # 获取访问令牌
    token = get_tenant_access_token()
    if not token:
        print("❌ 无法获取访问令牌，导入终止")
        exit(1)
    
    print(f"✅ 成功获取访问令牌\n")
    
    # 读取数据
    data = load_pinterest_data()
    if not data:
        print("❌ 无法读取数据，导入终止")
        exit(1)
    
    # 导入数据
    print("\n📥 开始导入数据...\n")
    success_count, fail_count = import_to_feishu(token, data)
    
    # 输出结果
    print("\n" + "=" * 80)
    print("📊 导入完成！")
    print(f"✅ 成功: {success_count} 条")
    print(f"❌ 失败: {fail_count} 条")
    print(f"📈 成功率: {success_count/len(data)*100:.2f}%")
    print("=" * 80)