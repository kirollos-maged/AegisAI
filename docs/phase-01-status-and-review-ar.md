<h1 dir="rtl">AegisAI — ملخص الخطة واختبار كارم للمرحلة الأولى</h1>

<p dir="rtl"><strong>المالك:</strong> كيرو — <strong>المراجع:</strong> كارم — <strong>الحالة:</strong> قيد التحقق، وليست مقبولة نهائيًا بعد.</p>

<h2 dir="rtl">١. ملخص الخطة في ملف PDF</h2>

<p dir="rtl">الخطة تمتد ٦٠ يومًا، وتتكون من ١٤ مرحلة بمسؤول ومراجع لكل مرحلة. يتناوب كيرو وكارم على التنفيذ والمراجعة، ويعمل الاثنان عبر مجالات المشروع المختلفة. كل مرحلة تحتاج تشغيلًا ومراجعة فعلية، وPull Request مدموجًا، وTag، وملف تسليم في <code>docs/handoff/</code>. تجارب الكشف والاستجابة يجب أن تبقى داخل مختبر ويندوز معزول وله Snapshot نظيف. بعد المرحلة ١٠ يبدأ تجميد الميزات، فلا تضاف ميزات جديدة إلا إذا اكتمل المسار وبقي وقت.</p>

<ul dir="rtl">
  <li>المرحلة ١ — الأيام ١–٤: المختبر وSysmon والـCollector — كيرو ينفذ، كارم يراجع.</li>
  <li>المرحلتان ٢–٣ — الأيام ٤–١٣: Backend وقاعدة البيانات وNormalization، ثم تكامل Sprint 1 — كارم ينفذ، كيرو يراجع. محطة اليوم ١٣: حدث ويندوز حقيقي محفوظ في قاعدة البيانات ومتاح عبر API.</li>
  <li>المرحلتان ٤–٥ — الأيام ١٣–٢٤: محرك الكشف وربط التنبيهات بالحوادث، ثم MITRE ATT&amp;CK وتحسين القواعد — كيرو ينفذ، كارم يراجع. محطة اليوم ٢٤: Incident مع ATT&amp;CK وخط زمني.</li>
  <li>المرحلتان ٦–٧ — الأيام ٢٤–٣٢: Timeline وMarkov وصيغة Dataset، ثم سيناريوهات المختبر والبيانات — كارم ينفذ، كيرو يراجع.</li>
  <li>المرحلتان ٨–٩ — الأيام ٣٢–٤٢: مقارنة Markov وLSTM وحساب المخاطر، ثم الاستجابات الآمنة والتحقق — كيرو ينفذ، كارم يراجع. محطة اليوم ٣٨: مقارنة النماذج بأرقام من بيانات الاختبار.</li>
  <li>المرحلة ١٠ — الأيام ٤٢–٤٧: القرار والموافقة البشرية والـFeedback — كارم ينفذ، كيرو يراجع. محطة اليوم ٤٧: أول Closed Loop كامل ثم Feature Freeze.</li>
  <li>المرحلتان ١١–١٢ — الأيام ٤٧–٥٥: لوحة المراقبة والحوادث، ثم التنبؤ والاستجابة والمقاييس — كارم ثم كيرو، مع مراجعة الشخص الآخر. محطة اليوم ٥٥: Dashboard متكامل.</li>
  <li>المرحلتان ١٣–١٤ — الأيام ٥٥–٦٠: اختبار شامل وتسجيل العرض، ثم التوثيق والإصدار — كيرو ثم كارم، مع مراجعة الشخص الآخر. محطة اليوم ٦٠: AegisAI v1.0.</li>
</ul>

<h2 dir="rtl">٢. ما أُنجز حتى الآن في المرحلة الأولى</h2>

<ul dir="rtl">
  <li>أُضيف هيكل المشروع ومجلدات Backend وFrontend والبيانات والاختبارات والتوثيق.</li>
  <li>أُضيف إعداد Sysmon للأحداث 1 و3 و11، وCollector يقرأ الأحداث ويحفظ JSONL مع XML الخام وعلامة RecordId لتفادي التكرار.</li>
  <li>أُضيفت سكربتات التحقق من حدث Notepad وتوليد أحداث اختبار حميدة والتحقق من Dataset.</li>
  <li>أُضيف مسودّة Event Schema واختبارات Collector وملف handoff للمرحلة.</li>
  <li>الـPR السابق للمرحلة الأولى ظاهر كمندمج على GitHub. أُضيف الآن فحص GitHub Actions لاختبارات Python 3.11 و3.12، وصُحح اختبار حفظ XML ليقارن النص الخام نفسه بدل افتراض تنسيق namespace معين.</li>
  <li>التحقق المحلي الحالي: <strong>٥ اختبارات ناجحة</strong>، وفحص صياغة سكربتات PowerShell ناجح. هذا لا يثبت أن Sysmon الحي أو جمع البيانات نجحا.</li>
</ul>

<p dir="rtl"><strong>ما زال مطلوبًا لقبول المرحلة:</strong> تشغيل Sysmon والـCollector داخل Windows VM معزولة، إنتاج والتحقق من ١٠ أحداث على الأقل لكل ID (1 و3 و11)، مراجعة كارم للنتائج، ونجاح فحص GitHub Actions على PR التغييرات الحالية. ملف <code>data/raw/sample_events.jsonl</code> غير موجود حاليًا، ولم يُؤكد اختبار Sysmon الحي. لذلك لا نضع Tag إكمال المرحلة قبل اكتمال هذه البنود.</p>

<h2 dir="rtl">٣. خطوات اختبار كارم على مختبر ويندوز</h2>

<p dir="rtl">نفّذ الخطوات على Windows VM مخصصة ومعزولة، وليس على جهاز الاستخدام اليومي. استخدم شبكة Host-only. إذا احتجت الإنترنت لتجهيز Windows أو تنزيل الأدوات، استخدم NAT مؤقتًا ثم ارجع إلى Host-only قبل الاختبار. عطّل Shared Folders ومشاركة الحافظة والسحب والإفلات، وخذ Snapshot نظيفًا. نزّل Sysmon من Microsoft Sysinternals الرسمي.</p>

<h3 dir="rtl">أ. جلب التغييرات وتجهيز البيئة</h3>

<p dir="rtl">بعد نشر فرع التغييرات، استنسخ المستودع أو حدّثه إلى فرع PR، ثم افتح PowerShell كمسؤول من مجلد المستودع. ثبّت Python 3.11 أو أحدث وGit. احتفظ بـ <code>Sysmon64.exe</code> في مجلد العمل أو استخدم مساره الكامل.</p>

<pre><code>git clone https://github.com/kirollos-maged/AegisAI.git
cd AegisAI
git switch &lt;فرع-الـPR&gt;
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -v</code></pre>

<p dir="rtl">المتوقع من الاختبارات المحلية: نجاحها كلها. كذلك راجع نتيجة GitHub Actions على الـPR وتأكد من نجاح وظيفتي Windows لـPython 3.11 و3.12.</p>

<h3 dir="rtl">ب. تثبيت Sysmon والتحقق من حدث حقيقي</h3>

<p dir="rtl">خذ Snapshot قبل تثبيت Sysmon، ثم نفّذ من PowerShell المسؤول:</p>

<pre><code>.\Sysmon64.exe -accepteula -i lab\sysmon\sysmon-config.xml
powershell -ExecutionPolicy Bypass -File lab\scripts\verify_sysmon.ps1</code></pre>

<p dir="rtl">المتوقع: السكربت يعلن PASS ويعثر على حدث Sysmon رقم 1 ناتج عن تشغيل Notepad. إذا فشل، لا تكمل؛ راجع حالة خدمة Sysmon والصلاحيات وإعداد القناة.</p>

<h3 dir="rtl">ج. توليد أحداث حميدة وتشغيل الـCollector</h3>

<p dir="rtl">تأكد أن الشبكة ما زالت Host-only، ثم نفّذ سكربت السيناريوهات الحميدة داخل الـVM فقط. ينشئ السكربت أحداث عمليات واتصالات loopback وملفات مؤقتة، وينظف مجلد الملفات التجريبية بعده.</p>

<pre><code>powershell -ExecutionPolicy Bypass -File lab\scripts\generate_sample_events.ps1
python -m backend.app.collectors.sysmon_collector --output data/raw/sample_events.jsonl</code></pre>

<h3 dir="rtl">د. فحص ملف الأحداث وسلوك منع التكرار</h3>

<pre><code>python lab\scripts\verify_sample_dataset.py --input data/raw/sample_events.jsonl
python -m backend.app.collectors.sysmon_collector --output data/raw/sample_events.jsonl</code></pre>

<p dir="rtl">معايير النجاح:</p>

<ul dir="rtl">
  <li>أمر التحقق ينتهي بكود خروج 0، ويعرض ٣٠ حدثًا صحيحًا على الأقل إجمالًا، و١٠ أحداث على الأقل لكل من IDs 1 و3 و11.</li>
  <li>كل سطر JSON صالح، ويحتوي الحقول المطلوبة، و<code>raw_event</code> غير فارغ.</li>
  <li>التشغيل الثاني للـCollector لا يعيد كتابة الأحداث السابقة ولا يكررها. راجع عدد السجلات ومحتوى JSONL وعلامة RecordId.</li>
  <li>سجّل أو التقط دليلًا لنتيجة اختبار Notepad، وملخص أعداد الأحداث، ونتيجة تشغيل Collector الثانية، ونتيجة اختبارات pytest وGitHub Actions.</li>
  <li>افحص الملف بحثًا عن أسماء مستخدمين أو أسماء أجهزة أو عناوين IP أو بيانات حساسة قبل مشاركته أو رفعه. لا ترفع Dataset خامًا قبل موافقة كيرو على محتواه.</li>
</ul>

<h2 dir="rtl">٤. قرار المراجع والتسليم</h2>

<p dir="rtl">يؤكد كارم في المراجعة: نجاح اختبارات pytest وGitHub Actions، نجاح تحقق Sysmon من حدث Notepad، وجود الأعداد المطلوبة للأحداث الثلاثة، وجود XML خام لكل سجل، وعدم التكرار في التشغيل الثاني، ومراجعة Event Schema. يرسل لك النتائج والأدلة وأي إخفاق لإصلاحه. لا تُعتبر المرحلة مكتملة إلا بعد قبول المراجع ودمج PR، ثم إنشاء Tag <code>phase-01-complete</code>. لا تُضمّن بيانات المختبر الحساسة في Git.</p>

<p dir="rtl"><strong>ملفات مرتبطة:</strong> <a href="./handoff/phase-01.md">تسليم المرحلة الأولى التفصيلي</a>، <a href="./event_schema.md">مسودة Event Schema</a>، <a href="../lab/README.md">دليل مختبر Windows</a>.</p>
