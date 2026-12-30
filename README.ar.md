# دلّة (Dallah)

حسابات تحضير قهوة صغيرة وبدون أي مكتبات خارجية، لبايثون وسطر الأوامر:
نسب التقطير، جدول الصبّات، ناتج الإسبريسو، نسبة الاستخلاص من قراءة
الرفراكتوميتر، وتكبير مقادير القهوة السعودية (بالهيل) حسب عدد الضيوف،
وسجل تحضير لضبط وصفتك مع كل كيس بن، ووصفات محفوظة بأسمائها.

[English](README.md)

## الاستخدام

```bash
dallah scale --method v60 --coffee 20   # 20غ قهوة -> 300غ ماء
dallah qahwa --guests 6                 # مقادير قهوة سعودية لستة ضيوف
dallah espresso --dose 18               # 18غ -> 36غ ناتج
```

كل أمر يدعم `--json` للاستخدام داخل السكربتات.

## سجل التحضير

سجّل كل تحضيرة واعرف وش ضبط معك فعلًا. تُحفظ السجلات بصيغة JSON Lines
في `~/.dallah/brews.jsonl` (غيّر المسار بـ `--file`)، فيبقى السجل ملفًا
نصيًا بسيطًا بيدك.

```bash
dallah log add --method v60 --dose 20 --water 320 --rating 5 --notes "حلوة، زهرية"
dallah log add --method espresso --dose 18 --water 36 --rating 4
dallah log list --limit 5
dallah log list --method v60
dallah log stats
dallah log export --csv brews.csv
```

تُحسب النسبة من الجرعة والماء تلقائيًا، والتقييم من 1 إلى 5 واختياري.

## الوصفات المحفوظة

احفظ وصفاتك بأسمائها وكبّرها أو صغّرها لأي كمية. تُحفظ الوصفات بصيغة
JSON في `~/.dallah/recipes.json` (غيّر المسار بـ `--file`)، فيسهل
قراءة الملف ونسخه ومشاركته مع مقهى.

```bash
dallah recipe save --name my-v60 --method v60 --dose 20 --water 320 --temp 93 --grind medium
dallah recipe list
dallah recipe show my-v60
dallah recipe scale my-v60 --water 500   # 31.25غ / 500مل (1:16)
dallah recipe scale my-v60 --dose 30     # 30غ / 480مل (1:16)
dallah recipe delete my-v60
```

الحفظ فوق اسم موجود يحتاج `--overwrite`، والتكبير يحافظ على نسبة
الوصفة ويأخذ واحدًا فقط من `--water` أو `--dose`.

النسب ودرجات الحرارة المقترحة نقاط بداية فقط، عدّلها حسب ذوقك.

## الرخصة

MIT — انظر [LICENSE](LICENSE).
