# لوحة الأرشفة

صفحة ثابتة (index.html) تعرض أرشيف قنوات منصت والمحصل ونمير ونديم على يوتيوب، ونشرات المحصل وثلث وإشعار، مع بحث في كل الفيديوهات.

## النشر على GitHub Pages
Settings ثم Pages ثم Deploy from a branch ثم main و root.

## كلمة المرور
بدون قفل: البيانات في data/db.js ومقروءة لأي شخص يعرف الرابط أو يفتح المستودع العام.
للقفل الحقيقي: على جهازك شغّل `pip install cryptography` ثم `python tools/lock.py` واكتب كلمة المرور بنفسك. يتحول data/db.js إلى data/vault.json مشفّر، وتطلب الصفحة كلمة المرور لفك التشفير داخل المتصفح. قوة الحماية من قوة كلمة المرور.

## رفع بيانات ثلث وإشعار
ضع `data/issues/thulth.csv` و `data/issues/ishaar.csv` بالأعمدة `date,title,recipients,open,click,url`، ثم أعد القفل إن كنت تستخدمه.
