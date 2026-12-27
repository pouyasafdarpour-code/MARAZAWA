# V8 — Profile Stage

بازطراحی فوتیج مرجع به صحنهٔ پیج مارازاوا: خروج شخص از آواتار، سکوی خروجی‌ها، نورهای گرم و دعوت به شروع. این اجرا از حرکت واقعیِ فوتیج ارسالی استفاده می‌کند؛ فیلم‌برداری تازه یا اجرای بازیگر اختصاصی مارازاوا نیست.

## ورودی‌های محلی

این فایل‌ها در مخزن قرار نمی‌گیرند. در `assets/` پروژهٔ محلی قرار دهید:

- `reference-visual.mp4`: ویدیوی مرجع ارسالی، بدون صدا، ۷۲۰×۱۲۸۰ و ۲۴ فریم.
- `original.wav`: فایل نریشن 03.wav که کاربر ارائه کرده است.
- `music-edited.wav`: موسیقی اصیل پروژهٔ V7؛ موسیقی داخل رفرنس استفاده نمی‌شود.
- `logo-original.jpg`، `gsap.min.js`، `Vazirmatn-Black.woff2` و مجوز فونت.

این تدوین یک تیزر کوتاه از جملات کامل نریشن است؛ متن کامل وویس در ۱۵ ثانیه فشرده نشده است. محدوده‌های انتخابی و نگاشت زیرنویس در خروجی `audio-edit.json` ثبت می‌شوند.

## محیط

Python 3.12، Chrome، FFmpeg/ffprobe و HyperFrames 0.9.104 با وابستگی Puppeteer نصب‌شده لازم‌اند. فایل `requirements.txt` محیط محلی inference را ثابت می‌کند. کتابخانه‌های میزبان و ابزارها مجوزهای خودشان را دارند.

متغیرهای محیطی:

```powershell
$env:FFMPEG_BIN = 'PATH_TO_FFMPEG_BIN_DIRECTORY'
$env:FFMPEG_PATH = Join-Path $env:FFMPEG_BIN 'ffmpeg.exe'
$env:HYPERFRAMES_BROWSER_PATH = 'PATH_TO_CHROME_EXE'
$env:HYPERFRAMES_PACKAGE = Join-Path (npm root -g) 'hyperframes/package.json'
```

## مدل

PPHumanSeg از OpenCV Zoo با مجوز Apache-2.0، از [مسیر رسمی مدل](https://github.com/opencv/opencv_zoo/tree/main/models/human_segmentation_pphumanseg).

فایل را به نام `.models/pphumanseg.onnx` نگه دارید. SHA-256 مورد استفاده:

```text
552d8a984054e59b5d773d24b9b12022b22046ceb2bbc4c9aaeaceb36a9ddf24
```

مدل، محیط مجازی و دانلودها وارد گیت نمی‌شوند. نصب کامل rembg برای این اجرای سبک لازم نیست؛ مسیر نهایی مستقیماً از ONNX Runtime استفاده می‌کند.

## ساخت

پس از آماده‌کردن محیط و ورودی‌ها:

```powershell
python prepare_reference.py
python prepare_audio.py
python build_stage.py
python matte_pphuman.py --test
python matte_pphuman.py
node render_stage.cjs
python compose.py
```

اول فریم‌های آزمایشی را بازبینی کنید. مدل سبک ممکن است نزدیک مو، انگشت و حرکت سریع به اصلاح ماسک نیاز داشته باشد. خروجی تصویر در `renders/` و گزارش واقعی در `DELIVERY-QC.json` ایجاد می‌شود.

رندر محلی صحنه با وابستگی مرورگر نصب‌شدهٔ HyperFrames انجام می‌شود. در این اجرا، مسیر مستقیم مرورگر پس از متوقف‌شدن capture در CLI استفاده شد. کنترل نهایی، فایل encode‌شده را کامل decode می‌کند و فرمت و بلندی صدا را بررسی می‌کند.
