import pandas as pd
import matplotlib.pyplot as plt

# 读取京东数据，尝试GBK和GB2312编码
try:
    df_jd = pd.read_csv('京东_蜂蜜水_商品数据.csv', encoding='gbk')
except UnicodeDecodeError:
    df_jd = pd.read_csv('京东_蜂蜜水_商品数据.csv', encoding='gb2312')

# 读取淘宝数据，尝试GBK和GB2312编码
try:
    df_tb = pd.read_csv('淘宝_蜂蜜水_商品数据.csv', encoding='gbk')
except UnicodeDecodeError:
    df_tb = pd.read_csv('淘宝_蜂蜜水_商品数据.csv', encoding='gb2312')

# 合并数据
df_combined = pd.concat([df_jd, df_tb])

# 筛选购买次数大于 1 的记录
df_filtered = df_combined[df_combined['购买次数'] > 1]

# 将标题列转换为字符串类型
df_filtered['标题'] = df_filtered['标题'].astype(str)

# 找出所有可能的蜂蜜类型
all_words = set()
for title in df_filtered['标题']:
    words = [word for word in title.split() if '蜜' in word]
    all_words.update(words)
all_words = list(all_words)

# 定义函数来标记每行数据的蜂蜜类型
def mark_types(title):
    return [1 if honey_type in title else 0 for honey_type in all_words]

# 应用函数并创建新的列
type_matrix = df_filtered['标题'].apply(mark_types)
type_df = pd.DataFrame(type_matrix.tolist(), columns=all_words, index=df_filtered.index)
df_filtered = pd.concat([df_filtered, type_df], axis=1)

# 统计各类型蜂蜜水的回购次数
repurchase_count = df_filtered[all_words].multiply(df_filtered['购买次数'], axis=0).sum()

# 设置图片清晰度
plt.rcParams['figure.dpi'] = 300

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['simhei']

# 设置图形大小，增加宽度和高度
plt.figure(figsize=(6, 3))

# 绘制柱状图
bars = plt.bar(repurchase_count.index, repurchase_count.values)

# 在每个柱子上方标注回购数量，并设置数字大小
for bar in bars:
    height = bar.get_height()
    plt.annotate(f'{height}', xy=(bar.get_x() + bar.get_width() / 2, height),
                 xytext=(0, 0.1), textcoords='offset points', ha='center', va='bottom', fontsize=6)

# 设置图表标题和坐标轴标签
plt.title('各类型蜂蜜水的回购情况')
plt.xlabel('商品类型')
plt.ylabel('回购次数')

# 设置横坐标字体大小并旋转 90 度
plt.xticks(rotation=80, fontsize=6)

# 自动调整子图参数，使之填充整个图像区域
plt.tight_layout()

# 显示图形
plt.show()