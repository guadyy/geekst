#!/usr/bin/env python3
"""
Pinterest 自动化工作流程：
1. 登录Pinterest账号
2. 搜索指定的hashtag（AI）
3. 下拉刷取，筛选中等热度的内容
4. 分析评论，判断是否值得选
5. 自动去1688以图搜款
6. 抓取前2家供应商信息（价格、电话、微信）
7. 写入Excel（带图片）
8. 发送到群或保存到共享目录
"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import time
import json
import requests
import os
import pandas as pd
from PIL import Image
import io
import base64
from datetime import datetime
import random

class PinterestAutomation:
    def __init__(self):
        # 设置Chrome选项
        chrome_options = Options()
        chrome_options.add_argument('--headless')  # 无头模式
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')

        # 连接到Docker容器中的Chromium
        self.driver = webdriver.Remote(
            command_executor='http://172.17.0.2:4444/wd/hub',
            options=chrome_options
        )
        
        self.wait = WebDriverWait(self.driver, 20)
        self.data = []
        
    def login(self, username, password):
        """登录Pinterest"""
        try:
            print("正在打开Pinterest...")
            self.driver.get('https://www.pinterest.com')
            time.sleep(3)
            
            # 点击登录按钮
            login_button = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, '//button[contains(text(),"Log in")]'))
            )
            login_button.click()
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
            submit_button = self.driver.find_element(By.XPATH, '//button[@type="submit"]')
            submit_button.click()
            
            print("等待登录完成...")
            time.sleep(5)
            print("登录成功！")
            return True
        except Exception as e:
            print(f"登录失败: {e}")
            return False
    
    def search_hashtag(self, hashtag='AI'):
        """搜索指定的hashtag"""
        try:
            print(f"正在搜索hashtag: {hashtag}")
            search_box = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[data-test-id="search-input"]'))
            )
            search_box.clear()
            search_box.send_keys(f"#{hashtag}")
            time.sleep(2)
            search_box.send_keys(Keys.RETURN)
            time.sleep(5)
            print(f"搜索完成: {hashtag}")
            return True
        except Exception as e:
            print(f"搜索失败: {e}")
            return False
    
    def scroll_and_collect(self, scroll_times=5):
        """下拉刷取内容"""
        print("开始下拉刷取内容...")
        collected_pins = []
        
        for i in range(scroll_times):
            # 滚动页面
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(3)
            
            # 获取当前可见的pins
            pins = self.driver.find_elements(By.CSS_SELECTOR, '[data-test-id="pin"]')
            print(f"第{i+1}次滚动，发现{len(pins)}个pins")
            
            for pin in pins:
                try:
                    # 提取pin信息
                    pin_data = self.extract_pin_info(pin)
                    if pin_data:
                        collected_pins.append(pin_data)
                except Exception as e:
                    continue
            
            # 随机等待，模拟真实用户行为
            time.sleep(random.uniform(2, 4))
        
        print(f"总共收集到{len(collected_pins)}个pins")
        return collected_pins
    
    def extract_pin_info(self, pin_element):
        """提取单个pin的信息"""
        try:
            # 获取图片URL
            img_element = pin_element.find_element(By.CSS_SELECTOR, 'img')
            image_url = img_element.get_attribute('src')
            
            # 获取描述
            description_element = pin_element.find_element(By.CSS_SELECTOR, '[data-test-id="pin-title"]')
            description = description_element.text if description_element else ""
            
            # 获取保存数（热度）
            saves_element = pin_element.find_element(By.CSS_SELECTOR, '[data-test-id="save-count"]')
            saves = int(saves_element.text.replace(',', '').replace('k', '000')) if saves_element else 0
            
            # 筛选中等热度（例如：1000-10000次保存）
            if 1000 <= saves <= 10000:
                return {
                    'image_url': image_url,
                    'description': description,
                    'saves': saves,
                    'element': pin_element
                }
            return None
        except Exception as e:
            return None
    
    def analyze_comments(self, pin_data):
        """分析评论，判断是否值得选"""
        try:
            print(f"正在分析pin的评论...")
            
            # 点击pin打开详情页
            pin_data['element'].click()
            time.sleep(3)
            
            # 等待评论加载
            comments = self.wait.until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, '[data-test-id="comment"]'))
            )
            
            positive_count = 0
            total_comments = len(comments)
            
            # 分析评论情感
            for comment in comments:
                comment_text = comment.text.lower()
                if any(word in comment_text for word in ['love', 'good', 'great', 'like', 'want', 'need', 'buy']):
                    positive_count += 1
            
            # 计算正面评论比例
            positive_ratio = positive_count / total_comments if total_comments > 0 else 0
            
            # 判断是否值得选（正面评论比例 > 60%）
            worth_selecting = positive_ratio > 0.6
            
            # 返回上一页
            self.driver.back()
            time.sleep(2)
            
            result = {
                'total_comments': total_comments,
                'positive_comments': positive_count,
                'positive_ratio': positive_ratio,
                'worth_selecting': worth_selecting
            }
            
            print(f"评论分析完成: 总评论{total_comments}, 正面{positive_count}, 比例{positive_ratio:.2%}, 是否值得选: {worth_selecting}")
            return result
            
        except Exception as e:
            print(f"评论分析失败: {e}")
            return {
                'total_comments': 0,
                'positive_comments': 0,
                'positive_ratio': 0,
                'worth_selecting': False
            }
    
    def search_1688_by_image(self, image_url):
        """在1688上以图搜款，获取供应商信息"""
        try:
            print(f"正在1688上搜索图片...")
            
            # 下载图片
            response = requests.get(image_url, timeout=10)
            if response.status_code == 200:
                image_path = f"/tmp/pinterest_image_{int(time.time())}.jpg"
                with open(image_path, 'wb') as f:
                    f.write(response.content)
                
                # 打开1688
                self.driver.get('https://www.1688.com')
                time.sleep(3)
                
                # 点击以图搜款
                image_search_button = self.wait.until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-spm="image-search"]'))
                )
                image_search_button.click()
                time.sleep(2)
                
                # 上传图片
                file_input = self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, 'input[type="file"]'))
                )
                file_input.send_keys(image_path)
                time.sleep(5)
                
                # 获取供应商信息
                suppliers = self.get_supplier_info()
                
                # 删除临时图片
                os.remove(image_path)
                
                return suppliers
            else:
                print("图片下载失败")
                return []
                
        except Exception as e:
            print(f"1688搜索失败: {e}")
            return []
    
    def get_supplier_info(self):
        """获取前2家供应商信息"""
        suppliers = []
        try:
            # 等待搜索结果加载
            supplier_elements = self.wait.until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, '[class*="offer-item"]'))
            )
            
            # 取前2家
            for i, supplier_element in enumerate(supplier_elements[:2]):
                try:
                    supplier_info = {
                        'rank': i + 1,
                        'name': supplier_element.find_element(By.CSS_SELECTOR, '[class*="company-name"]').text,
                        'price': supplier_element.find_element(By.CSS_SELECTOR, '[class*="price"]').text,
                        'link': supplier_element.find_element(By.CSS_SELECTOR, 'a').get_attribute('href'),
                        'phone': '',
                        'wechat': ''
                    }
                    
                    # 尝试获取联系方式
                    try:
                        contact_button = supplier_element.find_element(By.CSS_SELECTOR, '[class*="contact"]')
                        contact_button.click()
                        time.sleep(2)
                        
                        # 获取电话
                        phone_element = self.driver.find_element(By.CSS_SELECTOR, '[class*="phone"]')
                        supplier_info['phone'] = phone_element.text if phone_element else ''
                        
                        # 获取微信
                        wechat_element = self.driver.find_element(By.CSS_SELECTOR, '[class*="wechat"]')
                        supplier_info['wechat'] = wechat_element.text if wechat_element else ''
                        
                        # 关闭联系弹窗
                        close_button = self.driver.find_element(By.CSS_SELECTOR, '[class*="close"]')
                        close_button.click()
                        time.sleep(1)
                    except:
                        pass
                    
                    suppliers.append(supplier_info)
                    
                except Exception as e:
                    print(f"获取供应商{i+1}信息失败: {e}")
                    continue
                    
        except Exception as e:
            print(f"获取供应商信息失败: {e}")
            
        return suppliers
    
    def save_to_excel(self, data):
        """保存数据到Excel（带图片）"""
        try:
            print("正在保存数据到Excel...")
            
            # 创建输出目录
            output_dir = '/tmp/pinterest_results'
            os.makedirs(output_dir, exist_ok=True)
            
            # 创建Excel文件
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            excel_path = f'{output_dir}/pinterest_analysis_{timestamp}.xlsx'
            image_dir = f'{output_dir}/images_{timestamp}'
            os.makedirs(image_dir, exist_ok=True)
            
            # 准备数据
            rows = []
            for item in data:
                # 下载并保存图片
                image_response = requests.get(item['pin_image'], timeout=10)
                image_filename = f"{item['pin_id']}.jpg"
                image_path = os.path.join(image_dir, image_filename)
                
                with open(image_path, 'wb') as f:
                    f.write(image_response.content)
                
                # 准备Excel行数据
                row = {
                    'Pin ID': item['pin_id'],
                    '图片': image_filename,
                    '描述': item['description'],
                    '热度(保存数)': item['saves'],
                    '评论数': item['comments_analysis']['total_comments'],
                    '正面评论': item['comments_analysis']['positive_comments'],
                    '正面评论比例': f"{item['comments_analysis']['positive_ratio']:.2%}",
                    '是否值得选': '是' if item['comments_analysis']['worth_selecting'] else '否',
                }
                
                # 添加供应商信息
                for i, supplier in enumerate(item['suppliers']):
                    row.update({
                        f'供应商{i+1}名称': supplier['name'],
                        f'供应商{i+1}价格': supplier['price'],
                        f'供应商{i+1}电话': supplier['phone'],
                        f'供应商{i+1}微信': supplier['wechat'],
                        f'供应商{i+1}链接': supplier['link'],
                    })
                
                rows.append(row)
            
            # 创建DataFrame并保存到Excel
            df = pd.DataFrame(rows)
            
            # 使用ExcelWriter以便插入图片
            from openpyxl import load_workbook
            from openpyxl.drawing.image import Image as OpenpyxlImage
            
            # 保存Excel
            df.to_excel(excel_path, index=False, engine='openpyxl')
            
            # 插入图片
            wb = load_workbook(excel_path)
            ws = wb.active
            
            for idx, row in enumerate(rows, start=2):  # 从第2行开始（第1行是标题）
                image_filename = row['图片']
                image_path = os.path.join(image_dir, image_filename)
                
                if os.path.exists(image_path):
                    img = OpenpyxlImage(image_path)
                    img.width = 100  # 设置图片宽度
                    img.height = 100  # 设置图片高度
                    ws.add_image(img, f'B{idx}')  # 在B列插入图片
            
            wb.save(excel_path)
            
            print(f"数据已保存到: {excel_path}")
            print(f"图片已保存到: {image_dir}")
            
            return excel_path, image_dir
            
        except Exception as e:
            print(f"保存Excel失败: {e}")
            return None, None
    
    def send_to_group(self, excel_path, image_dir):
        """发送到群或保存到共享目录"""
        try:
            # 这里需要根据你的具体需求来实现
            # 可以发送到微信群、Discord、Slack等
            
            print("准备发送到群...")
            
            # 示例：发送到共享目录
            shared_dir = '/shared/pinterest_results'
            os.makedirs(shared_dir, exist_ok=True)
            
            # 复制Excel到共享目录
            os.system(f'cp {excel_path} {shared_dir}/')
            
            # 复制图片到共享目录
            os.system(f'cp -r {image_dir} {shared_dir}/')
            
            print(f"数据已发送到共享目录: {shared_dir}")
            
            # 如果需要发送到具体的群，可以在这里添加相应的逻辑
            # 例如：使用微信API、Discord API等
            
            return True
            
        except Exception as e:
            print(f"发送到群失败: {e}")
            return False
    
    def run(self, username, password, hashtag='AI', scroll_times=5):
        """运行完整的工作流程"""
        try:
            # 1. 登录Pinterest
            if not self.login(username, password):
                print("登录失败，退出...")
                return False
            
            # 2. 搜索hashtag
            if not self.search_hashtag(hashtag):
                print("搜索失败，退出...")
                return False
            
            # 3. 下拉刷取内容
            pins = self.scroll_and_collect(scroll_times)
            if not pins:
                print("未找到符合条件的内容，退出...")
                return False
            
            # 4. 分析评论并判断是否值得选
            print("开始分析评论...")
            selected_items = []
            
            for i, pin in enumerate(pins[:10]):  # 最多分析前10个
                print(f"正在分析第{i+1}/{min(10, len(pins))}个pin...")
                
                comments_analysis = self.analyze_comments(pin)
                
                if comments_analysis['worth_selecting']:
                    # 5. 到1688以图搜款
                    suppliers = self.search_1688_by_image(pin['image_url'])
                    
                    selected_item = {
                        'pin_id': f"pin_{int(time.time())}_{i}",
                        'pin_image': pin['image_url'],
                        'description': pin['description'],
                        'saves': pin['saves'],
                        'comments_analysis': comments_analysis,
                        'suppliers': suppliers
                    }
                    
                    selected_items.append(selected_item)
                    
                    if len(selected_items) >= 5:  # 最多选择5个
                        break
            
            print(f"共选择{len(selected_items)}个值得选的内容")
            
            # 6. 保存到Excel
            if selected_items:
                excel_path, image_dir = self.save_to_excel(selected_items)
                
                # 7. 发送到群或保存到共享目录
                if excel_path and image_dir:
                    self.send_to_group(excel_path, image_dir)
                
                return True
            else:
                print("没有找到值得选的内容")
                return False
                
        except Exception as e:
            print(f"工作流程执行失败: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        finally:
            # 关闭浏览器
            self.driver.quit()
            print("工作流程完成，浏览器已关闭")

if __name__ == '__main__':
    # 配置
    PINTEREST_USERNAME = input("请输入你的Pinterest用户名: ")
    PINTEREST_PASSWORD = input("请输入你的Pinterest密码: ")
    HASHTAG = 'AI'  # 要搜索的hashtag
    SCROLL_TIMES = 5  # 下拉次数
    
    # 运行自动化
    automation = PinterestAutomation()
    automation.run(PINTEREST_USERNAME, PINTEREST_PASSWORD, HASHTAG, SCROLL_TIMES)
