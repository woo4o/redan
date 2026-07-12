import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import AsyncOpenAI

# إعداد السجلات (Logs) لمراقبة أداء البوت ومعرفة الأخطاء في Railway
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# جلب المفاتيح السرية بأمان من إعدادات البيئة (Variables) في Railway
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# التحقق الأمني من وجود المفاتيح قبل بدء تشغيل السيرفر
if not TELEGRAM_TOKEN or not GROQ_API_KEY:
    raise ValueError("❌ لم يتم العثور على المفاتيح السرية في إعدادات البيئة (Railway)")

# تهيئة اتصال السيرفر بـ Groq عبر مكتبة AsyncOpenAI السريعة
client = AsyncOpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1"
)

# ضبط شخصية وتوجيهات الذكاء الاصطناعي للبوت الخاص بك
SYSTEM_PROMPT = """أنت مساعد شخصي، ذكي، محترف ومخلص جداً للمطور ريدان.
تُجيب على طلباته البرمجية والتقنية مباشرة وبدون مقدمات طويلة،
وتستخدم لهجة ذكية ومميزة تشبه المساعدين السريين."""

# دالة التعامل مع أمر البدء /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أهلاً بك يا بطل! أنا البوت الخاص بك ومستعد للرد عليك بالذكاء الاصطناعي عبر سيرفرات Groq. كيف يمكنني مساعدتك الآن؟")

# دالة استقبال رسائل المستخدم وإرسالها للذكاء الاصطناعي
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text
    
    # إرسال حالة "يكتب الآن..." في التليجرام كحركة تفاعلية
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    
    try:
        # إرسال النص إلى Groq API وجلب الرد
        chat_completion = await client.chat.completions.create(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            model="llama3-8b-8192",  # يمكنك تغيير الموديل حسب رغبتك
        )
        
        bot_response = chat_completion.choices[0].message.content
        await update.message.reply_text(bot_response)
        
    except Exception as e:
        logging.error(f"Error in Groq API: {e}")
        await update.message.reply_text("عذراً، حدث خطأ أثناء الاتصال بالذكاء الاصطناعي. يرجى المحاولة مرة أخرى.")

# دالة التشغيل الرئيسية للبوت
def main():
    # بناء التطبيق باستخدام توكن التليجرام
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # ربط الأوامر والرسائل بالدوال الخاصة بها
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # بدء تشغيل البوت في وضع الاستماع المستمر
    logging.info("تم تشغيل البوت بنجاح وهو مستعد لاستقبال الرسائل...")
    application.run_polling()

if __name__ == '__main__':
    main()
