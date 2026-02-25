#!/usr/bin/env python3
"""
测试Pinterest登录功能 - 改进版
使用更灵活的选择器
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

def test_login():
    print("="*50)
    print("Pinterest 登录测试 v2")
    print("="*50)
    
    # 初始化浏览器
    print("\n1. 初始化浏览器...")
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')

    try:
        driver = webdriver.Remote(
            command_executor='http://172.17.0.2:4444/wd/hub',
            options=chrome_options
        )
        wait = WebDriverWait(driver, 20)
        print("✓ 浏览器启动成功")
    except Exception as e:
        print(f"✗ 浏览器启动失败: {e}")
        return False
    
    try:
        # 2. 打开Pinterest
        print("\n2. 打开Pinterest...")
        driver.get('https://www.pinterest.com')
        time.sleep(5)  # 增加等待时间
        print(f"✓ 页面加载完成")
        print(f"  当前URL: {driver.current_url}")
        print(f"  页面标题: {driver.title}")
        
        # 截图看看页面内容
        screenshot_path = '/tmp/pinterest_homepage.png'
        driver.save_screenshot(screenshot_path)
        print(f"✓ 页面截图已保存: {screenshot_path}")
        
        # 3. 尝试多种方式查找登录按钮
        print("\n3. 查找登录入口...")
        
        login_selectors = [
            ('文字匹配', '//button[contains(text(),"Log in")]'),
            ('文字匹配', '//a[contains(text(),"Log in")]'),
            ('class属性', '//button[contains(@class,"login")]'),
            ('class属性', '//button[contains(@class,"log-in")]'),
            ('data-test-id', '[data-test-id="log-in-button"]'),
            ('aria-label', '//button[@aria-label="Log in"]'),
        ]
        
        found_login = False
        for selector_name, selector in login_selectors:
            try:
                element = driver.find_element(By.XPATH, selector) if '//' in selector or '@' in selector else driver.find_element(By.CSS_SELECTOR, selector)
                print(f"✓ 通过 [{selector_name}] 找到登录元素")
                found_login = True
                break
            except:
                pass
        
        if not found_login:
            print("✗ 未找到登录按钮，尝试检查是否已登录...")
            
            # 检查是否已经登录
            logged_in_selectors = [
                ('profile-icon', '[data-test-id="profile-icon"]'),
                ('user-avatar', '[data-test-id="user-avatar"]'),
                ('profile-menu', '[data-test-id="profile-menu"]'),
            ]
            
            logged_in = False
            for selector_name, selector in logged_in_selectors:
                try:
                    driver.find_element(By.CSS_SELECTOR, selector)
                    print(f"✓ 检测到已登录状态（通过 {selector_name}）")
                    logged_in = True
                    break
                except:
                    pass
            
            if logged_in:
                print("\n" + "="*50)
                print("✓ 测试通过：账号已登录")
                print("="*50)
                driver.quit()
                return True
            else:
                print("✗ 无法确定登录状态")
                print("\n页面HTML片段：")
                print(driver.page_source[:1000])  # 打印页面HTML前1000字符
                driver.quit()
                return False
        
        print("\n" + "="*50)
        print("✓ Pinterest 登录测试通过！")
        print("="*50)
        print("\n登录页面正常，可以继续进行自动化操作。")
        
        driver.quit()
        return True
        
    except Exception as e:
        print(f"\n✗ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        driver.quit()
        return False

if __name__ == '__main__':
    test_login()
