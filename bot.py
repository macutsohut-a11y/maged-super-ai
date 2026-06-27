import os
import anthropic
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.constants import ChatAction

TELEGRAM_TOKEN = "ضع_توكنك_هنا"
ANTHROPIC_API_KEY = "ضع_مفتاح_anthropic_هنا"

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
conversations = {}

SYSTEM = "أنت Maged Super AI مساعد ذكي جداً متخصص في البرمجة والتقنية. تجيب دائماً بالعربية بشكل مفصل وذكي. تتذكر المستخدم وتتعامل معه بشكل شخصي."

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"مرحباً {update.effective_user.first_name}! 👋\nأنا Maged Super AI، كيف أساعدك؟")

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    text = update.message.text
    if uid not in conversations:
        conversations[uid] = []
    conversations[uid].append({"role": "user", "content": text})
    if len(conversations[uid]) > 20:
        conversations[uid] = conversations[uid][-20:]
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=ChatAction.TYPING)
    r = client.messages.create(model="claude-sonnet-4-6", max_tokens=1000, system=SYSTEM, messages=conversations[uid])
    reply = r.content[0].text
    conversations[uid].append({"role": "assistant", "content": reply})
    await update.message.reply_text(reply)

async def clear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    conversations[update.effective_user.id] = []
    await update.message.reply_text("✅ تم مسح المحادثة!")

app = Application.builder().token(TELEGRAM_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("clear", clear))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))
app.run_polling()
