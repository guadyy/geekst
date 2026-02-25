#!/usr/bin/env python3
"""
Pinterest 自动化分析工具 - 命令行参数版本
使用方法: python3 pinterest_analyzer_run.py <用户名> <密码> [hashtag] [下拉次数]
示例: python3 pinterest_analyzer_run.py your@email.com yourpassword light 3
"""

import sys
from pinterest_final_analyzer import PinterestFinalAnalyzer

def main():
    # 检查参数
    if len(sys.argv) < 3:
        print("使用方法: python3 pinterest_analyzer_run.py <用户名> <密码> [hashtag] [下拉次数]")
        print("示例: python3 pinterest_analyzer_run.py your@email.com yourpassword light 3")
        print("\n参数说明:")
        print("  用户名    - Pinterest登录邮箱")
        print("  密码      - Pinterest登录密码")
        print("  hashtag   - 要搜索的关键词（默认: light）")
        print("  下拉次数  - 下拉刷取次数（默认: 3）")
        sys.exit(1)
    
    # 获取参数
    username = sys.argv[1]
    password = sys.argv[2]
    hashtag = sys.argv[3] if len(sys.argv) > 3 else 'light'
    scroll_times = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    
    # 显示配置
    print("\n" + "="*60)
    print(" Pinterest 自动化分析工具".center(60))
    print("="*60)
    print(f"  用户名: {username}")
    print(f"  搜索词: #{hashtag}")
    print(f"  下拉次数: {scroll_times}")
    print("="*60 + "\n")
    
    # 运行分析
    analyzer = PinterestFinalAnalyzer()
    result = analyzer.run(username, password, hashtag, scroll_times)
    
    if result:
        print(f"\n🎉 任务完成！")
        print(f"📊 Excel文件: {result}")
    else:
        print("\n❌ 任务失败")

if __name__ == '__main__':
    main()
