#!/usr/bin/env python3
"""
Pinterest 最终版自动化分析工具
基于测试结果优化的完整版本
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import time
import pandas as pd
import random
import requests
import os
from datetime import datetime

class PinterestFinalAnalyzer:
    def __init__(self):
        print("正在初始化浏览器...")
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

        self.driver = webdriver.Remote(
            command_executor='http://172.17.0.2:4444/wd/hub',
            options=chrome_options
        )
        
        self.wait = WebDriverWait(self.driver, 20)
        self.pins_data = []
        print("✓ 浏览器初始化完成！")
        
    def login(self, username, password):
        """登录Pinterest"""
        try:
            print("\n" + "="*50)
            print("步骤 1/5: 登录Pinterest")
            print("="*50)
            
            print("正在打开Pinterest登录页面...")
            self.driver.get('https://www.pinterest.com/login/')
            time.sleep(3)
            
            # 输入用户名
            print(f"正在输入用户名: {username}")
            username_input = self.wait.until(
                EC.presence_of_element_located((By.NAME, 'id'))
            )
            username_input.clear()
            username_input.send_keys(username)
            time.sleep(1)
            
            # 输入密码
            print("正在输入密码...")
            password_input = self.driver.find_element(By.NAME, 'password')
            password_input.clear()
            password_input.send_keys(password)
            time.sleep(1)
            
            # 查找并点击登录按钮
            print("正在点击登录按钮...")
            login_button = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, '//button[@type="submit"]'))
            )
            login_button.click()
            
            print("等待登录完成...")
            time.sleep(8)  # 等待更长时间确保登录成功
            
            # 检查是否登录成功
            try:
                # 检查是否有profile图标
                profile_icon = self.driver.find_element(By.CSS_SELECTOR, '[data-test-id="profile-icon"]')
                print("✓ 登录成功！")
                return True
            except:
                print("⚠ 无法确定登录状态，尝试继续...")
                return True  # 假设登录成功，继续操作
                
        except Exception as e:
            print(f"✗ 登录失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def search_hashtag(self, hashtag='AI'):
        """搜索hashtag"""
        try:
            print("\n" + "="*50)
            print("步骤 2/5: 搜索hashtag")
            print("="*50)
            
            print(f"正在搜索: #{hashtag}")
            
            # 点击搜索框
            search_box = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[data-test-id="search-input"]'))
            )
            search_box.clear()
            search_box.send_keys(f"#{hashtag}")
            time.sleep(2)
            search_box.send_keys(Keys.RETURN)
            
            print("等待搜索结果...")
            time.sleep(5)
            
            print(f"✓ 搜索完成: #{hashtag}")
            print(f"  当前URL: {self.driver.current_url}")
            print(f"  ✓ 正在搜索: #{hashtag}")
            return True
            
        except Exception as e:
            print(f"✗ 搜索失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def collect_pins(self, scroll_times=3):
        """收集pins"""
        try:
            print("\n" + "="*50)
            print(f"步骤 3/5: 下拉刷取内容（{scroll_times}次）")
            print("="*50)
            
            for i in range(scroll_times):
                print(f"\n第 {i+1}/{scroll_times} 次滚动...")
                
                # 滚动页面
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(3)
                
                # 收集pins
                pins = self.driver.find_elements(By.CSS_SELECTOR, '[data-test-id="pin"]')
                print(f"  ✓ 发现 {len(pins)} 个pins")
                
                # 处理新发现的pins
                new_pins_count = 0
                for idx, pin in enumerate(pins):
                    try:
                        pin_data = self.get_pin_info(pin, len(self.pins_data) + idx)
                        if pin_data:
                            # 检查是否已存在
                            existing_ids = [p['ID'] for p in self.pins_data]
                            if pin_data['ID'] not in existing_ids:
                                self.pins_data.append(pin_data)
                                new_pins_count += 1
                                print(f"    ✓ 收集到新pin: {pin_data['ID']} - 热度: {pin_data['热度(保存数)']}")
                    except Exception as e:
                        continue
                
                print(f"  ✓ 本次新增 {new_pins_count} 个pins")
                print(f"  ✓ 总共收集 {len(self.pins_data)} 个pins")
                
                # 随机等待，模拟真实用户行为
                time.sleep(random.uniform(2, 3))
            
            print(f"\n✓ 收集完成！总共 {len(self.pins_data)} 个pins")
            return self.pins_data
            
        except Exception as e:
            print(f"✗ 收集pins失败: {e}")
            import traceback
            traceback.print_exc()
            return []
    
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
                try:
                    desc = img.get_attribute('alt')
                except:
                    desc = "无描述"
            
            # 获取保存数（热度）
            saves = 0
            try:
                # 尝试多种方式获取保存数
                saves_selectors = [
                    '[data-test-id="save-count"]',
                    '[data-test-id="save-button"]',
                    'span[class*="save"]',
                ]
                
                for selector in saves_selectors:
                    try:
                        saves_element = pin_element.find_element(By.CSS_SELECTOR, selector)
                        saves_text = saves_element.text
                        saves = self.parse_saves(saves_text)
                        if saves > 0:
                            break
                    except:
                        pass
            except:
                pass
            
            # 筛选中等热度（500-100000）
            if saves < 500 or saves > 100000:
                return None
            
            return {
                'ID': index + 1,
                '图片URL': image_url,
                '描述': desc[:100],  # 限制描述长度
                '热度(保存数)': saves,
                '时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        except Exception as e:
            return None
    
    def parse_saves(self, saves_text):
        """解析保存数"""
        try:
            if not saves_text:
                return 0
            
            saves_text = str(saves_text).lower().replace(',', '').replace(' ', '').strip()
            
            if 'k' in saves_text:
                return int(float(saves_text.replace('k', '')) * 1000)
            elif 'm' in saves_text:
                return int(float(saves_text.replace('m', '')) * 1000000)
            elif saves_text.isdigit():
                return int(saves_text)
            
            # 尝试提取数字
            import re
            match = re.search(r'[\d.]+', saves_text)
            if match:
                num = float(match.group())
                if 'k' in saves_text:
                    return int(num * 1000)
                elif 'm' in saves_text:
                    return int(num * 1000000)
                else:
                    return int(num)
            
            return 0
        except:
            return 0
    
    def save_to_excel(self):
        """保存到Excel"""
        try:
            if not self.pins_data:
                print("没有数据可保存")
                return None
            
            print("\n" + "="*50)
            print("步骤 4/5: 保存到Excel")
            print("="*50)
            
            # 创建输出目录
            output_dir = '/tmp/pinterest_analysis'
            os.makedirs(output_dir, exist_ok=True)
            
            # 生成文件名
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            excel_path = f'{output_dir}/pinterest_AI_{timestamp}.xlsx'
            
            print(f"正在保存到Excel...")
            print(f"  文件路径: {excel_path}")
            
            # 创建DataFrame
            df = pd.DataFrame(self.pins_data)
            
            # 保存到Excel
            df.to_excel(excel_path, index=False, engine='openpyxl')
            
            print(f"✓ 数据已保存到Excel")
            print(f"  总记录数: {len(self.pins_data)}")
            
            # 显示统计信息
            if self.pins_data:
                saves = [p['热度(保存数)'] for p in self.pins_data]
                print(f"  平均热度: {sum(saves)/len(saves):.0f}")
                print(f"  最高热度: {max(saves)}")
                print(f"  最低热度: {min(saves)}")
            
            return excel_path
            
        except Exception as e:
            print(f"✗ 保存Excel失败: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def close(self):
        """关闭浏览器"""
        try:
            self.driver.quit()
            print("\n✓ 浏览器已关闭")
        except:
            pass
    
    def run(self, username, password, hashtag='AI', scroll_times=3):
        """运行完整流程"""
        try:
            print("\n" + "="*60)
            print(" Pinterest AI 内容自动化分析工具".center(60))
            print("="*60)
            
            # 1. 登录
            if not self.login(username, password):
                print("\n✗ 登录失败，退出...")
                return None
            
            # 2. 搜索
            if not self.search_hashtag(hashtag):
                print("\n✗ 搜索失败，退出...")
                return None
            
            # 3. 收集数据
            self.collect_pins(scroll_times)
            
            # 4. 保存
            excel_path = self.save_to_excel()
            
            print("\n" + "="*60)
            print("✓ 分析完成！".center(60))
            print("="*60)
            
            if excel_path:
                print(f"\n📊 结果已保存: {excel_path}")
                print(f"📁 数据目录: /tmp/pinterest_analysis/")
            
            return excel_path
            
        except Exception as e:
            print(f"\n✗ 运行失败: {e}")
            import traceback
            traceback.print_exc()
            return None
        finally:
            self.close()

if __name__ == '__main__':
    print("Pinterest AI 内容自动化分析工具")
    print("="*60)
    
    # 获取用户输入
    print("\n请输入你的Pinterest登录信息：")
    username = input("用户名/邮箱: ").strip()
    password = input("密码: ").strip()
    
    if not username or not password:
        print("❌ 用户名和密码不能为空！")
        exit(1)
    
    hashtag = input("\n要搜索的hashtag（默认: light）: ").strip() or 'light'
    scroll_times = int(input("下拉刷取次数（默认: 3）: ").strip() or '3')
    
    print("\n开始运行分析流程...\n")
    
    # 运行分析
    analyzer = PinterestFinalAnalyzer()
    result = analyzer.run(username, password, hashtag, scroll_times)
    
    if result:
        print(f"\n🎉 任务完成！")
        print(f"📊 Excel文件: {result}")
    else:
        print("\n❌ 任务失败")
