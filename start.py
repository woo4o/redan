import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import AsyncOpenAI

# تفعيل نظام المراقبة لطباعة الأخطاء بوضوح في سجلات Render
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# سحب المفاتيح السرية من البيئة الآمنة لـ Render
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
AI_API_KEY = os.environ.get("AI_API_KEY")

if not TELEGRAM_TOKEN or not AI_API_KEY:
    raise ValueError("❌ خطأ حرج: لم يتم العثور على المفاتيح السرية في إعدادات البيئة!")

# تهيئة عميل الذكاء الاصطناعي عبر سيرفرات Groq السريعة
client = AsyncOpenAI(
    api_key=AI_API_KEY,
    base_url="https://api.groq.com/openai/v1"
)

# ضبط البوصلة الفكرية وشخصية البوت
SYSTEM_PROMPT = """أنت مساعد شخصي ذكي، محترف، ومخلص جداً للمطور ريدان.
تُجيب على طلباته البرمجية والتقنية مباشرة وبدون مقدمات طويلة، وتستخدم لهجة ذكية ومميزة تشبه المساعدين السريين."""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """الرد على أمر /start"""
    await update.message.reply_text("أهلاً بك يا سيدي ريدان. أنظمتي مستقرة بالكامل وجاهزة لتلقي أوامرك التقنية.")

async def handle_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالجة الرسائل والاتصال بالذكاء الاصطناعي"""
    user_text = update.message.text
    waiting_msg = await update.message.reply_text("⏳ جاري التفكير ومعالجة البيانات...")

    try:
        # الاتصال بالنموذج العملاق لاما 3.3 المستقر والمدعوم
        completion = await client.chat.completions.create(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_text}
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.7
        )
        
        ai_reply = completion.choices[0].message.content
        # تعديل رسالة الانتظار وعرض النتيجة بنظام ماركداون المرئي
        await waiting_msg.edit_text(ai_reply, parse_mode="Markdown")
        
    except Exception as e:
        logger.error(f"حدث خطأ أثناء المعالجة: {e}")
        await waiting_msg.edit_text(f"⚠️ عذراً سيدي، واجهتني مشكلة في الاتصال بالعقل المركزي الحالي. تفاصيل: {e}")

def main():
    """تشغيل المحرك الأساسي للبوت"""
    # بناء التطبيق وربطه بالتوكن التلقائي
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    
    # توزيع المهام والأوامر
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_chat))
    
    print("🚀 محرك المساعد الشخصي تم تشغيله بنجاح...")
    app.run_polling()

if __name__ == "__main__":
    main()
