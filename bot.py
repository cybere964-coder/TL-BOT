import os
import threading
from flask import Flask
import yt_dlp
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# Environment Variable থেকে টোকেন নেওয়া হচ্ছে (এখানে টোকেন বসাবেন না)
BOT_TOKEN = os.environ.get("BOT_TOKEN")

# Render-এর পোর্ট সচল রাখার জন্য ছোট Flask সার্ভার
app_web = Flask(__name__)

@app_web.route('/')
def home():
    return "Bot is running!"

def run_web():
    port = int(os.environ.get("PORT", 8080))
    app_web.run(host='0.0.0.0', port=port)

# টেলিগ্রাম বটের ফাংশনসমূহ
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("স্বাগতম! যেকোনো ভিডিওর লিংক এখানে পাঠান, আমি ডাউনলোড করে দিচ্ছি।")

async def download_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    
    if not url.startswith(("http://", "https://")):
        await update.message.reply_text("দয়া করে একটি সঠিক ভিডিও লিংক পাঠান।")
        return

    status_msg = await update.message.reply_text("ভিডিও ডাউনলোড হচ্ছে, অনুগ্রহ করে অপেক্ষা করুন...")
    file_name = f"video_{update.message.chat_id}_{update.message.message_id}.mp4"

    ydl_opts = {
        'format': 'best[ext=mp4][filesize<48M]/best[ext=mp4]/best',
        'outtmpl': file_name,
        'noplaylist': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        if os.path.exists(file_name):
            await status_msg.edit_text("ভিডিও আপলোড হচ্ছে...")
            with open(file_name, 'rb') as video_file:
                await update.message.reply_video(video=video_file)
            await status_msg.delete()
        else:
            await status_msg.edit_text("দুঃখিত, ভিডিওটি ডাউনলোড করা সম্ভব হয়নি।")

    except Exception as e:
        await status_msg.edit_text(f"একটি সমস্যা হয়েছে: {str(e)}")
    
    finally:
        if os.path.exists(file_name):
            os.remove(file_name)

if __name__ == '__main__':
    # আলাদা থ্রেডে ওয়েব সার্ভার চালু করা
    threading.Thread(target=run_web).start()
    
    # টেলিগ্রাম বট চালু করা
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_video))

    print("বট চালু হয়েছে...")
    app.run_polling()
  
