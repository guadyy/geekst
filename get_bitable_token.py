import json
from lark_oapi.api.bitable.v1 import ListAppTableRequest, ListAppTableResponse
from lark_oapi.api.drive.v1 import ListFileRequest, ListFileResponse
from lark_oapi.core import *

# 飞书凭证
APP_ID = "cli_a916adba8938dbef"
APP_SECRET = "SFlLgzFgnXORlxnakDnzPe8euVupcxro"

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

# 列出多维表格
def list_bitables(token):
    try:
        request = ListFileRequest.builder() \
            .token("") \
            .type("sheet") \
            .build()
        
        request.headers = {"Authorization": f"Bearer {token}"}
        
        response = client.drive.v1.file.list(request)
        
        if response.code == 0:
            print("\n📋 找到的多维表格：")
            print("=" * 80)
            for item in response.data.items:
                print(f"\n表格名称: {item.name}")
                print(f"表格Token: {item.token}")
                print(f"表格链接: https://example.feishu.cn/base/{item.token}")
                print("-" * 80)
        else:
            print(f"获取多维表格列表失败: {response.msg}")
    except Exception as e:
        print(f"获取多维表格列表异常: {e}")

if __name__ == "__main__":
    print("🔍 正在获取飞书多维表格列表...\n")
    
    token = get_tenant_access_token()
    if token:
        print(f"✅ 成功获取访问令牌\n")
        list_bitables(token)
    else:
        print("❌ 无法获取访问令牌，请检查APP_ID和APP_SECRET是否正确")