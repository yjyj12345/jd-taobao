import pandas as pd
from pyecharts import options as opts
from pyecharts.charts import Map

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

# 提取地址列的省市信息，并规范名称
def extract_and_standardize_province(address):
    province_mapping = {
        '北京': '北京市', '天津': '天津市', '上海': '上海市', '重庆': '重庆市',
        '河北': '河北省', '山西': '山西省', '辽宁': '辽宁省', '吉林': '吉林省',
        '黑龙江': '黑龙江省', '江苏': '江苏省', '浙江': '浙江省', '安徽': '安徽省',
        '福建': '福建省', '江西': '江西省', '山东': '山东省', '河南': '河南省',
        '湖北': '湖北省', '湖南': '湖南省', '广东': '广东省', '海南': '海南省',
        '四川': '四川省', '贵州': '贵州省', '云南': '云南省', '陕西': '陕西省',
        '甘肃': '甘肃省', '青海': '青海省', '台湾': '台湾省', '内蒙古': '内蒙古自治区',
        '广西': '广西壮族自治区', '西藏': '西藏自治区', '宁夏': '宁夏回族自治区',
        '新疆': '新疆维吾尔自治区', '香港': '香港特别行政区', '澳门': '澳门特别行政区'
    }
    for key in province_mapping:
        if key in address:
            return province_mapping[key]
    return None

df_combined['省市'] = df_combined['地址'].apply(extract_and_standardize_province)

# 统计不同省市的购买数量
purchase_count = df_combined.groupby('省市').size().reset_index(name='购买数量')

# 对购买数量进行排序
sorted_counts = sorted(purchase_count['购买数量'])
num_values = len(sorted_counts)

# 确定较少、中等、较多的分界点
lower_cutoff = sorted_counts[num_values // 3]
upper_cutoff = sorted_counts[2 * num_values // 3]

# 定义颜色分段
pieces = [
    {"max": lower_cutoff, "min": 0, "label": "较少", "color": "blue"},
    {"max": upper_cutoff, "min": lower_cutoff + 1, "label": "中等", "color": "yellow"},
    {"max": float('inf'), "min": upper_cutoff + 1, "label": "较多", "color": "red"}
]

# 准备数据供 pyecharts 使用
data = list(zip(purchase_count['省市'], purchase_count['购买数量']))

# 创建中国地图对象
china_map = (
    Map()
   .add("蜂蜜水购买数量", data, "china")
   .set_global_opts(
        title_opts=opts.TitleOpts(title="不同省市蜂蜜水购买数量分布"),
        visualmap_opts=opts.VisualMapOpts(
            min_=0,
            max_=purchase_count['购买数量'].max(),
            is_piecewise=True,
            pieces=pieces
        ),
        toolbox_opts=opts.ToolboxOpts(is_show=True)
    )
)

# 渲染地图到 HTML 文件
china_map.render("honey_water_purchase_distribution.html")