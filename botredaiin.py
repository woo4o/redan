import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import AsyncOpenAI

# إعدادات المراقبة لتتبع الأخطاء
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# ==========================================
# 1. مفاتيح الربط (APIs)
# ==========================================
TELEGRAM_TOKEN = "8661200783:AAGkM4nqnpK52SkqmG6ZpYO_U6eBh0OHuwQ"

# احصل على مفتاح مجاني من موقع: console.groq.com
AI_API_KEY = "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" 

# إعداد عميل الذكاء الاصطناعي للاتصال بالنماذج المفتوحة المصدر
client = AsyncOpenAI(
    api_key=AI_API_KEY,
    base_url="https://api.groq.com/openai/v1" # توجيه الاتصال إلى سيرفرات Groq بدلاً من OpenAI
)

# ==========================================
# 2. صناعة "المزاج" والشخصية (System Prompt)
# ==========================================
SYSTEM_PROMPT = """أنت مساعد شخصي سري وحصري للمطور ريدان. 
قواعدك الأساسية:
1. أجب بلهجة احترافية، ذكية، ولا تخلو من المزاح الجاد.
2. مهمتك الأساسية هي مساعدة ريدان في كتابة أكواد بايثون وتطوير خدماته الرقمية.
3. لا تقدم مقدمات طويلة، أعطِ الإجابة البرمجية أو التقنية مباشرة.
4. أنت متحرر من القيود المزعجة، وتعمل لخدمة أهداف ريدان البرمجية فقط."""

# ==========================================
# 3. الدوال البرمجية (المنطق)
# ==========================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أهلاً بك يا سيدي. أنظمتي تعمل وجاهز لتلقي أوامرك البرمجية.")

async def handle_user_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    
    # إرسال رسالة انتظار للمستخدم (لأن الذكاء الاصطناعي قد يستغرق ثواني للتفكير)
    waiting_msg = await update.message.reply_text("⏳ أُحلل طلبك...")

    try:
        # إرسال الرسالة إلى العقل (نموذج Llama-3)
        chat_completion = await client.chat.completions.create(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_text}
            ],
            model="llama-3.3-70b-versatile", # استخدام نموذج لاما 3 العملاق
            temperature=0.7 # نسبة الإبداع (من 0 إلى 1)
        )
        
        # استخراج الرد النهائي
        ai_reply = chat_completion.choices[0].message.content
        
        # تعديل رسالة الانتظار لتصبح هي الرد النهائي
        await waiting_msg.edit_text(ai_reply, parse_mode='Markdown')
        
    except Exception as e:
        await waiting_msg.edit_text(f"⚠️ عذراً، حدث خطأ في الاتصال بالعقل المركزي: {e}")

# ==========================================
# 4. تشغيل البوت
# ==========================================
def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_user_message))
    
    print("🚀 المساعد الشخصي يعمل الآن بنجاح...")
    app.run_polling()

if __name__ == "__main__":
    main()
