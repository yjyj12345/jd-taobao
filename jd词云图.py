import pandas as pd
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import jieba
import chardet

# 检测文件编码
try:
    with open('京东_蜂蜜水_商品数据.csv', 'rb') as f:
        result = chardet.detect(f.read())
    file_encoding = result['encoding']
except Exception as e:
    print(f"编码检测失败: {e}，默认使用GBK编码")
    file_encoding = 'gbk'

# 读取CSV文件
try:
    df = pd.read_csv('京东_蜂蜜水_商品数据.csv', encoding=file_encoding)
    print(f"成功使用{file_encoding}编码读取文件")
except UnicodeDecodeError:
    print("使用GBK编码尝试读取")
    df = pd.read_csv('京东_蜂蜜水_商品数据.csv', encoding='gbk')
except Exception as e:
    print(f"读取文件时出错: {e}")
    exit(1)

# 定义停用词列表
stopwords = ['的', '了', '是', '在', '和', '也', '有', '就', '都', '这', '那', '很']

# 假设评论列名为'评论'，如果实际列名不同，请修改
comments = df['评论'].dropna().tolist()

# 对评论进行分词并去除停用词
all_words = []
for comment in comments:
    words = jieba.lcut(comment)
    for word in words:
        if word not in stopwords:
            all_words.append(word)

# 将分词结果转换为字符串
text = ' '.join(all_words)

# 设置图片清晰度
plt.rcParams['figure.dpi'] = 1000

# 设置中文字体为 simhei
plt.rcParams['font.sans-serif'] = ['simhei']

# 生成词云图，设置合适的宽度和高度以优化清晰度
wordcloud = WordCloud(background_color='white', font_path='simhei.ttf', width=2000, height=1500).generate(text)

# 显示词云图
plt.imshow(wordcloud, interpolation='bilinear')
plt.axis('off')

# 调整子图边距，减少四周空白
plt.subplots_adjust(left=0, right=1, top=1, bottom=0)

plt.show()