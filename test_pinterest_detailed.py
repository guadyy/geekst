#!/usr/bin/env python3
"""
Pinterest 详细测试脚本
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

def test_detailed():
    print("="*50)
    print("Pinterest 详细测试")
    print("="*50)
    
    # 初始化浏览器（关闭headless模式以便调试）
    print("\n1. 初始化浏览器...")
    chrome_options = Options()
    # chrome_options.add_argument('--headless')  # 暂时不使用headless
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')

    try:
        driver = webdriver.Remote(
            command_executor='http://172.17.0.2:4444/wd/hub',
            options=chrome_options
        )
        wait = WebDriverWait(driver, 30)
        print("✓ 浏览器启动成功")
    except Exception as e:
        print(f"✗ 浏览器启动失败: {e}")
        return False
    
    try:
        # 2. 打开Pinterest
        print("\n2. 打开Pinterest...")
        driver.get('https://www.pinterest.com')
        print("等待页面加载...")
        time.sleep(10)  # 等待更长时间让页面完全加载
        
        print(f"✓ 页面加载完成")
        print(f"  当前URL: {driver.current_url}")
        print(f"  页面标题: {driver.title}")
        
        # 3. 截图
        screenshot_path = '/tmp/pinterest_detailed.png'
        driver.save_screenshot(screenshot_path)
        print(f"✓ 页面截图已保存: {screenshot_path}")
        
        # 4. 打印页面中所有按钮
        print("\n3. 查找页面中的按钮...")
        buttons = driver.find_elements(By.TAG_NAME, 'button')
        print(f"  找到 {len(buttons)} 个按钮")
        
        for i, btn in enumerate(buttons[:10]):  # 只显示前10个
            try:
                text = btn.text
                aria_label = btn.get_attribute('aria-label')
                class_name = btn.get_attribute('class')
                data_test_id = btn.get_attribute('data-test-id')
                print(f"  按钮 {i+1}:")
                print(f"    text: {text[:50] if text else '无'}")
                print(f"    aria-label: {aria_label[:50] if aria_label else '无'}")
                print(f"    data-test-id: {data_test_id[:50] if data_test_id else '无'}")
            except:
                pass
        
        # 5. 查找所有链接
        print("\n4. 查找页面中的链接...")
        links = driver.find_elements(By.TAG_NAME, 'a')
        print(f"  找到 {len(links)} 个链接")
        
        login_links = []
        for link in links:
            try:
                text = link.text.lower()
                href = link.get_attribute('href')
                if any(word in text for word in ['log in', 'login', 'sign in', 'signin']):
                    login_links.append((text, href))
            except:
                pass
        
        if login_links:
            print(f"  找到 {len(login_links)} 个登录相关链接:")
            for i, (text, href) in enumerate(login_links):
                print(f"    {i+1}. {text} -> {href}")
        
        # 6. 尝试直接导航到登录页面
        print("\n5. 尝试直接访问登录页面...")
        driver.get('https://www.pinterest.com/login/')
        time.sleep(5)
        print(f"  当前URL: {driver.current_url}")
        print(f"  页面标题: {driver.title}")
        
        # 截图登录页面
        login_screenshot = '/tmp/pinterest_login_page.png'
        driver.save_screenshot(login_screenshot)
        print(f"✓ 登录页面截图已保存: {login_screenshot}")
        
        # 7. 检查登录表单
        print("\n6. 检查登录表单...")
        try:
            # 尝试多种输入框选择器
            input_selectors = [
                ('name=id', By.NAME, 'id'),
                ('name=email', By.NAME, 'email'),
                ('name=username', By.NAME, 'username'),
                ('type=email', By.XPATH, '//input[@type="email"]'),
            ]
            
            found_input = False
            for selector_name, by_type, selector in input_selectors:
                try:
                    input_element = driver.find_element(by_type, selector)
                    print(f"✓ 找到输入框 [{selector_name}]: {selector}")
                    found_input = True
                    break
                except:
                    pass
            
            if found_input:
                print("✓ 登录表单验证成功")
            else:
                print("✗ 未找到登录表单输入框")
                
        except Exception as e:
            print(f"✗ 登录表单检查失败: {e}")
        
        print("\n" + "="*50)
        print("✓ 详细测试完成")
        print("="*50)
        
        # 保持浏览器打开一段时间
        print("\n浏览器将在30秒后关闭...")
        time.sleep(30)
        
        driver.quit()
        return True
        
    except Exception as e:
        print(f"\n✗ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        try:
            driver.quit()
        except:
            pass
        return False

if __name__ == '__main__':
    test_detailed()
