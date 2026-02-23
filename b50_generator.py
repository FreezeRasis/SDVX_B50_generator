import os

from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import math
from typing import List, Dict, Tuple
from enum import Enum
import pymysql

class Theme(Enum):
    """主题枚举"""
    DARK = "dark"  # 暗黑主题
    LIGHT = "light"  # 明亮主题
    NEON = "neon"  # 霓虹主题
    RETRO = "retro"  # 复古主题
    CHERRY = "cherry"  # 樱花主题
    CYBERPUNK = "cyberpunk"  # 赛博朋克主题


class Layout(Enum):
    """布局枚举"""
    VERTICAL_50 = (10, 5)  # 传统50首，10列5行
    HORIZONTAL_51 = (3, 17)  # 新布局，3列17行
    COMPACT_25 = (5, 5)  # 紧凑布局


class B50ImageGenerator:
    def __init__(self,
                 width=1080,
                 height=1920,
                 theme: Theme = Theme.DARK,
                 layout: Layout = Layout.HORIZONTAL_51):
        """初始化生成器"""
        self.width = width
        self.height = height
        self.theme = theme
        self.layout = layout
        self.columns, self.rows = layout.value

        # 根据主题设置颜色
        self.set_theme_colors()

        # 创建基础图像
        self.image = Image.open(r"/home/ubuntu/webui/website/static/nabura_haikei.png")  # 背景图片
        factor = 0.3
        enhancer = ImageEnhance.Brightness(self.image)
        self.image = enhancer.enhance(factor)
        self.draw = ImageDraw.Draw(self.image)
        # 加载字体
        self.load_fonts()

        # 封面缓存
        self.cover_cache = {}

        # 计算布局参数
        self.calculate_layout()

    def set_theme_colors(self):
        """根据主题设置颜色方案"""
        # 霓虹主题
        self.background_color = (0, 5, 15)
        self.card_color = (10, 15, 30)
        self.text_color = (220, 220, 220)
        self.text_dark_color = (80, 80, 80)
        self.score_create_time_color = (80, 80, 80)
        self.accent_color = (255, 255, 255)
        self.highlight_color = (255, 20, 147)
        self.border_color = (62, 87, 66)
        self.secondary_color = (33, 50, 33)

    def get_class_and_stage(self, volforce):
        if volforce >= 21.00:
            return "10", "2"
        elif volforce >= 20.00:
            return "10", "1"
        elif volforce >= 19.75:
            return "09", "4"
        elif volforce >= 19.50:
            return "09", "3"
        elif volforce >= 19.25:
            return "09", "2"
        elif volforce >= 19.00:
            return "09", "1"
        elif volforce >= 18.75:
            return "08", "4"
        elif volforce >= 18.50:
            return "08", "3"
        elif volforce >= 18.25:
            return "08", "2"
        elif volforce >= 18.00:
            return "08", "1"
        elif volforce >= 17.75:
            return "07", "4"
        elif volforce >= 17.50:
            return "07", "3"
        elif volforce >= 17.25:
            return "07", "2"
        elif volforce >= 17.00:
            return "07", "1"
        elif volforce >= 16.75:
            return "06", "4"
        elif volforce >= 16.50:
            return "06", "3"
        elif volforce >= 16.25:
            return "06", "2"
        elif volforce >= 16.00:
            return "06", "1"
        elif volforce >= 15.75:
            return "05", "4"
        elif volforce >= 15.50:
            return "05", "3"
        elif volforce >= 15.25:
            return "05", "2"
        elif volforce >= 15.00:
            return "05", "1"
        elif volforce >= 14.75:
            return "04", "4"
        elif volforce >= 14.50:
            return "04", "3"
        elif volforce >= 14.25:
            return "04", "2"
        elif volforce >= 14.00:
            return "04", "1"
        elif volforce >= 13.50:
            return "03", "4"
        elif volforce >= 13.00:
            return "03", "3"
        elif volforce >= 12.50:
            return "03", "2"
        elif volforce >= 12.00:
            return "03", "1"
        elif volforce >= 11.50:
            return "02", "4"
        elif volforce >= 11.00:
            return "02", "3"
        elif volforce >= 10.50:
            return "02", "2"
        elif volforce >= 10.00:
            return "02", "1"
        elif volforce >= 7.50:
            return "01", "4"
        elif volforce >= 5.00:
            return "01", "3"
        elif volforce >= 2.50:
            return "01", "2"
        elif volforce >= 0:
            return "01", "1"
        else:
            return "01", "1"

    def calculate_layout(self):
        """计算布局参数"""
        # 边距
        self.margin_x = 60
        self.margin_y = 180  # 顶部留更多空间给标题

        # 可用区域
        available_width = self.width - 2 * self.margin_x
        available_height = self.height - self.margin_y - 80  # 底部留空间


            # 3列17行布局
        self.card_width = (available_width - (self.columns - 1) * 20) // self.columns
        self.card_height = 90  # 固定高度，使行更紧凑
        self.card_spacing_x = 20
        self.card_spacing_y = 5  # 行间距很小

        # 封面尺寸
        self.cover_size = 75

    def load_fonts(self):
        """加载字体"""
        try:
            self.title_font = ImageFont.truetype("/home/ubuntu/webui/website/static/fonts/思源黑体-Medium.otf", 56)
            self.header_font = ImageFont.truetype("/home/ubuntu/webui/website/static/fonts/continuum_medium.ttf", 20)
            self.song_font = ImageFont.truetype("/home/ubuntu/webui/website/static/fonts/思源黑体-Medium.otf", 15)
            self.detail_font = ImageFont.truetype("/home/ubuntu/webui/website/static/fonts/思源黑体-Medium.otf", 20)
            self.score_small_font = ImageFont.truetype("/home/ubuntu/webui/website/static/fonts/思源黑体-Medium.otf", 13)
            self.score_create_time_font = ImageFont.truetype("/home/ubuntu/webui/website/static/fonts/思源黑体-Medium.otf", 12)
            self.detail_volforce_font = ImageFont.truetype("/home/ubuntu/webui/website/static/fonts/continuum_medium.ttf", 27)
            self.small_font = ImageFont.truetype("/home/ubuntu/webui/website/static/fonts/思源黑体-Medium.otf", 15)
            self.stats_font = ImageFont.truetype("/home/ubuntu/webui/website/static/fonts/思源黑体-Medium.otf", 30)
        except:
            # 使用默认字体
            self.title_font = ImageFont.load_default()
            self.header_font = ImageFont.load_default()
            self.song_font = ImageFont.load_default()
            self.detail_font = ImageFont.load_default()
            self.small_font = ImageFont.load_default()
            self.stats_font = ImageFont.load_default()

    def create_placeholder_cover(self, song_name: str, size: Tuple[int, int] = (65, 65)) -> Image.Image:
        """创建占位封面图"""
        cover = Image.new('RGBA', size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(cover)


        # 默认渐变
        for y in range(size[1]):
            factor = y / size[1]
            r = int(self.accent_color[0] * (0.3 + 0.7 * factor))
            g = int(self.accent_color[1] * (0.3 + 0.7 * factor))
            b = int(self.accent_color[2] * (0.3 + 0.7 * factor))
            draw.line([(0, y), (size[0], y)], fill=(r, g, b, 255))

        return cover

    def draw_rounded_rectangle(self, x1, y1, x2, y2, radius=15, fill=None, outline=None, width=1):
        """绘制填充的圆角矩形（修正版）"""
        # 创建一个临时图像来绘制圆角矩形
        temp_width = x2 - x1
        temp_height = y2 - y1
        temp_img = Image.new('RGBA', (temp_width, temp_height), (0, 0, 0, 0))
        temp_draw = ImageDraw.Draw(temp_img)

        # 绘制四个圆角
        temp_draw.ellipse([0, 0, radius * 2, radius * 2], fill=fill)  # 左上
        temp_draw.ellipse([temp_width - radius * 2, 0, temp_width, radius * 2], fill=fill)  # 右上
        temp_draw.ellipse([0, temp_height - radius * 2, radius * 2, temp_height], fill=fill)  # 左下
        temp_draw.ellipse([temp_width - radius * 2, temp_height - radius * 2, temp_width, temp_height], fill=fill)  # 右下

        # 绘制矩形主体部分
        temp_draw.rectangle([radius, 0, temp_width - radius, temp_height], fill=fill)  # 上下矩形
        temp_draw.rectangle([0, radius, temp_width, temp_height - radius], fill=fill)  # 左右矩形

        # 绘制边框（如果指定）
        if outline:
            # 绘制四个圆角的边框
            temp_draw.arc([0, 0, radius * 2, radius * 2], 180, 270, fill=outline, width=width)  # 左上
            temp_draw.arc([temp_width - radius * 2, 0, temp_width, radius * 2], 270, 360, fill=outline,
                          width=width)  # 右上
            temp_draw.arc([0, temp_height - radius * 2, radius * 2, temp_height], 90, 180, fill=outline,
                          width=width)  # 左下
            temp_draw.arc([temp_width - radius * 2, temp_height - radius * 2, temp_width, temp_height], 0, 90,
                          fill=outline, width=width)  # 右下

            # 绘制直线边框
            temp_draw.line([radius, 0, temp_width - radius, 0], fill=outline, width=width)  # 上边
            temp_draw.line([radius, temp_height, temp_width - radius, temp_height], fill=outline, width=width)  # 下边
            temp_draw.line([0, radius, 0, temp_height - radius], fill=outline, width=width)  # 左边
            temp_draw.line([temp_width, radius, temp_width, temp_height - radius], fill=outline, width=width)  # 右边

        # 将临时图像粘贴到主图像上
        self.image.paste(temp_img, (x1, y1), temp_img)

    def draw_simple_rounded_rectangle(self, x1, y1, x2, y2, radius=15, fill=None, outline=None, width=1):
        """简化的圆角矩形绘制方法（使用PIL的rounded_rectangle方法）"""
        # PIL的ImageDraw在较新版本中支持rounded_rectangle
        try:
            self.draw.rounded_rectangle([x1, y1, x2, y2], radius=radius, fill=fill, outline=outline, width=width)
        except:
            # 如果不支持rounded_rectangle，使用自定义方法
            self.draw_rounded_rectangle(x1, y1, x2, y2, radius, fill, outline, width)

    def draw_compact_song_card(self, x: int, y: int, index: int, song_data: Dict):
        """绘制紧凑型歌曲卡片（用于3x17布局）"""
        padding = 8

        # 绘制卡片背景 - 使用新的圆角矩形方法
        self.draw_simple_rounded_rectangle(x, y, x + self.card_width, y + self.card_height,
                                           radius=8, fill=self.card_color, outline=self.border_color)


        # ============= 封面部分=============
        cover_x = x + padding
        cover_y = y + (self.card_height - self.cover_size) // 2

        # 尝试从文件加载封面
        songid = song_data.get('songid')
        chart = song_data.get('chart')
        cover_img = '/home/ubuntu/webui/website/static/img/jk_' + str(songid).zfill(4) + '_1.png'
        if os.path.exists('/home/ubuntu/webui/website/static/img/jk_' + str(songid).zfill(4) + '_' + str(int(chart) + 1) + '.png'):
            cover_img = '/home/ubuntu/webui/website/static/img/jk_' + str(songid).zfill(4) + '_' + str(int(chart) + 1) + '.png'
        self.image.paste(Image.open(cover_img).resize((self.cover_size,self.cover_size)), (cover_x, cover_y))

        # 歌曲信息区域（右侧）
        info_x = cover_x + self.cover_size + 6
        info_width = self.card_width - (info_x - x) - padding

        # 歌曲名（单行显示，自动截断）
        song_name = song_data.get('name', 'Unknown Song')

        # 方法1：简单计算可用宽度
        available_width = info_width  # 预留一些边距

        # 计算完整歌曲名的宽度
        full_name_width = self.draw.textlength(song_name, font=self.song_font)

        if full_name_width <= available_width:
            # 如果宽度足够，显示完整名称
            display_name = song_name
        else:
            # 如果宽度不够，逐步截断
            display_name = song_name
            ellipsis = "..."
            ellipsis_width = self.draw.textlength(ellipsis, font=self.song_font)

            # 从后往前逐步减少字符，直到找到合适的长度
            while len(display_name) > 1:
                # 计算当前名称加省略号的宽度
                current_width = self.draw.textlength(display_name + ellipsis, font=self.song_font)

                if current_width <= available_width:
                    # 找到合适的长度
                    display_name = display_name + ellipsis
                    break
                else:
                    # 移除最后一个字符
                    display_name = display_name[:-1]

            # 如果截断后太短，至少显示前几个字符
            if len(display_name) <= 3 and len(song_name) > 3:
                display_name = song_name[:3] + ellipsis

        # 绘制截断后的歌曲名
        self.draw.text((info_x, y + 2), display_name,
                       font=self.song_font, fill=self.text_color)

        # 难度等级
        level = song_data.get('level', '?')
        if float(level) < 17.0:
            level = str(level).replace('.0','')
        chart = str(song_data.get('chart_name', '?'))
        self.draw.text((info_x, y + 24), f"{chart} {level}",
                       font=self.small_font, fill=self.get_chart_color(chart))

        # 成绩创建的时间

        create_time =song_data.get('create_time', '?')
        self.draw.text((info_x, y + 67), create_time[:10], font=self.score_create_time_font, fill=self.score_create_time_color)

        # VF
        volforce = song_data.get('volforce', '?')
        volforce_text = f"{volforce:.1f}"
        volforce_width = self.draw.textlength(volforce_text, font=self.detail_volforce_font)
        volforce_x = x + self.card_width - padding - volforce_width
        self.draw.text((volforce_x, y + self.card_height - 64), volforce_text,
                       font=self.detail_volforce_font, fill=self.text_color)

        # 分数（右侧对齐）
        score_text = str(song_data.get('score', 0))
        temp_width = self.draw.textlength(score_text[:-4], font=self.detail_font)
        self.draw.text((x - temp_width + 267, y + 57), score_text[:-4],
                       font=self.detail_font, fill=self.text_color)
        self.draw.text((x + 269, y + 65), score_text[-4:],
                       font=self.score_small_font, fill=self.text_dark_color)

        # clear lamp（分数左侧）
        lamp_img = Image.open('/home/ubuntu/webui/website/static/lamp/'+song_data['lamp_path'])
        self.image.paste(lamp_img.resize((26,20),Image.Resampling.LANCZOS), (x+185, y+63), lamp_img.resize((26,20),Image.Resampling.LANCZOS))

    def get_rank_color(self, rank: int) -> Tuple[int, int, int]:
        """根据排名获取背景颜色"""
        if rank == 1:
            return (255, 215, 0)  # 金色
        elif rank == 2:
            return (192, 192, 192)  # 银色
        elif rank == 3:
            return (205, 127, 50)  # 铜色
        elif rank <= 10:
            return self.accent_color
        else:
            return self.secondary_color

    def get_rating_color(self, rating: str) -> Tuple[int, int, int]:
        """根据评级获取颜色"""
        rating_colors = {
            'SSS+': (255, 215, 0),  # 金色
            'SSS': (255, 215, 0),
            'SS+': (255, 105, 180),  # 粉色
            'SS': (255, 105, 180),
            'S+': (255, 140, 160),
            'S': (255, 182, 193),
            'AAA+': (144, 238, 144),
            'AAA': (144, 238, 144),
            'AA+': (173, 216, 230),
            'AA': (173, 216, 230),
            'A+': (221, 160, 221),
            'A': (221, 160, 221),
            'B': (255, 218, 185),
            'C': (192, 192, 192),
            'D': (128, 128, 128),
            'F': (105, 105, 105)
        }
        return rating_colors.get(rating.upper(), self.text_color)

    def get_chart_color(self, chart) -> Tuple[int, int, int]:
        """根据难度获取颜色"""
        try:
            if 'NOV' in chart:
                return 90,73,251
            elif 'ADV' in chart:
                return 251,182,73
            elif 'EXH' in chart:
                return 251,73,76
            elif 'MXM' in chart:
                return 172,172,172
            elif 'GRV' in chart:
                return 251,143,73
            elif 'HVN' in chart:
                return 73,201,251
            elif 'VVD' in chart:
                return 255,89,205
            elif 'XCD' in chart:
                return 255,89,205
            elif 'NBL' in chart:
                return 138, 43, 226
            elif 'ULT' in chart:
                return 255,221,87
            else:
                return 169, 169, 169
        except:
            return self.secondary_color

    def draw_theme_background(self):
        """绘制主题背景"""
        for x in range(0, self.width, 50):
            for y in range(0, self.height, 50):
                alpha = int(30 + 20 * math.sin(x / 100 + y / 100))
                color = (
                    int(255 * math.sin(x / 200)),
                    int(255 * math.cos(y / 200)),
                    int(255 * math.sin((x + y) / 200)),
                    alpha
                )

    def draw_title_section(self, player_data: Dict):
        """绘制标题区域"""

        # 标题背景
        title_bg_height = 140

        # 玩家名字
        player_name = player_data.get('player_name', 'Rhythm Player')
        player_text = f"PLAYER: {player_name}"

        # 评级
        rating = player_data.get('rating', 0.00)
        rating_text = f"VOLFORCE: {rating:.3f}"

        # RIVAL ID
        rival_id = player_data.get('rival_id', 0)
        rival_id_text = f"RIVAL ID: {rival_id}"

        # 计算位置
        start_x = 300

        # 绘制玩家名
        self.draw.text((start_x, 35), player_text+'\n'+rating_text+'\n'+rival_id_text,
                       font=self.header_font, fill=self.text_color)



        # 绘制VOLFORCE LOGO
        vf_class = self.get_class_and_stage(rating)
        print(vf_class)
        img = Image.open(f"/home/ubuntu/webui/website/static/force_icon/force_icon_{vf_class[0]}.png").convert("RGBA")
        self.image.paste(img.resize((int(img.width * 0.5), int(img.height * 0.5))), (950, 25),
                         img.resize((int(img.width * 0.5), int(img.height * 0.5))))
        img = Image.open(f"/home/ubuntu/webui/website/static/force_icon/force_0{vf_class[1]}.png").convert("RGBA")
        self.image.paste(img.resize((int(img.width * 0.5), int(img.height * 0.5))), (960, 96),
                         img.resize((int(img.width * 0.5), int(img.height * 0.5))))

        # 分隔线
        line_y = title_bg_height - 2
        self.draw.line([(50, line_y), (self.width - 50, line_y)],
                       fill=self.border_color, width=2)

    def draw_song_grid(self, songs_data: List[Dict]):
        """绘制歌曲网格"""
        for i, song in enumerate(songs_data[:self.columns * self.rows]):
            col = i % self.columns
            row = i // self.columns

            x = self.margin_x + col * (self.card_width + self.card_spacing_x)
            y = self.margin_y + row * (self.card_height + self.card_spacing_y)

            self.draw_compact_song_card(x, y, i + 1, song)

    def draw_stats_panel(self,):
        """绘制统计面板"""
        import datetime
        gen_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        dist_text = f"Generated by RICE NETWORK at {gen_time}"

        text_width = self.draw.textlength(dist_text, font=self.detail_font)
        self.draw.text(((self.width - text_width) // 2,  1880),
                       dist_text, font=self.detail_font, fill=self.secondary_color)


    # def get_rating_background_color(self, rating: float) -> Tuple[int, int, int]:
    #     """根据评级分数获取背景颜色"""
    #     if rating >= 15.0:
    #         return (255, 215, 0)  # 金色
    #     elif rating >= 14.0:
    #         return (255, 105, 180)  # 粉色
    #     elif rating >= 13.0:
    #         return (144, 238, 144)  # 浅绿
    #     elif rating >= 12.0:
    #         return (173, 216, 230)  # 浅蓝
    #     elif rating >= 11.0:
    #         return (221, 160, 221)  # 紫色
    #     else:
    #         return (192, 192, 192)  # 银色

    def generate_b50(self, player_data: Dict, songs_data: List[Dict]):
        """生成B50图片"""
        img = Image.open('/home/ubuntu/webui/website/static/icon/logo.png').convert("RGBA")

        self.image.paste(img.resize((int(img.width * 0.3), int(img.height*0.3))), (80,30),img.resize((int(img.width * 0.3), int(img.height*0.3))))

        # 绘制标题区域
        self.draw_title_section(player_data)

        # 绘制歌曲网格
        self.draw_song_grid(songs_data)

        # 绘制统计面板
        self.draw_stats_panel()

        return self.image

    def save_image(self, filename: str = None):
        """保存图片"""
        if filename is None:
            theme_name = self.theme.value
            layout_name = f"{self.columns}x{self.rows}"
            filename = f"b50_{theme_name}_{layout_name}.png"

        self.image.save(filename, quality=95, optimize=True)
        print(f"✅ 图片已保存: {filename}")
        return filename


# 主测试函数
def test_fixed_rounded_rectangles():
    """测试修复的圆角矩形功能"""
    print("测试圆角矩形绘制...")

    # 创建一个简单的测试图像
    test_img = Image.new('RGB', (800, 400), (240, 240, 240))
    test_draw = ImageDraw.Draw(test_img)

    # 方法1: 使用PIL的rounded_rectangle（如果可用）
    try:
        test_draw.rounded_rectangle([50, 50, 250, 150], radius=20, fill=(255, 100, 100), outline=(0, 0, 0), width=2)
        print("✓ 使用PIL内置的rounded_rectangle方法")
    except AttributeError:
        print("⚠ PIL版本不支持rounded_rectangle，使用自定义方法")

    # 创建一个新的生成器实例测试
    player_data = {
        'player_name': '测试玩家',
        'rating': 12.5,
        'play_count': 500,
        'max_combo': 300
    }

    songs_data = []
    for i in range(10):
        songs_data.append({
            'name': f'测试歌曲 {i + 1}',
            'artist': '测试艺术家',
            'score': 950000 + i * 5000,
            'rating': ['SS', 'S', 'A'][i % 3],
            'level': 12.5,
            'accuracy': 97.5,
            'full_combo': True,
            'all_perfect': i < 3
        })

    # 测试不同主题的圆角矩形
    themes_to_test = [Theme.DARK, Theme.LIGHT, Theme.NEON]

    for theme in themes_to_test:
        print(f"\n测试 {theme.value} 主题...")
        generator = B50ImageGenerator(
            width=1200,
            height=800,
            theme=theme,
            layout=Layout.HORIZONTAL_51
        )

    print("\n✅ 圆角矩形测试完成！")


# 主要使用函数
def create_custom_b50(
        player_data: Dict,
        songs_data: List[Dict],
        theme: str = "dark",
        layout: str = "horizontal_51",
        output_path: str = None
) -> str:
    """
    创建自定义B50图片

    参数:
    player_data: 玩家数据
    songs_data: 歌曲数据
    theme: 主题名称 (dark, light, neon, retro, cherry, cyberpunk)
    layout: 布局名称 (horizontal_51, vertical_50, compact_25)
    output_path: 输出路径

    返回:
    生成的图片路径
    """
    # 转换主题
    theme_map = {
        'dark': Theme.DARK,
        'light': Theme.LIGHT,
        'neon': Theme.NEON,
        'retro': Theme.RETRO,
        'cherry': Theme.CHERRY,
        'cyberpunk': Theme.CYBERPUNK
    }

    # 转换布局
    layout_map = {
        'horizontal_51': Layout.HORIZONTAL_51,
        'vertical_50': Layout.VERTICAL_50,
        'compact_25': Layout.COMPACT_25
    }

    theme_enum = theme_map.get(theme.lower(), Theme.DARK)
    layout_enum = layout_map.get(layout.lower(), Layout.HORIZONTAL_51)

    # 根据布局调整尺寸

    width, height = 1080, 1920

    # 创建生成器
    generator = B50ImageGenerator(
        width=width,
        height=height,
        theme=theme_enum,
        layout=layout_enum
    )

    # 生成图片
    generator.generate_b50(player_data, songs_data)

    # 保存图片
    if output_path is None:
        output_path = f"b50_{theme}_{layout}.png"

    return generator.save_image(output_path)


if __name__ == "__main__":
    card_no = '012E50E734898F87' # card_number
    connection = pymysql.connect(
        host='127.0.0.1',
        user='root',
        password='password',
        db='sdvx',
        port=3306,
        charset='utf8',
        autocommit=True,
        cursorclass=pymysql.cursors.DictCursor
    )
    cursor = connection.cursor()
    sql_get_name = """SELECT json_unquote(json_extract(data, '$.name')) player_name FROM profile where refid = 
            (select refid.refid from card right join refid on card.userid = refid.userid where refid.version =6 and 
            card.id = %s)"""
    sql_get_vf = """SELECT SUM(VF)/100 VOLFORCE FROM (    
    select 
        TRUNCATE(t.difficulty*(t.points/10000000)*t.GRADE_MUL*CLEARTYPE_MUL*2, 1) VF 
    from 
        ( 
        select 
            s.userid, 
            s.points, 
            json_extract(s.`data`, 
            '$.grade') GRADE, 
            CASE 
                json_extract(s.`data`, 
                '$.grade') 
            WHEN 900 THEN 1.05 
                WHEN 800 THEN 1.02 
                WHEN 700 THEN 1 
                WHEN 650 THEN 0.97 
                WHEN 600 THEN 0.94 
                WHEN 550 THEN 0.91 
                WHEN 500 THEN 0.88 
                WHEN 400 THEN 0.85 
                WHEN 300 THEN 0.82 
                ELSE 0.8 
            END GRADE_MUL, 
            CASE 
                json_extract(s.`data`, 
                '$.clear_type') 
            WHEN 500 THEN 1.1 
                WHEN 400 THEN 1.05 
                WHEN 350 THEN 1.04 
                WHEN 300 THEN 1.02 
                WHEN 200 THEN 1 
                ELSE 0.5 
            END CLEARTYPE_MUL, 
            m.name, 
            json_extract(m.`data`, 
            '$.difficulty') difficulty 
        from 
            score s 
        left join music m on 
            s.musicid = m.id 
        where 
            s.userid = 
            (select userid from card where card.id = %s)
            and VERSION = 6) t ORDER BY VF DESC LIMIT 50) vf"""
    sql_get_rival_id = """select extid from extid where userid = (select userid from card where card.id = %s)"""
    cursor.execute(sql_get_name, card_no)
    player_name = cursor.fetchone()['player_name']
    cursor.execute(sql_get_vf, card_no)
    vf = cursor.fetchone()['VOLFORCE']
    cursor.execute(sql_get_rival_id, card_no)
    rival_id = cursor.fetchone()['extid']

    player_data = {
        'player_name': player_name,
        'rating': vf,
        'rival_id': rival_id,
    }

    sql_b50 = """select
                    t.songid ,
                    t.chart,
                    t.name,
                    t.difficulty,
                    t.level,
                    t.cleartype,
                    t.points,
                    TRUNCATE(t.level/10 *(t.points / 10000000)* t.GRADE_MUL * CLEARTYPE_MUL * 2, 1) VF,
                    FROM_UNIXTIME(t.timestamp) update_time,
                    t.exscore,
                    t.critical,
                    t.near,
                    t.error,
                    t.just
                from
                    (
                    select
                        m.songid,
                        m.chart,
                        m.name,
                        CASE
                            m.chart 
                        WHEN 0 THEN
                            'NOV'
                            WHEN 1 THEN
                            'ADV'
                            WHEN 2 THEN
                            'EXH'
                            WHEN 3 THEN
                            (
                            select
                                infver
                            from
                                diffinfo
                            where
                                diffinfo.id = 
                                (
                                select
                                    songid
                                from
                                    music
                                where
                                    s.musicid = music.id
                                    and music.version = 6))
                            WHEN 4 THEN
                            'MXM'
                            WHEN 5 THEN
                                'ULT'
                        END DIFFICULTY,
                        json_extract(m.`data`,
                            '$.difficulty')/10 LEVEL,
                        CASE
                            json_extract(s.`data`,
                                '$.clear_type') 
                            WHEN 500 THEN 'P.png'
                            WHEN 400 THEN 'U.png'
                            WHEN 350 THEN 'M.png'
                            WHEN 300 THEN 'H.png'
                            WHEN 200 THEN 'C.png'
                            ELSE 'F.png'
                        END CLEARTYPE,
                        CASE
                            json_extract(s.`data`,
                                '$.clear_type') 
                                WHEN 500 THEN 1.1
                            WHEN 400 THEN 1.06
                            WHEN 350 THEN 1.04
                            WHEN 300 THEN 1.02
                            WHEN 200 THEN 1
                            ELSE 0.5
                        END CLEARTYPE_MUL,
                        s.points,
                        CASE
                            json_extract(s.`data`,
                                '$.grade') 
                            WHEN 900 THEN 'S'
                            WHEN 800 THEN 'AAA+'
                            WHEN 700 THEN 'AAA'
                            WHEN 650 THEN 'AA+'
                            WHEN 600 THEN 'AA'
                            WHEN 550 THEN 'A+'
                            WHEN 500 THEN 'A'
                            WHEN 400 THEN 'B'
                            WHEN 300 THEN 'C'
                            ELSE 'D'
                        END GRADE,
                        CASE
                            json_extract(s.`data`,
                                '$.grade') 
                                WHEN 900 THEN 1.05
                            WHEN 800 THEN 1.02
                            WHEN 700 THEN 1
                            WHEN 650 THEN 0.97
                            WHEN 600 THEN 0.94
                            WHEN 550 THEN 0.91
                            WHEN 500 THEN 0.88
                            WHEN 400 THEN 0.85
                            WHEN 300 THEN 0.82
                            ELSE 0.8
                        END GRADE_MUL,
                        timestamp, 
                        json_extract(s.`data`, '$.exscore') exscore,
                        json_extract(s.`data`, '$.stats.critical') critical,
                        json_extract(s.`data`, '$.stats.near') near,
                        json_extract(s.`data`, '$.stats.error') error,
                        json_extract(s.`data`, '$.stats.just') just
                    from
                        score s
                    left join music m on
                        s.musicid = m.id
                    where
                        s.userid = (select userid from card where id = %s)
                        and m.version = 7) t
                ORDER BY
                    VF DESC,
                    points desc
                LIMIT 50
    """
    cursor.execute(sql_b50, card_no)
    b50_data = cursor.fetchall()
    songs_data = []

    for i in b50_data:
        songs_data.append({
            'songid' : i['songid'],
            'chart' : i['chart'],
            'name': i['name'],
            'score': i['points'],
            'chart_name': i['difficulty'],
            'level': i['level'],
            'volforce' : i['VF'],
            'lamp_path' : i['cleartype'],
            'create_time' : str(i['update_time']),
        })

    # 按分数排序
    songs_data.sort(key=lambda x: x['volforce'], reverse=True)

    create_custom_b50(
        player_data, songs_data,
        theme="neon",
        layout="horizontal_51",
        output_path="b50_fixed_neon_3x17.png"
    )
