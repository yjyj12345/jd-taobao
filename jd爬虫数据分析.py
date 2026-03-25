import pandas as pd
import matplotlib.pyplot as plt
import chardet  # 用于检测文件编码

# 自动检测文件编码
try:
    with open('京东_蜂蜜水_商品数据.csv', 'rb') as f:
        result = chardet.detect(f.read())
    file_encoding = result['encoding']
    print(f"使用编码 {file_encoding} 读取文件")
except:
    # 若检测失败，默认使用GBK
    file_encoding = 'gbk'
    print("编码检测失败，默认使用GBK")

# 使用检测到的编码读取数据
try:
    df = pd.read_csv('京东_蜂蜜水_商品数据.csv', encoding=file_encoding)
except UnicodeDecodeError:
    # 尝试其他常见编码
    print(f"使用 {file_encoding} 读取失败，尝试GBK")
    df = pd.read_csv('京东_蜂蜜水_商品数据.csv', encoding='gbk')

# 提取销量中的数字部分
df['销量'] = df['销量'].astype(str)  # 确保列是字符串类型
df['销量（数值）'] = df['销量'].str.extract(r'(\d+)').astype(float)  # 使用原始字符串

# 按标题分组并计算每种商品的累计销量
cumulative_sales = df.groupby('标题')['销量（数值）'].sum()

# 设置图片清晰度
plt.rcParams['figure.dpi'] = 300

# 设置中文字体为 simhei
plt.rcParams['font.sans-serif'] = ['simhei']

height = 6 * 110 / 210

# 设置图表大小
plt.figure(figsize=(6, height))
bars = cumulative_sales.plot(kind='bar', color='skyblue')

# 设置图表标题和坐标轴标签，并调整字体大小
plt.title('每种商品的累计销量柱状图', fontsize=12)
plt.xlabel('商品标题', fontsize=6)
plt.ylabel('累计销量', fontsize=6)

# 设置 x 轴刻度旋转角度和字体大小
plt.xticks(rotation=85, fontsize=4)

# 调整纵坐标范围，使柱子和数字有合适的空间
plt.ylim(0, cumulative_sales.max() * 1.1)

# 添加数据标签，调整字体大小并设置适当的颜色
for bar in bars.patches:
    height = bar.get_height()
    plt.text(bar.get_x() + bar.get_width() / 2, height,
             f'{height:.0f}', ha='center', va='bottom', fontsize=5, color='black')

# 调整图表边距
plt.subplots_adjust(top=0.878,
                    bottom=0.363,
                    left=0.141,
                    right=0.9)
plt.yticks(fontsize=4)

# 调整布局，使图表更美观
# plt.tight_layout()

# 显示图表
plt.show()