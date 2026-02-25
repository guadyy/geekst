from selenium import webdriver
from selenium.webdriver.chrome.options import Options

# 设置Chrome选项
chrome_options = Options()
chrome_options.add_argument('--headless')  # 无头模式
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')

# 连接到Docker容器中的Chromium
driver = webdriver.Remote(
    command_executor='http://172.17.0.2:4444/wd/hub',
    options=chrome_options
)

# 打开Pinterest网站
driver.get('https://www.pinterest.com')

# 打印页面标题以确认成功打开
print(driver.title)

# 关闭浏览器
driver.quit()
