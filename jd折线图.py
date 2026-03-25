import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 以GBK编码读取CSV文件
df = pd.read_csv('京东_蜂蜜水_商品数据.csv', encoding='gbk')

# 查看好评数和差评数列的数据类型
print('好评数列数据类型：', df['好评数'].dtype)
print('差评数列数据类型：', df['差评数'].dtype)

# 将好评数和差评数转换为数值类型，非数值部分转换为NaN
df['好评数'] = pd.to_numeric(df['好评数'], errors='coerce')
df['差评数'] = pd.to_numeric(df['差评数'], errors='coerce')

# 删除包含NaN值的行
df = df.dropna(subset=['好评数', '差评数'])

# 按标题分组，对好评数和差评数进行求和
grouped = df.groupby('标题')[['好评数', '差评数']].sum()

# 设置图片清晰度
plt.rcParams['figure.dpi'] = 300

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['simhei']

# 找出好评数和差评数中的最大值
max_value = max(grouped['好评数'].max(), grouped['差评数'].max())

# 基础偏移量（根据数据范围动态调整）
base_offset = max_value * 0.06

# 绘制折线图
height = 6 * 110 / 210
plt.figure(figsize=(5, height))

# 调整线条粗细和标记大小
plt.plot(grouped.index, grouped['好评数'], label='好评数', marker='o', color='green', linewidth=1, markersize=2)
plt.plot(grouped.index, grouped['差评数'], label='差评数', marker='s', color='red', linewidth=1, markersize=2)

# 设置图表标题和坐标轴标签
plt.title('每种商品的好评数和差评数折线图')
plt.xlabel('商品')
plt.ylabel('数量')

# 设置 x 轴刻度旋转 90 度
plt.xticks(rotation=85, fontsize=4)
plt.yticks(fontsize=4)

# 显示图例
plt.legend(fontsize=6)

# 动态设置纵坐标范围，留出足够空间放置标签
plt.ylim(0, max_value * 1.3)  # 增加上限至1.3倍

# 为好评数添加标签（根据相邻点高度差调整垂直位置）
for i, (x, y) in enumerate(zip(grouped.index, grouped['好评数'])):
    # 计算与相邻点的高度差
    if i > 0 and i < len(grouped) - 1:
        prev_y = grouped['好评数'].iloc[i-1]
        next_y = grouped['好评数'].iloc[i+1]
        # 如果是峰值或谷值，增加偏移量
        if (y > prev_y and y > next_y) or (y < prev_y and y < next_y):
            offset = base_offset * 1.5
        else:
            offset = base_offset
    else:
        offset = base_offset
        
    plt.text(x, y + offset, f'{y:.0f}', ha='center', va='bottom', fontsize=5, color='green')

# 为差评数添加标签（同理）
for i, (x, y) in enumerate(zip(grouped.index, grouped['差评数'])):
    if i > 0 and i < len(grouped) - 1:
        prev_y = grouped['差评数'].iloc[i-1]
        next_y = grouped['差评数'].iloc[i+1]
        if (y > prev_y and y > next_y) or (y < prev_y and y < next_y):
            offset = base_offset * 1.5
        else:
            offset = base_offset
    else:
        offset = base_offset
        
    plt.text(x, y + offset, f'{y:.0f}', ha='center', va='bottom', fontsize=5, color='red')

# 调整子图边距
plt.subplots_adjust(top=0.882, bottom=0.384, left=0.159, right=0.9)

# 显示图表
plt.show()