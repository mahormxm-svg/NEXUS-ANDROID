
# -*- coding: utf-8 -*-
# ============================================================
# NEXUS 5.0 | OFFLINE PERSIAN ASSISTANT
# Android / Pydroid 3 / Kivy
# Single-file edition
# ============================================================

# 1. KIVY DIRECTORY FIX
import os
import tempfile

KIVY_HOME = os.path.join(tempfile.gettempdir(), "nexus_kivy_home")

try:
    os.makedirs(KIVY_HOME, exist_ok=True)
    os.environ["KIVY_HOME"] = KIVY_HOME
except Exception:
    pass

# 2. IMPORTS
import re
import json
import ast
import operator
import datetime
import unicodedata

import kivy
from kivy.app import App
from kivy.lang import Builder
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.animation import Animation
from kivy.properties import BooleanProperty, StringProperty
from kivy.core.window import Window
from kivy.core.text import LabelBase
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.graphics import Color, RoundedRectangle

# 3. PATHS
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "nexus_data.json")

# 4. FONT ENGINE
FONT_NAME = "Roboto"
FONT_FOUND = False

FONT_PATHS = [
    "/system/fonts/NotoNaskhArabicUI-Regular.ttf",
    "/system/fonts/NotoNaskhArabic-Regular.ttf",
    "/system/fonts/NotoSansArabicUI-Regular.ttf",
    "/system/fonts/NotoSansArabic-Regular.ttf",
    "/system/fonts/DroidNaskh-Regular.ttf",
    os.path.join(BASE_DIR, "Vazir.ttf"),
    os.path.join(BASE_DIR, "NotoNaskhArabic-Regular.ttf"),
]

for font_path in FONT_PATHS:
    if os.path.isfile(font_path):
        try:
            LabelBase.register(
                name="NexusPersian",
                fn_regular=font_path
            )
            FONT_NAME = "NexusPersian"
            FONT_FOUND = True
            break
        except Exception as error:
            print("Font error:", error)

# 5. PERSIAN SHAPING
try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    RTL_AVAILABLE = True
except ImportError:
    RTL_AVAILABLE = False


def fa(value):
    """Shape Persian text for Kivy labels."""
    value = str(value)

    if not RTL_AVAILABLE:
        return value

    try:
        output = []

        for line in value.split("\n"):
            if not line:
                output.append("")
                continue

            shaped = arabic_reshaper.reshape(line)
            visual = get_display(shaped, base_dir="R")
            output.append(visual)

        return "\n".join(output)

    except Exception as error:
        print("RTL error:", error)
        return value


# 6. TEXT NORMALIZATION
def normalize(value):

    value = str(value).lower().strip()

    replacements = {
        "ي": "ی",
        "ك": "ک",
        "ى": "ی",
        "ۀ": "ه",
        "ة": "ه",
        "\u200c": " ",
        "\u200f": "",
        "\u200e": "",
    }

    for old, new in replacements.items():
        value = value.replace(old, new)

    value = unicodedata.normalize("NFC", value)

    return re.sub(r"\s+", " ", value)


# 7. KNOWLEDGE DATABASE

CAPITALS = {
    "ایران": "تهران",
    "فرانسه": "پاریس",
    "ژاپن": "توکیو",
    "آلمان": "برلین",
    "انگلستان": "لندن",
    "ایتالیا": "رم",
    "اسپانیا": "مادرید",
    "روسیه": "مسکو",
    "چین": "پکن",
    "کانادا": "اتاوا",
    "استرالیا": "کانبرا",
    "ترکیه": "آنکارا",
    "عراق": "بغداد",
    "امارات": "ابوظبی",
    "عربستان": "ریاض",
    "برزیل": "برازیلیا",
    "هند": "دهلی نو",
    "کره جنوبی": "سئول",
    "پاکستان": "اسلام آباد",
    "افغانستان": "کابل",
    "سوئد": "استکهلم",
    "سوئیس": "برن",
    "اتریش": "وین",
    "هلند": "آمستردام",
    "یونان": "آتن",
    "پرتغال": "لیسبون",
    "مصر": "قاهره",
    "نروژ": "اسلو",
    "فنلاند": "هلسینکی",
    "دانمارک": "کپنهاگ",
    "آمریکا": "واشینگتن",
    "مکزیک": "مکزیکوسیتی",
    "قطر": "دوحه",
    "لبنان": "بیروت",
    "گرجستان": "تفلیس",
    "آذربایجان": "باکو",
    "عمان": "مسقط",
    "کره شمالی": "پیونگ یانگ",
    "لهستان": "ورشو",
    "مجارستان": "بوداپست",
    "بلژیک": "بروکسل",
    "ایرلند": "دوبلین",
    "تایلند": "بانکوک",
    "مالزی": "کوالالامپور",
    "اندونزی": "جاکارتا",
    "سنگاپور": "سنگاپور",
    "ویتنام": "هانوی",
    "نیوزیلند": "ولینگتون",
    "آرژانتین": "بوئنوس آیرس",
    "شیلی": "سانتیاگو",
    "عربستان سعودی": "ریاض",
    "آفریقای جنوبی": "پرتوریا",
}

PEOPLE = {
    "ایلان ماسک": "کارآفرین حوزه فناوری و مدیرعامل تسلا و از بنیان‌گذاران اسپیس‌ایکس است.",
    "استیو جابز": "هم‌بنیان‌گذار شرکت اپل و از چهره‌های مهم صنعت فناوری بود.",
    "بیل گیتس": "هم‌بنیان‌گذار شرکت مایکروسافت است.",
    "مارک زاکربرگ": "هم‌بنیان‌گذار فیسبوک و مدیرعامل متا است.",
    "آلبرت انیشتین": "فیزیکدان نظری و مطرح‌کننده نظریه نسبیت است.",
    "استیون هاوکینگ": "فیزیکدان نظری و پژوهشگر کیهان‌شناسی بود.",
    "لیونل مسی": "فوتبالیست آرژانتینی و قهرمان جام جهانی ۲۰۲۲ است.",
    "کریستیانو رونالدو": "فوتبالیست پرتغالی است.",
    "کوروش بزرگ": "بنیان‌گذار شاهنشاهی هخامنشی بود.",
    "فردوسی": "سراینده شاهنامه است.",
    "حافظ": "شاعر بزرگ فارسی و سراینده غزلیات است.",
    "سعدی": "شاعر و نویسنده گلستان و بوستان است.",
    "مولانا": "شاعر و عارف فارسی‌زبان است.",
    "نیکولا تسلا": "مهندس برق و مخترع مشهور بود.",
    "توماس ادیسون": "مخترع و کارآفرین آمریکایی بود.",
    "لئوناردو داوینچی": "هنرمند، مخترع و دانشمند دوره رنسانس بود.",
    "ماری کوری": "دانشمند پیشگام پژوهش‌های پرتوزایی بود.",
    "ابن سینا": "پزشک و فیلسوف ایرانی و نویسنده قانون در طب بود.",
    "نیوتن": "فیزیکدان و ریاضی‌دان انگلیسی بود.",
    "چارلز داروین": "زیست‌شناس و مطرح‌کننده نظریه انتخاب طبیعی بود.",
    "آدا لاولیس": "از پیشگامان تاریخ برنامه‌نویسی بود.",
    "آلن تورینگ": "ریاضی‌دان و از پایه‌گذاران علوم رایانه بود.",
    "نلسون ماندلا": "رهبر مبارزه با آپارتاید و رئیس‌جمهور پیشین آفریقای جنوبی بود.",
    "مارتین لوتر کینگ": "رهبر جنبش حقوق مدنی آمریکا بود.",
    "ابوریحان بیرونی": "دانشمند ایرانی در زمینه‌های ریاضی، نجوم و جغرافیا بود.",
    "خوارزمی": "ریاضی‌دان ایرانی و از چهره‌های مهم تاریخ جبر بود.",
    "زکریای رازی": "پزشک و دانشمند ایرانی بود.",
}

COMPUTERS = {
    "سی پی یو": "پردازنده مرکزی کامپیوتر است و دستورهای برنامه‌ها را پردازش می‌کند.",
    "پردازنده": "بخش اصلی پردازش دستورها و محاسبات در رایانه است.",
    "رم": "حافظه موقت سریع برای اجرای برنامه‌هاست.",
    "اس اس دی": "حافظه ذخیره‌سازی مبتنی بر تراشه است.",
    "هارد": "وسیله ذخیره‌سازی اطلاعات در رایانه است.",
    "مادربرد": "برد اصلی اتصال قطعات کامپیوتر است.",
    "کارت گرافیک": "برای پردازش تصاویر و محاسبات گرافیکی استفاده می‌شود.",
    "پایتون": "زبان برنامه‌نویسی سطح بالا و چندمنظوره است.",
    "جاوا اسکریپت": "زبان برنامه‌نویسی پرکاربرد در توسعه وب است.",
    "اچ تی ام ال": "برای ساختار صفحات وب استفاده می‌شود.",
    "سی اس اس": "برای طراحی ظاهر صفحات وب استفاده می‌شود.",
    "لینوکس": "خانواده‌ای از سیستم‌عامل‌های مبتنی بر هسته لینوکس است.",
    "گیت": "سیستم مدیریت نسخه کد است.",
    "الگوریتم": "مجموعه‌ای از مراحل برای حل یک مسئله است.",
    "دیباگ": "فرایند پیدا کردن و رفع خطاهای نرم‌افزار است.",
    "بک اند": "بخش منطقی و سمت سرور نرم‌افزار است.",
    "فرانت اند": "بخش ظاهری نرم‌افزار است.",
    "پایگاه داده": "سامانه‌ای برای ذخیره و مدیریت ساختاریافته اطلاعات است.",
    "هوش مصنوعی": "شاخه‌ای از علوم رایانه برای ساخت سیستم‌های دارای توانایی‌های هوشمند است.",
    "شبکه": "مجموعه‌ای از دستگاه‌های متصل برای تبادل اطلاعات است.",
    "اینترنت": "شبکه جهانی ارتباطی میان دستگاه‌ها و شبکه‌هاست.",
}

APPLIANCES = {
    "یخچال": "یخچال با چرخه تبرید مواد غذایی را خنک نگه می‌دارد. قطعات مهم آن کمپرسور، کندانسور، اواپراتور، فن، حسگر و برد کنترل هستند.",
    "فریزر": "فریزر برای نگهداری مواد غذایی در دمای پایین استفاده می‌شود و از اجزای چرخه تبرید بهره می‌برد.",
    "ماشین لباسشویی": "لباسشویی با آب، شوینده و چرخش دیگ لباس‌ها را تمیز می‌کند. قطعات آن شامل دیگ، موتور، پمپ تخلیه، شیر ورودی، المنت و برد است.",
    "ماشین ظرفشویی": "با پاشش آب و شوینده ظروف را می‌شوید. پمپ گردش، پمپ تخلیه، فیلتر، بازوهای آب‌پاش و برد از اجزای آن هستند.",
    "مایکروویو": "برای گرم کردن غذا از امواج الکترومغناطیسی استفاده می‌کند. تعمیر بخش داخلی آن باید به متخصص سپرده شود.",
    "جاروبرقی": "با ایجاد جریان هوا گردوغبار را جمع‌آوری می‌کند. موتور، فیلتر، مخزن، شلنگ و برس اجزای اصلی آن هستند.",
    "کولر گازی": "با چرخه تبرید گرما را از فضای داخل به بیرون منتقل می‌کند. کمپرسور، کندانسور، اواپراتور، فن و برد از قطعات آن هستند.",
    "آبگرمکن": "برای گرم کردن آب استفاده می‌شود. قطعات آن به مدل دستگاه بستگی دارد.",
    "اتو": "با گرما و گاهی بخار چروک پارچه را کاهش می‌دهد.",
    "تلویزیون": "تصویر و صدا را با نمایشگر، برد اصلی، منبع تغذیه و بلندگو ارائه می‌کند.",
    "پنکه": "با چرخش پره‌ها جریان هوا ایجاد می‌کند.",
    "پکیج": "برای تأمین آب گرم مصرفی و گرمایش ساختمان استفاده می‌شود. مبدل حرارتی، پمپ، حسگرها و برد از اجزای مهم آن هستند.",
    "قهوه ساز": "با عبور آب گرم از قهوه، نوشیدنی تهیه می‌کند.",
    "چرخ گوشت": "با استفاده از موتور، گیربکس و تیغه گوشت را خرد می‌کند.",
    "مخلوط کن": "با چرخش تیغه‌ها مواد غذایی را مخلوط یا خرد می‌کند.",
    "سرخ کن": "برای آماده کردن غذا با گرما استفاده می‌شود.",
    "بخاری": "برای گرم کردن محیط استفاده می‌شود. نوع سوخت و سیستم ایمنی آن به مدل دستگاه بستگی دارد.",
    "سشوار": "با موتور و المنت، جریان هوای گرم تولید می‌کند.",
    "آبمیوه گیری": "با کمک موتور و تیغه یا صافی، آب میوه را جدا می‌کند.",
    "تصفیه آب": "با فیلترهای مختلف برخی ناخالصی‌های آب را کاهش می‌دهد.",
}

PSYCHOLOGY = {
    "روانشناسی": "روان‌شناسی علم مطالعه رفتار و فرایندهای ذهنی انسان است.",
    "حافظه": "حافظه توانایی دریافت، نگهداری و بازیابی اطلاعات است.",
    "یادگیری": "یادگیری فرایندی است که از طریق تجربه، تمرین یا مطالعه باعث تغییر دانش و مهارت می‌شود.",
    "تمرکز": "تمرکز یعنی هدایت توجه به یک موضوع و کاهش توجه به عوامل مزاحم.",
    "استرس": "استرس واکنش ذهن و بدن به فشارها و چالش‌هاست.",
    "اضطراب": "اضطراب احساس نگرانی درباره موقعیت‌های احتمالی است. اگر مداوم و مختل‌کننده باشد، کمک متخصص می‌تواند مفید باشد.",
    "هوش هیجانی": "توانایی شناخت و مدیریت احساسات خود و درک احساسات دیگران است.",
    "اعتماد به نفس": "باوری است که فرد درباره توانایی خود برای روبه‌رو شدن با موقعیت‌ها دارد.",
    "زبان بدن": "به نشانه‌های غیرکلامی مانند حالت بدن، حرکت دست‌ها و حالات چهره گفته می‌شود.",
    "سوگیری شناختی": "الگوهای ذهنی هستند که ممکن است باعث قضاوت یا تصمیم‌گیری نادقیق شوند.",
    "انگیزه": "نیرویی است که رفتار فرد را به سمت یک هدف هدایت می‌کند.",
    "شخصیت": "مجموعه‌ای از الگوهای نسبتاً پایدار در تفکر، احساس و رفتار فرد است.",
    "خلاقیت": "توانایی تولید ایده‌ها یا راه‌حل‌های تازه و مفید است.",
    "همدلی": "توانایی درک احساسات و دیدگاه دیگران است.",
    "عادت": "رفتاری است که با تکرار در موقعیت‌های مشخص به‌تدریج خودکار می‌شود.",
    "تصمیم گیری": "فرایند بررسی گزینه‌ها و انتخاب یک راه بر اساس اطلاعات و هدف‌هاست.",
}

POLITICS = {
    "سیاست": "سیاست به فرایند تصمیم‌گیری جمعی، اداره جامعه و تعیین قوانین و سیاست‌های عمومی مربوط است.",
    "دموکراسی": "نظامی است که در آن مردم از طریق سازوکارهایی مانند انتخابات در انتخاب مسئولان و تصمیم‌گیری عمومی مشارکت می‌کنند.",
    "جمهوری": "نوعی نظام سیاسی است که در آن مقام ریاست کشور موروثی نیست.",
    "قانون اساسی": "سند بنیادین یک کشور است که ساختار حکومت، اختیارات نهادها و حقوق اساسی شهروندان را مشخص می‌کند.",
    "پارلمان": "نهاد قانون‌گذاری است که درباره قوانین و موضوعات عمومی تصمیم‌گیری می‌کند.",
    "انتخابات": "فرایندی برای انتخاب نمایندگان یا مسئولان از طریق رأی‌گیری است.",
    "تفکیک قوا": "تقسیم وظایف حکومت میان قوه مقننه، مجریه و قضائیه است.",
    "حقوق شهروندی": "مجموعه حقوق و آزادی‌هایی است که افراد بر اساس قوانین از آن برخوردارند.",
    "اقتصاد سیاسی": "به بررسی ارتباط میان قدرت سیاسی، نهادهای حکومتی و فعالیت اقتصادی می‌پردازد.",
    "ایدئولوژی": "مجموعه‌ای از باورها و ارزش‌هاست که بر نگاه افراد به جامعه و حکومت تأثیر می‌گذارد.",
    "لیبرالیسم": "خانواده‌ای از دیدگاه‌های سیاسی است که بر آزادی‌های فردی و حقوق شهروندی تأکید دارد.",
    "سوسیالیسم": "خانواده‌ای از دیدگاه‌های اقتصادی و سیاسی است که بر مالکیت اجتماعی یا عمومی تأکید می‌کند.",
    "محافظه کاری": "دیدگاهی سیاسی که معمولاً بر حفظ نهادها و سنت‌ها و تغییر تدریجی تأکید دارد.",
}

SCHOOL = {
    "ریاضی": "ریاضی به بررسی عددها، الگوها، اندازه‌ها، ساختارها و روابط می‌پردازد.",
    "معادله": "معادله یک تساوی ریاضی است که معمولاً شامل یک یا چند مجهول می‌شود.",
    "عدد اول": "عدد طبیعی بزرگ‌تر از یک است که فقط دو مقسوم‌علیه مثبت دارد: یک و خودش.",
    "غربال": "روش غربال اراتستن برای پیدا کردن اعداد اول در یک بازه استفاده می‌شود.",
    "فیزیک": "علم بررسی ماده، انرژی، حرکت و برهم‌کنش‌های طبیعی است.",
    "شیمی": "علم مطالعه مواد، ساختار، ویژگی‌ها و تغییرات آن‌هاست.",
    "زیست شناسی": "علم مطالعه موجودات زنده و فرایندهای زیستی است.",
    "اتم": "کوچک‌ترین واحد یک عنصر است که ویژگی‌های شیمیایی آن را حفظ می‌کند.",
    "سلول": "واحد بنیادی ساختار و عملکرد موجودات زنده است.",
    "نیرو": "در فیزیک، نیرو می‌تواند حرکت یا شکل جسم را تغییر دهد.",
    "انرژی": "توانایی انجام کار یا ایجاد تغییر است.",
    "فتوسنتز": "فرایندی که طی آن گیاهان با استفاده از نور، آب و دی‌اکسید کربن مواد غذایی تولید می‌کنند.",
    "دستور زبان": "مجموعه قواعدی است که ساختار و کاربرد زبان را توضیح می‌دهد.",
    "تاریخ": "مطالعه رویدادها و تحولات گذشته انسان‌ها و جوامع است.",
    "جغرافیا": "علم مطالعه زمین، مکان‌ها و ارتباط انسان با محیط است.",
    "مثلث": "شکلی هندسی با سه ضلع و سه زاویه است.",
    "محیط": "مجموع طول ضلع‌های یک شکل هندسی است.",
    "مساحت": "اندازه سطحی است که یک شکل دوبعدی اشغال می‌کند.",
}

DATABASES = [
    PEOPLE,
    COMPUTERS,
    APPLIANCES,
    PSYCHOLOGY,
    POLITICS,
    SCHOOL,
]


# 8. STORAGE
def load_data():

    default = {
        "learned": [],
        "notes": [],
        "history": [],
        "preferences": {
            "style": "friendly"
        }
    }

    try:
        if os.path.isfile(DATA_FILE):
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)

            if isinstance(data, dict):
                for key, value in default.items():
                    data.setdefault(key, value)
                return data

    except Exception as error:
        print("Load error:", error)

    return default


def save_data(data):

    temp = DATA_FILE + ".tmp"

    try:
        with open(temp, "w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=2
            )

        os.replace(temp, DATA_FILE)
        return True

    except Exception as error:
        print("Save error:", error)
        return False


# 9. SAFE CALCULATOR
class Calculator:

    OPS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
        ast.FloorDiv: operator.floordiv,
    }

    @classmethod
    def evaluate(cls, node):

        if isinstance(node, ast.Constant):
            if type(node.value) not in (int, float):
                raise ValueError()
            return node.value

        if isinstance(node, ast.UnaryOp):
            return cls.OPS[type(node.op)](
                cls.evaluate(node.operand)
            )

        if isinstance(node, ast.BinOp):

            left = cls.evaluate(node.left)
            right = cls.evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError()

            result = cls.OPS[type(node.op)](left, right)

            if abs(result) > 10**15:
                raise ValueError()

            return result

        raise ValueError()

    @classmethod
    def calculate(cls, text):

        text = text.translate(
            str.maketrans(
                "۰۱۲۳۴۵۶۷۸۹",
                "0123456789"
            )
        )

        text = text.replace("×", "*")
        text = text.replace("÷", "/")
        text = text.replace("−", "-")
        text = text.replace("^", "**")

        if not re.fullmatch(r"[0-9+\-*/().%\s*]+", text):
            return None

        try:
            tree = ast.parse(text, mode="eval")
            return cls.evaluate(tree.body)
        except Exception:
            return None


# 10. CONVERSATION ENGINE
class NexusBrain:

    def __init__(self):

        self.data = load_data()
        self.training_mode = False

        self.style = self.data["preferences"].get(
            "style", "friendly"
        )

    def detect_style(self, message):

        q = normalize(message)

        informal = [
            "چیه", "چطوری", "میشه", "بگو",
            "خب", "دمت گرم", "مرسی", "واسه",
            "یه", "خوبه", "میخوام"
        ]

        formal = [
            "لطفاً", "خواهشمندم", "می فرمایید",
            "توضیح دهید", "ممکن است"
        ]

        if any(x in q for x in informal):
            return "friendly"

        if any(x in q for x in formal):
            return "formal"

        return self.style

    def split_requests(self, message):

        # Separate multiple questions and commands.
        text = message.replace("؟", "?")
        parts = re.split(r"[\n?!؛;،]+", text)

        markers = (
            "سلام|درود|خوبی|چطوری|چه خبر|"
            "پایتخت|تاریخ|ساعت|معرفی|درباره|"
            "چند|حساب|بگو|اسم|نام|کیه|چیه|"
            "چیست|چطوره|ریاضی|روانشناسی|"
            "سیاست|یخچال|لباسشویی|"
            "ماشین ظرفشویی|کامپیوتر"
        )

        results = []

        for part in parts:

            part = part.strip()

            if not part:
                continue

            chunks = re.split(
                r"\s+(?:و\s+)?(?=(" + markers + r")\b)",
                part
            )

            for chunk in chunks:
                chunk = chunk.strip()

                if chunk and chunk != "و":
                    results.append(chunk)

        return results

    def dictionary_search(self, message, dictionary):

        q = normalize(message)

        # Longest matching name has priority.
        names = sorted(
            dictionary.keys(),
            key=lambda item: len(normalize(item)),
            reverse=True
        )

        for name in names:

            key = normalize(name)

            if key in q:
                return f"{name}:\n{dictionary[name]}"

        return None

    def search_learned(self, message):

        q = normalize(message)

        stop = {
            "چی", "چیه", "چیست", "است", "هست",
            "را", "از", "به", "در", "و", "که",
            "یک", "برای", "درباره", "بگو",
            "لطفا", "میشه", "یعنی"
        }

        words = set(q.split()) - stop

        if not words:
            return None

        best = None
        best_score = 0

        for item in self.data["learned"]:

            if isinstance(item, dict):
                content = item.get("text", "")
            else:
                content = str(item)

            known = set(normalize(content).split()) - stop

            if not known:
                continue

            score = len(words & known) / len(words)

            if score > best_score:
                best = content
                best_score = score

        if best and best_score >= 0.45:
            return "طبق مطالب قبلی:\n" + best

        return None

    def calculator_answer(self, message):

        text = message.translate(
            str.maketrans(
                "۰۱۲۳۴۵۶۷۸۹",
                "0123456789"
            )
        )

        text = text.replace("×", "*").replace("÷", "/")

        matches = re.findall(
            r"(?<![\w.])\d+(?:\.\d+)?"
            r"(?:\s*[-+*/%^]\s*\d+(?:\.\d+)?)+",
            text
        )

        for expression in matches:

            result = Calculator.calculate(expression)

            if result is not None:
                return f"نتیجه محاسبه: {result}"

        return None

    def answer_one(self, message):

        q = normalize(message)

        if not q:
            return None

        # SOCIAL CONVERSATION
        greeting = any(x in q for x in [
            "سلام", "درود", "صبح بخیر",
            "عصر بخیر", "شب بخیر"
        ])

        asking_wellbeing = any(x in q for x in [
            "خوبی", "چطوری", "حالت چطوره",
            "چه خبر"
        ])

        if greeting and asking_wellbeing:
            return (
                "سلام! خوش اومدی. ممنون، آماده‌ام "
                "با هم صحبت کنیم. تو چطوری؟"
            )

        if greeting:
            return "سلام! خوش اومدی. چه خبر؟"

        if asking_wellbeing:
            return "ممنون، آماده‌ام باهات صحبت کنم. تو چطوری؟"

        if any(x in q for x in [
            "مرسی", "ممنون", "متشکرم"
        ]):
            return "خواهش می‌کنم!"

        if "خداحافظ" in q:
            return "خداحافظ! امیدوارم روز خوبی داشته باشی."

        # TIME AND DATE
        if any(x in q for x in [
            "تاریخ", "ساعت", "امروز"
        ]):

            now = datetime.datetime.now()

            jalali = "برای تاریخ شمسی، کتابخانه jdatetime لازم است."

            try:
                import jdatetime

                j = jdatetime.date.fromgregorian(
                    date=now.date()
                )

                jalali = (
                    f"{j.year}/{j.month:02d}/{j.day:02d}"
                )

            except ImportError:
                pass

            return (
                f"تاریخ شمسی: {jalali}\n"
                f"تاریخ میلادی: {now:%Y-%m-%d}\n"
                f"ساعت: {now:%H:%M:%S}"
            )

        # NOTES
        if q.startswith("یادداشت "):

            note = message.split(" ", 1)[1].strip()

            self.data["notes"].append(note)
            save_data(self.data)

            return "یادداشتت ذخیره شد."

        if q in ["یادداشت ها", "یادداشت های من"]:

            if not self.data["notes"]:
                return "هنوز یادداشتی ذخیره نکرده‌ای."

            return "\n".join(
                f"{i+1}. {item}"
                for i, item in enumerate(self.data["notes"])
            )

        # CAPITALS
        if "پایتخت" in q:

            for country, capital in CAPITALS.items():

                if normalize(country) in q:
                    return f"پایتخت {country}، {capital} است."

            return "نام کشور را متوجه نشدم. نام کشور را واضح‌تر بنویس."

        for country, capital in CAPITALS.items():

            if q == normalize(country):
                return f"پایتخت {country}، {capital} است."

        # CALCULATOR
        calculation = self.calculator_answer(message)

        if calculation:
            return calculation

        # DATABASE SEARCH
        for database in DATABASES:

            result = self.dictionary_search(
                message,
                database
            )

            if result:
                return result

        # LEARNED KNOWLEDGE
        learned = self.search_learned(message)

        if learned:
            return learned

        # CONVERSATION FALLBACK
        if any(x in q for x in [
            "نظرت چیه", "فکر میکنی", "به نظرت"
        ]):
            return (
                "برای اینکه پاسخ دقیق‌تری بدم، "
                "کمی بیشتر درباره موضوع توضیح بده."
            )

        return (
            "موضوع رو گرفتم، اما اطلاعات کافی درباره‌اش ندارم. "
            "می‌تونی کمی بیشتر توضیح بدی؟"
        )

    def answer(self, message):

        message = message.strip()

        if not message:
            return ""

        # PRIVATE LEARNING ACTIVATION
        if message == "13232313":

            self.training_mode = not self.training_mode

            if self.training_mode:
                return "آماده‌ام. مطالب آموزشی را یکی‌یکی بفرست."

            return "به گفتگوی معمولی برگشتیم."

        # LEARNING
        if self.training_mode:

            if normalize(message) in [
                "پایان", "تمام", "خروج"
            ]:

                self.training_mode = False
                return "آموزش تمام شد. ادامه بدهیم!"

            self.data["learned"].append({
                "text": message,
                "time": datetime.datetime.now().isoformat()
            })

            self.data["learned"] = self.data["learned"][-1500:]

            if save_data(self.data):
                return "متوجه شدم. این مطلب ذخیره شد. ادامه بده."

            return "ذخیره اطلاعات انجام نشد. فضای گوشی را بررسی کن."

        # STYLE ADAPTATION
        self.style = self.detect_style(message)

        self.data["preferences"]["style"] = self.style

        # MULTI-QUESTION PROCESSING
        parts = self.split_requests(message)

        answers = []

        for part in parts:

            result = self.answer_one(part)

            if result and result not in answers:
                answers.append(result)

        if not answers:
            answers = ["متوجه درخواستت نشدم."]

        response = "\n\n".join(answers)

        # SAVE HISTORY
        self.data["history"].append({
            "time": datetime.datetime.now().isoformat(),
            "user": message,
            "assistant": response,
            "style": self.style
        })

        self.data["history"] = self.data["history"][-150:]

        save_data(self.data)

        return response


# 11. UI
KV = r'''
<MainButton@Button>:
    font_name: app.font_name
    font_size: '14sp'
    color: 1,1,1,1
    background_normal: ''
    background_color: 0,0,0,0
    canvas.before:
        Color:
            rgba: (0.12,0.43,0.78,1) if self.state == 'normal' else (0.08,0.30,0.58,1)
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(14)]

<SplashScreen>:
    BoxLayout:
        orientation: 'vertical'
        padding: dp(25)

        canvas.before:
            Color:
                rgba: 0.055,0.075,0.11,1
            Rectangle:
                pos: self.pos
                size: self.size

        Widget:

        Label:
            id: logo
            text: 'NEXUS 5.0'
            font_name: 'Roboto'
            font_size: '36sp'
            bold: True
            color: 0.2,0.65,1,1
            opacity: 0

        Label:
            id: subtitle
            text: app.fa('دستیار هوشمند آفلاین')
            font_name: app.font_name
            font_size: '17sp'
            opacity: 0

        Widget:

<MainScreen>:
    BoxLayout:
        orientation: 'vertical'
        padding: dp(10)
        spacing: dp(8)

        canvas.before:
            Color:
                rgba: (0.07,0.09,0.13,1) if app.dark_mode else (0.94,0.95,0.97,1)
            Rectangle:
                pos: self.pos
                size: self.size

        BoxLayout:
            size_hint_y: None
            height: dp(48)
            spacing: dp(6)

            Label:
                text: 'NEXUS 5.0'
                font_name: 'Roboto'
                font_size: '20sp'
                bold: True
                color: 0.2,0.65,1,1

            MainButton:
                text: app.fa('تم')
                size_hint_x: None
                width: dp(60)
                on_release: app.toggle_theme()

            MainButton:
                text: app.fa('راهنما')
                size_hint_x: None
                width: dp(75)
                on_release: root.show_help()

        ScrollView:
            id: scroll
            do_scroll_x: False
            bar_width: dp(4)
            scroll_type: ['bars', 'content']

            BoxLayout:
                id: messages
                orientation: 'vertical'
                size_hint_y: None
                height: self.minimum_height
                spacing: dp(10)
                padding: dp(4)

        BoxLayout:
            size_hint_y: None
            height: dp(57)
            spacing: dp(7)

            TextInput:
                id: message_input
                multiline: False
                hint_text: app.fa('پیام خود را بنویسید...')
                font_name: app.font_name
                font_size: '15sp'
                background_color: (0.16,0.19,0.24,1) if app.dark_mode else (1,1,1,1)
                foreground_color: (1,1,1,1) if app.dark_mode else (0.05,0.05,0.05,1)
                cursor_color: 0.2,0.7,1,1
                padding: [dp(10), dp(12)]
                on_text_validate: root.send_message()

            MainButton:
                text: app.fa('ارسال')
                size_hint_x: None
                width: dp(78)
                on_release: root.send_message()
'''

Builder.load_string(KV)


# 12. SCREENS
class SplashScreen(Screen):

    def on_enter(self, *args):

        self.ids.logo.opacity = 0
        self.ids.subtitle.opacity = 0

        Animation(
            opacity=1,
            duration=0.8,
            transition="out_quad"
        ).start(self.ids.logo)

        Clock.schedule_once(
            lambda dt: Animation(
                opacity=1,
                duration=0.7
            ).start(self.ids.subtitle),
            0.35
        )

        Clock.schedule_once(
            self.open_main,
            1.5
        )

    def open_main(self, dt):

        if self.manager:
            self.manager.transition.duration = 0.5
            self.manager.current = "main"


class MainScreen(Screen):

    welcomed = False

    def on_enter(self, *args):

        if not self.welcomed:

            self.welcomed = True

            Clock.schedule_once(
                lambda dt: self.add_message(
                    "دستیار",
                    "سلام! خوش اومدی. امروز درباره چی صحبت کنیم؟"
                ),
                0.2
            )

    def show_help(self):

        self.add_message(
            "دستیار",
            "می‌توانیم درباره این موضوعات صحبت کنیم:\n"
            "• درس و آموزش\n"
            "• روان‌شناسی\n"
            "• سیاست و جامعه\n"
            "• شخصیت‌های مشهور\n"
            "• لوازم خانگی\n"
            "• کامپیوتر و فناوری\n"
            "• کشورها و پایتخت‌ها\n"
            "• محاسبات ریاضی\n"
            "• یادداشت‌ها"
        )

    def send_message(self):

        message = self.ids.message_input.text.strip()

        if not message:
            return

        self.ids.message_input.text = ""

        self.add_message("شما", message)

        try:
            response = App.get_running_app().brain.answer(message)
        except Exception as error:
            print("Brain error:", error)
            response = "در پردازش پیام مشکلی رخ داد."

        self.add_message("دستیار", response)

    def add_message(self, title, content):

        app = App.get_running_app()

        card = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            padding=dp(12),
            spacing=dp(6)
        )

        bg = (
            (0.13,0.17,0.23,1)
            if app.dark_mode
            else (1,1,1,1)
        )

        with card.canvas.before:
            Color(*bg)
            rectangle = RoundedRectangle(
                pos=card.pos,
                size=card.size,
                radius=[dp(15)]
            )

        card.bind(
            pos=lambda obj, value:
            setattr(rectangle, "pos", value)
        )

        card.bind(
            size=lambda obj, value:
            setattr(rectangle, "size", value)
        )

        title_label = Label(
            text=fa(title),
            font_name=app.font_name,
            font_size="14sp",
            bold=True,
            color=(0.25,0.68,1,1),
            size_hint_y=None,
            height=dp(27),
            halign="right",
            valign="middle"
        )

        title_label.bind(
            width=lambda obj, width:
            setattr(obj, "text_size", (width, None))
        )

        body = Label(
            text=fa(content),
            font_name=app.font_name,
            font_size="14sp",
            color=(
                (1,1,1,1)
                if app.dark_mode
                else (0.08,0.08,0.08,1)
            ),
            size_hint_y=None,
            halign="right",
            valign="top"
        )

        body.bind(
            width=lambda obj, width:
            setattr(obj, "text_size", (width, None))
        )

        body.bind(
            texture_size=lambda obj, size:
            setattr(obj, "height", size[1] + dp(8))
        )

        card.add_widget(title_label)
        card.add_widget(body)

        def update_card(*args):

            card.height = (
                title_label.height +
                body.height +
                dp(35)
            )

        body.bind(height=update_card)

        Clock.schedule_once(update_card, 0.1)

        self.ids.messages.add_widget(card)

        Clock.schedule_once(
            lambda dt: setattr(
                self.ids.scroll,
                "scroll_y",
                0
            ),
            0.2
        )


# 13. APPLICATION
class NexusApp(App):

    dark_mode = BooleanProperty(True)
    font_name = StringProperty(FONT_NAME)

    def __init__(self, **kwargs):

        super().__init__(**kwargs)
        self.brain = NexusBrain()

    def fa(self, value):
        return fa(value)

    def build(self):

        self.title = "NEXUS 5.0"

        Window.softinput_mode = "resize"

        manager = ScreenManager()

        manager.add_widget(
            SplashScreen(name="splash")
        )

        manager.add_widget(
            MainScreen(name="main")
        )

        manager.transition.duration = 0.5
        manager.current = "splash"

        return manager

    def toggle_theme(self):

        self.dark_mode = not self.dark_mode

    def on_start(self):

        print("NEXUS 5.0 STARTED")
        print("Persian font:", FONT_FOUND)
        print("RTL libraries:", RTL_AVAILABLE)
        print("Database:", DATA_FILE)


if __name__ == "__main__":
    NexusApp().run()
