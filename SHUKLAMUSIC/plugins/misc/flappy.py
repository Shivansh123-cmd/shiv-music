from pyrogram import filters
from SHUKLAMUSIC import app
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

@app.on_message(filters.command(["flappybird", "game"]))
async def game_command(client, message):
    text = (
        "<b><emoji id='6073371665381724173'>🥰</emoji> [ PREMIUM GAME ZONE ] <emoji id='6073371665381724173'>🥰</emoji></b>\n\n"
        "<b><emoji id='6087100794631362309'>⛩️</emoji> Game:</b> Flappy Bird <emoji id='6071046056555058251'>❤️</emoji>\n"
        "<b><emoji id='6278260958523559385'>📺</emoji> Status:</b> Active & Ready <emoji id='6073371665381724173'>🥰</emoji>\n\n"
    )
    
    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                text="⚡ PLAY FLAPPY BIRD ⚡", 
                # Ab ye link Telegram ke andar hi khulega
                web_app=WebAppInfo(url="https://flappyweb-flame.vercel.app/") 
            )
        ],
    ])
    
    await message.reply_text(
        text=text, 
        reply_markup=keyboard, 
        parse_mode="html",
        disable_web_page_preview=True
    )