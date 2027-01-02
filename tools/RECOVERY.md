# أدوات نشر «الشارع عارف» — نسخة استعادة

آخر تحديث: الأحد 6 ديسمبر 2026، 3:57 م (توقيت القاهرة)

## الغرض
البيئة اللي بشتغل فيها بتتصفّر من غير إنذار، وبتضيع الملفات المحلية (/tmp والاسكربتات).
الملفات دي هي الأدوات اللي بنيت بها الموقع، محفوظة في مكان خاص (مش المستودع العام) عشان
أقدر أرجّعها في دقايق بعد أي تصفير.

## مكان النسخة الرسمي (قرار محمود، 6 ديسمبر 2026)
النسخة الرسمية = **مسودة في جيميل mahkjdjx@gmail.com**، مش مبعوتة ولا هتتبعت.
- العنوان: نسخة احتياطية — أدوات نشر «الشارع عارف» (الأحد 6 ديسمبر 2026)
- draft id: r6071370385794443987
- المرفق: share3aref-tools-YYYYMMDD.zip

مفيش استخدام لجوجل درايف في الحفظ.

**قاعدة إلزامية:** أي تعديل على أي أداة من الأدوات → حدّث RECOVERY.md (والبصمات تحت)،
أعد ضغط النسخة، وحدّث مرفق المسودة (`tools gmail update-draft`) في نفس اليوم. النسخة
القديمة على المسودة تعتبر بايظة لو مش محدّثة.

### الاستعادة من المسودة
1. `tools gmail list-drafts --json` — هات المسودة بالعنوان/id.
2. `tools gmail get-draft --draft-id <id> --json` — خد `message_id` و`part_id` بتاع المرفق.
3. `tools gmail download-attachment --message-id <mid> --part-id <pid>` — بينزّل الـzip في /downloads.
4. فك الضغط وانسخ الأدوات:
   ```
   unzip -o /downloads/share3aref-tools-YYYYMMDD.zip -d /tmp/restore
   mkdir -p /home/sandbox/site/tools && cp /tmp/restore/share3aref-tools/*.py /home/sandbox/site/tools/
   ```
5. طابق البصمات تحت، وبعدين كمّل خطوات الاستعادة (استنساخ المستودع + التوكن).

## الموقع والمستودع
- الموقع: https://alshare3aref.github.io
- المستودع: alshare3aref/alshare3aref.github.io (عام)
- حساب النشر: alshare3aref

## الملفات في النسخة دي
| ملف | سطور | وظيفته |
|---|---|---|
| archive.py | 53 | يبني tools/stories.json من news/*.html (فهرس دائم لفحص التكرار) |
| dup.py | 70 | فحص التكرار على stories.json |
| publish.py | 203 | ينشر خبر من ملف spec.json (صفحة + الرئيسية + app.js + sitemap + كارت قسم) |
| board.py | 176 | يقرأ ويعدّل كروت المباريات في matches.html و matches_live.json |
| stories.json | — | فهرس 625 خبر منشور (يتعاد بناؤه بـ archive.py، موجود للسرعة) |
| linkcheck.py | 47 | يفحص كل روابط /news في الصفحات الرئيسية وapp.js قبل البوش ويوقف لو فيه رابط ميت |
| RECOVERY.md | — | الملف ده |

بصمات SHA-256 (تحقق بعد الاستعادة):
```
e635b0fe1fbe57c99f5946b9a4a9a0954fbee8cacaa99b3f6bbb4f31be6a713c  archive.py
65994db794f07a1ef48d32c2441df8712cc97c20bf0578b73aa2d39a7cb1b6da  dup.py
80d3ec95787667d51139f7e764526b79679929a21793b22cd5caaf881b6d862d  publish.py
e4e693ed1a158286dc977e62e771753b7daa63aa194073da45bbbb7a53cff71f  board.py
2ee0c1d65f2416e74abbe5bc36283a6b982c26c35428b7a6fe67fd7b6b6d7ef4  linkcheck.py
22ab0674c9c906a68c830aae5f8d86c089a554f83af8c3fcf130b320e40fb768  stories.json
```

## خطوات الاستعادة بعد تصفير البيئة
1. رجّع الأدوات من المسودة (فوق).
2. استنسخ المستودع:
   ```
   git clone https://github.com/alshare3aref/alshare3aref.github.io.git /home/sandbox/site
   ```
3. رجّع التوكن من الـvault — الطريقة المجرَّبة (محمود وافق على الوصول من الـsandbox، «Always allow»،
   الأحد 6 ديسمبر 2026، 3:55 م):
   ```
   tools vault write-file --key password --name "GitHub token - نشر الشارع عارف (fine-grained)" --return-channel whatsapp
   ```
   بيرجّع مسار الملف مباشرة: `/home/sandbox/.vault/github-token-fine-grained-3f82b1/password`
   (صلاحيات 0600). اقرأه جوه الأمر اللي محتاجه، مثال:
   ```
   TOK=$(cat /home/sandbox/.vault/github-token-fine-grained-3f82b1/password)
   ```
   لو المسار اتغيّر بعد تصفير، خد المسار من ناتج الأمر نفسه، ومتطبعش القيمة.
   لو الأمر رجع `sandbox_not_allowed`: بلّغ الأب بالـ`approval_url` زي ما هو، ولو رجع مرفوض تاني
   اعمل توكن جديد على نفس المستودع (أذن بده الأب في 6 ديسمبر 2026).
   **ممنوع** التوكن يتحفظ في أي ملف داخل المستودع أو يتبعت في أي رسالة.
4. تحقق:
   ```
   cd /home/sandbox/site && python3 tools/dup.py "اختبار" --last 3 && python3 tools/board.py check
   ```
   لازم dup.py يطبع أقرب عناوين من غير أخطاء، وboard.py يطبع `check: OK`.
5. الدفع (بعد موافقة النشر بس):
   ```
   git add -A && git commit -m "..." && git push https://x-access-token:$(cat /tmp/pat.txt)@github.com/alshare3aref/alshare3aref.github.io.git HEAD:main
   ```

## أوامر الأدوات
- `python3 tools/archive.py` — يعيد بناء stories.json من الصفحات المنشورة.
- `python3 tools/dup.py "عنوان أو فكرة" --last 40` — أقرب العناوين المنشورة (إلزامي قبل أي نشر).
- `python3 tools/publish.py spec.json` — نشر خبر واحد من spec.
  مفاتيح إلزامية في الـspec: `slug, title, lead, paras, published, source_text, source_url, img, badge, related`.
  مفاتيح اختيارية: `date_text, desc, img_alt, img_caption, img_credit, read_text, crumb_label, crumb_href,
  news_cat, news_js, home, home_section, home_section_tg, cat_page, template, card_src, badge_class`.
  `home_section` تكون `egypt` أو `world`. `related` مصفوفة روابط قصص داخلية.
- `python3 tools/board.py status` — كل كروت المباريات وحالتها.
- `python3 tools/board.py check` — تطابق matches.html مع matches_live.json.
- `python3 tools/board.py set --id ID --status live|final --score "2-1" --min 63 --phase "الشوط الثاني" --asof 2026-12-06T19:30:00+02:00 --note "هدف 30"`
  يعدّل الكارت في الصفحة وفي ملف اللايف اللي بيقرأه live.js كل 30 ثانية.

## إجراء مجلس المباريات (مفيش board.py قديم، ده البديل)
- الكروت في `matches.html` (أقسام: القادمة / النتائج)، والملف اللي بيحدّث نفسه `matches_live.json`.
- النتيجة النهائية تحتاج مصدرين، وممنوع اختراع دقايق أو هدافين.
- بعد أي تعديل: `python3 tools/board.py check` ثم دفع.

## قواعد إلزامية
1. **مفيش نشر من غير موافقة محمود لكل بند/دفعة.** التجهيز والمراجعة مش نشر.
2. ممنوع أي توكن أو مسودة أو قائمة مرشحين غير منشورة في المستودع العام.
3. العناوين على واجهة الموقع بتاريخ مطلق (زي «الأحد 6 ديسمبر»)، مش «غدًا» ولا «اليوم».
   العناوين المنشورة قديمًا متتعدلش.
4. الخبر المنشور ميتنشرش تاني؛ التطور يتدمج أو يتكتب `(تحديث)`.
5. الطقس يستشهد بهيئة الأرصاد الجوية بس، وصفحات الرياضة من غير أسماء مواقع تانية أو صور أشخاص.
6. صور الكروت لازم تكون ملفات موجودة فعلاً ومطابقة لتاريخ الخبر (افحص 404 بعد النشر).
7. فيسبوك موقوف لحد ما محمود يوافق على الكارت.

## تحديث 19 ديسمبر 2026 — سلسلة ما بعد النشر جوه publish.py
- `publish.py` بقى بعد ما يكتب الصفحة والكارت والـapp.js والـsitemap بينادي أوتوماتيك على:
  `tools/archive.py` → `rebuild_sections.py` (شبكات الأقسام في الرئيسية) → `section_pages.py` (صفحات accidents/sports/arts) → `news_index.py` (أرشيف /news.html).
- السبب: صفحات الأقسام (accidents.html / sports.html / arts.html) كانت واقفة عند 6–7 ديسمبر والأرشيف مكنش بيتحدث تلقائيًا.
- `section_pages.py` مكانه `/home/sandbox/share3aref/section_pages.py` (بره المستودع، زي find_page.py وdup_audit.py) وبيريح صفحات الأقسام من `tools/stories.json` مع الحفاظ على علامة `<!--NEW-END-->`.
- لو أي سكربت من السلسلة فشل، publish.py بيطبع `FAIL` واسم السكربت في الآخر — لازم يتشاف قبل الدفع.
- `wx_header.py` بقى بيحدّث كمان ليبل «توقعات <اليوم>» في كارت الطقس (`<a class="wx-card">`)، اللي كان سايبه تاريخ قديم.

## تحديث 19 ديسمبر 2026 (7:10 م) — board.py
- `board.py set` بقى بيصحّح كلاس شارة الحالة على الكارت حسب الحالة: `live` للمباشر، `fin` لـ«انتهت»، `up` لـ«لم تبدأ». قبل كده الشارة كانت بتفضل بكلاس `up` (ذهبي) حتى بعد «انتهت».
- `board.py set` بقى بيحدّث ختم «آخر تحديث» في أعلى صفحة matches.html لو اتمرر له `--updated "السبت 19 ديسمبر 2026، 7:10 م"`. من غيره الختم بيفضل على قيمته القديمة (ده اللي خلاه يبان 12:27 م الساعة 7 م).
- القاعدة العملية: أي `board.py set` لازم ياخد `--updated` بالوقت الحالي، وإلا الختم هيبقى قديم.

## تحديث 20 ديسمبر 2026 (6:17 م) — صفحة قسم الاقتصاد economy.html
- كان فيه عيب: صفحات الاقتصاد كلها الـbreadcrumb بيروح على `/economy.html` والملف مش موجود (404).
- اتعمل `economy.html` بنفس قالب `accidents.html` (نفس الهيدر والناف والفوتر ونفس علامة `<!--NEW-END-->`)، والناف اتضاف فيه لينك «اقتصاد» بعد «فن» في كل صفحات الموقع، والصفحة اتضافت للـsitemap.
- `section_pages.py` اتعدل: `PAGES` فيه دلوقتي `('economy.html', lambda c: c == 'اقتصاد', 'badge badge-blue', 'اقتصاد')` و`FRONT_PAGES` فيه `economy.html` كمان.
- يعني أي نشر جديد بكاتيجوري «اقتصاد» بيتحدث كارتّه في economy.html أوتوماتيك من سلسلة publish.py.

## تحديث 21 ديسمبر 2026 (10:15 م) — توقيت انطلاق المباريات (board_tz.py)
- **العيب**: لفّة لوحة 21 ديسمبر كتبت أوقات المباريات بتوقيت الرياض (UTC+3) على إنها توقيت القاهرة، فكل الكروت طلعت متأخرة ساعة. اتصلح يدويًا النهاردة بطرح ساعة من كروت يوم 21 ديسمبر (والنتائج التاريخية ما اتلمستش).
- **الحل الوقائي**: أداة جديدة `/home/sandbox/share3aref/board_tz.py` — كل مباراة بتتخزن بـISO timestamp وبتوقيتها الأصلية (مثال `2026-12-21T20:00:00+03:00` للسعودي، و`2026-12-21T20:00:00+00:00` للإنجليزي)، والتحويل بيتعمل مرة واحدة لـ`Africa/Cairo` وقت الرسم عبر `hhmm(ts)`.
- `board_tz.py` بيرفض أي وقت من غير offset صريح (`ValueError`)، وفيه `--check <ts> <HH:MM>` للسبوت-تشيك، و`--ar` لصيغة 12 ساعة.
- **قبل أي لفّة جديدة**: سبوت-تشيك واحد سعودي وواحد أوروبي ضد مصدر UTC صريح (ESPN scoreboard)، ثم اللف.
- القالب: `/home/sandbox/share3aref/board-roll-template.py` — كل صف فيه timestamp بتوقيته، والرسم عبر `hhmm(ts)` مش بتنسيق يدوي.
- ممنوع منعًا باتًا كتابة `HH:MM` مجرد في كروت اللوحة؛ الوقت المجرد مالوش منطقة زمنية وده أصل العيب.

## تصحيحات عناوين (بتوجيه main)
- 22 ديسمبر 2026، 6:30 ص — عنوان خبر مياه دمياط اتغيّر من «الزرقا والسرو و5 عزب بدمياط» لـ«الزرقا والسرو و5 مناطق بدمياط» على نفس اللينك، لأن بيان الشركة بيسمّي قرية السلام (مش عزبة) جانب 4 عزب. اتعمل replace في صفحة الخبر + index.html + news.html + app.js + كارت الصفحات ذات الصلة، وأعيد بناء tools/stories.json بـarchive.py. مفيش صفحة جديدة.

## 22 ديسمبر 2026 — تصحيح تواريخ الواجهة (بتوجيه main)
1) **labels نسبية**: كل كروت الموقع كانت مكتوب عليها «اليوم» مهما كان تاريخ الخبر (436 كارت في index.html لوحده) — يعني خبر 28 نوفمبر كان بيقرأ كأنه النهاردة. الحل: سكربت `/home/sandbox/share3aref/datelabels.py` بيحوّل كل `<time data-t="ISO">اليوم</time>` لتاريخ مطلق بالعربي (مثال: «السبت 28 نوفمبر»). **لازم يتشغّل بعد news_index.py في كل دفعة نشر**: `python3 /home/sandbox/share3aref/datelabels.py --site /home/sandbox/site`.
2) **هيدر التاريخ**: 10 صفحات (weather, prayer, markets, crimes, credits, contact, terms, privacy, about, ahly-coach) كان هيدرها واقف على «الأحد 6 ديسمبر 2026» — اتظبط لـ«الثلاثاء 22 ديسمبر 2026». سكربت section_pages.py بيقول "header dates refreshed: 0" فالمفروض يتراجع لاحقًا.
3) **كارت الطقس في الرئيسية**: كان بيوصل لخبر قديم `/news/weather-forecast.html` (7 ديسمبر) — اتحوّل لـ`/weather.html` اللي بيتحدث تلقائيًا.
4) **خبر «مباريات اليوم» 28 نوفمبر**: اتضاف له التاريخ في العنوان «السبت 28 نوفمبر 2026..» في كل الكروت (sports/news/app.js/pages مرتبطة)، واتضاف تحديث في متنه إن الكاف حدد مباراة العودة المغرب الفاسي × بيراميدز السبت 16 يناير 2027 بمكناس.

## 22 ديسمبر 2026 — sitemap.xml: lastmod ثابت (اكتشاف من تقرير وكيل تاني)
- **العيب**: صفحات الموقع الثابتة كانت واخدة lastmod قديم ومش بيتحدث: index.html = 2026-12-06، sports/arts/accidents/crimes/matches/credits = 2026-12-06، news.html/prayer/weather/terms = 2026-12-08، ahly-coach.html = 2026-11-28 — مع إن الصفحات دي بتتعاد كل دفعة نشر. أي حد يقرأ الخريطة يستنتج إن الموقع واقف.
- **الحل**: سكربت `/home/sandbox/share3aref/sitemap_fix.py` بيحدّث lastmod للصفحات الثابتة من تاريخ آخر commit حقيقي لكل ملف (git log -1)، وبيسيب صفحات الأخبار بتاريخ نشرها. **لازم يتشغّل بعد news_index.py في كل دفعة نشر**.
- **ملاحظة**: الأرشيف نفسه (news.html) وصفحات الأخبار مكانوش متأخرين — كانوا محدثين فعلًا؛ المشكلة كانت في ميتاداتا الخريطة بس.

## 28 ديسمبر 2026 — rates_update.py (fix)
- المشكلة: السكربت كان بيقارن h2 == h وبيرمي «مش لاقي صف ذهب/عملة» لما القيمة الجديدة تساوي القديمة (سعر الذهب ثابت)، مع إن الصف موجود.
- الحل: استبدال المقارنة بـ re.subn وفحص عدد المطابقات (n2 == 0) بدل مقارنة النص. مفيش تغيير في السلوك غير كده.
- الملف الأصلي: /home/sandbox/share3aref/rates_update.py (مش جوه tools/)، والنسخة اللي اتشغلت الصبح كانت نسخة مصححة في /tmp.

## 31 ديسمبر 2026 — حاجز تكرار إجباري داخل publish.py (بتوجيه main)
- **المشكلة**: حصل مرتين إن صفحة اتنشرت وبعدين اتشالت لأنها كانت تكرار لصفحة قديمة (آخرها قرار دمج المعهدين الصحيين بالقوات المسلحة، 31 ديسمبر). القاعدة المكتوبة «dup.py الأول» مكانتش كفاية.
- **الحل**: `tools/publish.py` بقى بيستدعي `tools/dup.py` في أول التشغيل (دالة `dup_gate`) على عنوان الخبر + المقدمة ضد `tools/stories.json`، والعتبة 0.5.
  - لو التشابه > 0.5 ومفيش `--override-dup` → يطبع `DUP_GATE REFUSED` ويخرج بكود 2، **ومفيش أي ملف بيتكتب**.
  - `--override-dup "<السبب: تاريخ/مناطق/سبب/عمل مختلف>"` لازم يكون 12 حرف على الأقل، وبيتسجل في `/home/sandbox/share3aref/dup-overrides.log`.
  - `--check-only` بيشغّل الحاجز بس ويخرج من غير كتابة (للتجربة).
- **تغيير مساعد**: `tools/dup.py` فيه دلوقتي `load_stories()` و `score(qtext, stories, top)`، و`main()` بيستخدمهم — نفس مخرجات سطر الأوامر زي الأول.
- **للرجوع**: احذف بلوك `# --- DUP GATE ---` ودالة `dup_gate` واستدعاءها من `main()` في publish.py؛ dup.py هيفضل شغال عادي بالدوال الجديدة.
- **اتجرب**: عنوان مكرر (تشابه 0.77) اترفض من غير override وملف مامتش كتب، ونفس العنوان مع override + `--check-only` عدّى، وسبب قصير (4 حروف) اترفض، وعنوان جديد (0.33) عدّى.

## 31 ديسمبر 2026 — linkcheck.py: حاجز الروابط الميتة قبل البوش (بتوجيه main)
- **المشكلة**: حاجز dup رفض نشر حادث الفيوم (تشابه 0.52)، لكن سكربت الدورة كمّل وبنى التاكر والكاروسيل بالعنوان، فالرئيسية شاورت على صفحة 404 لمدة دقيقة تقريبًا (commit be4b8ab1، اتصلح في 3b31e978).
- **الحل**: `tools/linkcheck.py` بيقرأ index.html وapp.js وmatches.html وnews.html وصفحات الأقسام، ويستخرج كل `/news/<slug>.html`، ويتأكد إن الملف موجود في `news/`. لو فيه رابط ميت: يطبع `LINKCHECK FAILED` + اسم الملف والرابط ويخرج بكود 1 (يعني متكوميتش ومتبعتش).
- **الترتيب الجديد للدورة**: publish.py (والتأكد إن ملف الصفحة موجود) → تاكر → كاروسيل → datelabels → sitemap_fix → news_index → **linkcheck.py** → commit → push → تحقق live 200.
- **للرجوع**: احذف `tools/linkcheck.py` وشيل سطره من الجدول والبصمات.

## 2 يناير 2027 — wx_header.py: إصلاح سنة for_label (باج)
- **المشكلة**: `wx_header.py` كان بيحط سنة 2026 ثابتة في `for_label` وفي الـstamp الافتراضي (`'%s 2026' % a.day`). النتيجة: كارت الطقس في الرئيسية طبع «توقعات السبت 2 يناير 2026» النهاردة، و`weather.json` بقى فيه for_label بسنة غلط.
- **الحل**: السنة بقت بتتحسب من تاريخ اليوم بتوقيت القاهرة (`datetime.now(+02:00).year`) في الاتنين (for_label + الـstamp الافتراضي)، و`import datetime` اتضاف. لو `--for-label` أو `--stamp` اتبعتوا صريح، بيتستخدموا زي الأول.
- **الملف الأصلي**: /home/sandbox/share3aref/wx_header.py (مش جوه tools/). نسخة ما قبل التعديل: /tmp/wx_header.bak.py (مؤقت).
- **اتجرب**: تشغيل من غير `--for-label` طلع «السبت 2 يناير 2027» صح في weather.json وفي كارت الرئيسية.
- **للرجوع**: رجّع السطرين لـ`'%s 2026'` وشيل `datetime` من الاستيراد.
