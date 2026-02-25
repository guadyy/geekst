#!/usr/bin/env python3
"""
测试Pinterest登录功能
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

def test_login():
    print("="*50)
    print("Pinterest 登录测试")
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
        time.sleep(3)
        print(f"✓ 页面加载完成")
        print(f"  当前URL: {driver.current_url}")
        print(f"  页面标题: {driver.title}")
        
        # 3. 检查是否有登录按钮
        print("\n3. 检查登录按钮...")
        try:
            login_button = wait.until(
                EC.presence_of_element_located((By.XPATH, '//button[contains(text(),"Log in")]'))
            )
            print(f"✓ 找到登录按钮: {login_button.text}")
            
            # 点击登录
            print("\n4. 点击登录按钮...")
            login_button.click()
            time.sleep(2)
            print("✓ 登录按钮点击成功")
            
        except Exception as e:
            print(f"✗ 未找到登录按钮或点击失败: {e}")
            print("  可能原因：页面已登录或页面结构变化")
            
            # 检查是否已经登录
            try:
                profile_icon = driver.find_element(By.CSS_SELECTOR, '[data-test-id="profile-icon"]')
                print("✓ 检测到已登录状态")
                driver.quit()
                return True
            except:
                pass
            
            driver.quit()
            return False
        
        # 5. 检查登录表单
        print("\n5. 检查登录表单...")
        try:
            username_input = wait.until(
                EC.presence_of_element_located((By.NAME, 'id'))
            )
            password_input = driver.find_element(By.NAME, 'password')
            submit_button = driver.find_element(By.XPATH, '//button[@type="submit"]')
            
            print("✓ 登录表单验证成功:")
            print(f"  - 用户名输入框: 找到")
            print(f"  - 密码输入框: 找到")
            print(f"  - 提交按钮: 找到")
            
        except Exception as e:
            print(f"✗ 登录表单检查失败: {e}")
            driver.quit()
            return False
        
        print("\n" + "="*50)
        print("✓ Pinterest 登录测试通过！")
        print("="*50)
        print("\n登录页面和表单都正常，可以继续进行自动化操作。")
        print("\n下一步: 可以运行完整的Pinterest分析脚本")
        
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
