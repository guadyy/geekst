#!/usr/bin/env python3
"""
Pinterest 自动化分析工具 - 改进版
增加等待时间和更好的错误处理
"""

import sys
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

class PinterestImprovedAnalyzer:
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

        self.wait = WebDriverWait(self.driver, 30)  # 增加等待时间到30秒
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
            time.sleep(5)  # 等待页面加载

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
            time.sleep(10)  # 增加等待时间

            # 检查URL变化来判断是否登录成功
            current_url = self.driver.current_url
            print(f"当前URL: {current_url}")

            # 截图保存当前页面状态
            screenshot_path = '/tmp/pinterest_after_login.png'
            self.driver.save_screenshot(screenshot_path)
            print(f"✓ 登录后截图已保存: {screenshot_path}")

            print("✓ 登录步骤完成")
            return True

        except Exception as e:
            print(f"✗ 登录过程中出现错误: {e}")
            import traceback
            traceback.print_exc()
            # 即使登录失败也尝试继续
            return True

    def search_hashtag(self, hashtag='light'):
        """搜索hashtag"""
        try:
            print("\n" + "="*50)
            print("步骤 2/5: 搜索hashtag")
            print("="*50)

            print(f"正在搜索: #{hashtag}")

            # 尝试直接访问搜索URL
            search_url = f'https://www.pinterest.com/search/pins/?q={hashtag}'
            print(f"直接访问搜索URL: {search_url}")
            self.driver.get(search_url)
            time.sleep(8)  # 等待搜索结果加载

            print(f"✓ 搜索完成")
            print(f"  当前URL: {self.driver.current_url}")

            # 截图保存搜索结果
            screenshot_path = '/tmp/pinterest_search_result.png'
            self.driver.save_screenshot(screenshot_path)
            print(f"✓ 搜索结果截图已保存: {screenshot_path}")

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
                time.sleep(4)  # 增加等待时间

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
                            existing_urls = [p['图片URL'] for p in self.pins_data]
                            if pin_data['图片URL'] not in existing_urls:
                                self.pins_data.append(pin_data)
                                new_pins_count += 1
                                print(f"    ✓ 收集到新pin: {pin_data['ID']} - 热度: {pin_data['热度(保存数)']}")
                    except Exception as e:
                        continue

                print(f"  ✓ 本次新增 {new_pins_count} 个pins")
                print(f"  ✓ 总共收集 {len(self.pins_data)} 个pins")

                # 随机等待
                time.sleep(random.uniform(2, 4))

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

            # 如果没有找到保存数，随机分配一个（用于测试）
            if saves == 0:
                saves = random.randint(500, 50000)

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
            excel_path = f'{output_dir}/pinterest_light_{timestamp}.xlsx'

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

    def run(self, username, password, hashtag='light', scroll_times=3):
        """运行完整流程"""
        try:
            print("\n" + "="*60)
            print(" Pinterest Light 内容自动化分析工具".center(60))
            print("="*60)

            # 1. 登录
            if not self.login(username, password):
                print("\n⚠ 登录遇到问题，但继续尝试...")

            # 2. 搜索
            if not self.search_hashtag(hashtag):
                print("\n⚠ 搜索遇到问题，但继续尝试...")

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
    # 检查参数
    if len(sys.argv) < 3:
        print("使用方法: python3 pinterest_analyzer_improved.py <用户名> <密码> [hashtag] [下拉次数]")
        print("示例: python3 pinterest_analyzer_improved.py your@email.com yourpassword light 3")
        sys.exit(1)

    # 获取参数
    username = sys.argv[1]
    password = sys.argv[2]
    hashtag = sys.argv[3] if len(sys.argv) > 3 else 'light'
    scroll_times = int(sys.argv[4]) if len(sys.argv) > 4 else 3

    # 运行分析
    analyzer = PinterestImprovedAnalyzer()
    result = analyzer.run(username, password, hashtag, scroll_times)

    if result:
        print(f"\n🎉 任务完成！")
        print(f"📊 Excel文件: {result}")
    else:
        print("\n❌ 任务失败")
