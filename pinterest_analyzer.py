#!/usr/bin/env python3
"""
Pinterest 自动化分析工具 - 简化版
主要功能：
1. 登录Pinterest
2. 搜索hashtag（默认：AI）
3. 下拉刷取内容
4. 筛选中等热度
5. 保存到Excel
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import time
import json
import pandas as pd
import random
import requests

class PinterestAnalyzer:
    def __init__(self):
        print("正在初始化浏览器...")
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')

        self.driver = webdriver.Remote(
            command_executor='http://172.17.0.2:4444/wd/hub',
            options=chrome_options
        )
        
        self.wait = WebDriverWait(self.driver, 20)
        self.pins_data = []
        print("浏览器初始化完成！")
        
    def login(self, username, password):
        """登录Pinterest"""
        try:
            print("正在打开Pinterest...")
            self.driver.get('https://www.pinterest.com')
            time.sleep(3)
            
            # 点击登录
            login_btn = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, '//button[contains(text(),"Log in")]'))
            )
            login_btn.click()
            time.sleep(2)
            
            # 输入用户名
            username_input = self.wait.until(
                EC.presence_of_element_located((By.NAME, 'id'))
            )
            username_input.send_keys(username)
            time.sleep(1)
            
            # 输入密码
            password_input = self.driver.find_element(By.NAME, 'password')
            password_input.send_keys(password)
            time.sleep(1)
            
            # 点击登录
            submit_btn = self.driver.find_element(By.XPATH, '//button[@type="submit"]')
            submit_btn.click()
            
            print("等待登录完成...")
            time.sleep(5)
            print("✓ 登录成功！")
            return True
        except Exception as e:
            print(f"✗ 登录失败: {e}")
            return False
    
    def search_hashtag(self, hashtag='AI'):
        """搜索hashtag"""
        try:
            print(f"正在搜索 #{hashtag}...")
            search_box = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[data-test-id="search-input"]'))
            )
            search_box.clear()
            search_box.send_keys(f"#{hashtag}")
            time.sleep(2)
            search_box.send_keys(Keys.RETURN)
            time.sleep(5)
            print(f"✓ 搜索完成: {hashtag}")
            return True
        except Exception as e:
            print(f"✗ 搜索失败: {e}")
            return False
    
    def collect_pins(self, scroll_times=3):
        """收集pins"""
        print(f"开始下拉刷取内容（{scroll_times}次）...")
        
        for i in range(scroll_times):
            print(f"第 {i+1}/{scroll_times} 次滚动...")
            
            # 滚动
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(3)
            
            # 收集pins
            pins = self.driver.find_elements(By.CSS_SELECTOR, '[data-test-id="pin"]')
            print(f"  发现 {len(pins)} 个pins")
            
            for idx, pin in enumerate(pins):
                try:
                    pin_data = self.get_pin_info(pin, len(self.pins_data) + idx)
                    if pin_data:
                        self.pins_data.append(pin_data)
                except Exception as e:
                    continue
            
            time.sleep(random.uniform(2, 3))
        
        print(f"✓ 总共收集到 {len(self.pins_data)} 个pins")
        return self.pins_data
    
    def get_pin_info(self, pin_element, index):
        """获取单个pin信息"""
        try:
            # 获取图片
            img = pin_element.find_element(By.CSS_SELECTOR, 'img')
            image_url = img.get_attribute('src')
            
            # 获取描述
            try:
                desc = pin_element.find_element(By.CSS_SELECTOR, '[data-test-id="pin-title"]').text
            except:
                desc = "无描述"
            
            # 获取保存数（热度）
            try:
                saves_text = pin_element.find_element(By.CSS_SELECTOR, '[data-test-id="save-count"]').text
                saves = self.parse_saves(saves_text)
            except:
                saves = 0
            
            # 筛选中等热度（1000-50000）
            if saves < 1000 or saves > 50000:
                return None
            
            return {
                'ID': index + 1,
                '图片URL': image_url,
                '描述': desc,
                '热度(保存数)': saves,
                '时间': time.strftime('%Y-%m-%d %H:%M:%S')
            }
        except:
            return None
    
    def parse_saves(self, saves_text):
        """解析保存数"""
        try:
            saves_text = saves_text.lower().replace(',', '').replace(' ', '')
            if 'k' in saves_text:
                return int(float(saves_text.replace('k', '')) * 1000)
            elif 'm' in saves_text:
                return int(float(saves_text.replace('m', '')) * 1000000)
            return int(saves_text)
        except:
            return 0
    
    def save_to_excel(self):
        """保存到Excel"""
        if not self.pins_data:
            print("没有数据可保存")
            return None
        
        try:
            print("正在保存到Excel...")
            
            # 创建输出目录
            import os
            output_dir = '/tmp/pinterest_analysis'
            os.makedirs(output_dir, exist_ok=True)
            
            # 生成文件名
            timestamp = time.strftime('%Y%m%d_%H%M%S')
            excel_path = f'{output_dir}/pinterest_AI_{timestamp}.xlsx'
            
            # 保存到Excel
            df = pd.DataFrame(self.pins_data)
            df.to_excel(excel_path, index=False, engine='openpyxl')
            
            print(f"✓ 数据已保存到: {excel_path}")
            print(f"✓ 共保存 {len(self.pins_data)} 条数据")
            
            return excel_path
        except Exception as e:
            print(f"✗ 保存失败: {e}")
            return None
    
    def close(self):
        """关闭浏览器"""
        self.driver.quit()
        print("浏览器已关闭")
    
    def run(self, username, password, hashtag='AI', scroll_times=3):
        """运行完整流程"""
        try:
            print("\n" + "="*50)
            print("Pinterest 自动化分析工具")
            print("="*50 + "\n")
            
            # 1. 登录
            if not self.login(username, password):
                return False
            
            # 2. 搜索
            if not self.search_hashtag(hashtag):
                return False
            
            # 3. 收集数据
            self.collect_pins(scroll_times)
            
            # 4. 保存
            excel_path = self.save_to_excel()
            
            print("\n" + "="*50)
            print("✓ 分析完成！")
            print("="*50)
            
            return excel_path
            
        except Exception as e:
            print(f"运行失败: {e}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            self.close()

if __name__ == '__main__':
    print("Pinterest 自动化分析工具")
    print("="*50)
    
    # 获取用户输入
    username = input("请输入Pinterest用户名: ")
    password = input("请输入Pinterest密码: ")
    hashtag = input("请输入要搜索的hashtag（默认: AI）: ") or 'AI'
    scroll_times = int(input("下拉次数（默认: 3）: ") or '3')
    
    print("\n开始运行...\n")
    
    # 运行
    analyzer = PinterestAnalyzer()
    result = analyzer.run(username, password, hashtag, scroll_times)
    
    if result:
        print(f"\n结果已保存: {result}")
    else:
        print("\n运行失败")
