import random
import io
import os
from pyrogram import filters
from SHUKLAMUSIC import app
from PIL import Image, ImageDraw
from SHUKLAMUSIC.core.mongo import mongodb
from pyrogram.enums import ChatType

# Database
worddb = mongodb.wordgame_points

async def add_score(user_id, points):
    await worddb.update_one(
        {"user_id": user_id}, 
        {"$inc": {"points": points}}, 
        upsert=True
    )

# Word List
HARD_WORDS = ["PYTHON", "TELEGRAM", "SHUKLA", "MUSIC", "BOT", "REACT", "VERCEL", "NODEJS"]
game_db = {}

def generate_hard_grid(word):
    size, cell = 12, 45
    img_size = size * cell
    grid = [['' for _ in range(size)] for _ in range(size)]
    
    # Randomly place word
    r, c = random.randint(0, size-1), random.randint(0, size-len(word))
    for i in range(len(word)): grid[r][c+i] = word[i]

    # Fill random letters
    for r in range(size):
        for c in range(size):
            if grid[r][c] == '': grid[r][c] = random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")

    img = Image.new('RGB', (img_size, img_size), color=(15, 15, 15))
    d = ImageDraw.Draw(img)
    for r in range(size):
        for c in range(size):
            d.text((c*cell+12, r*cell+8), grid[r][c], fill=(200, 200, 200))
            d.rectangle([c*cell, r*cell, (c+1)*cell, (r+1)*cell], outline=(40, 40, 40))

    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='PNG')
    img_byte_arr.seek(0)
    return img_byte_arr

@app.on_message(filters.command(["wordgame", "findword"]))
async def start_hard_game(client, message):
    word = random.choice(HARD_WORDS).upper()
    photo = generate_hard_grid(word)
    
    caption = (
        "<b>🧠 WORD CHALLENGE 🧠</b>\n\n"
        f"<b>💡 Hint:</b> Ends with '{word[-1]}'\n"
        "<b>🏆 Points:</b> 1st: 5pt | Others: 3pt\n\n"
        "<i>Anyone can guess the word now!</i>"
    )

    sent_msg = await message.reply_photo(photo=photo, caption=caption)
    game_db[message.chat.id] = {"word": word, "winners": []}
    
    if message.chat.type in [ChatType.GROUP, ChatType.SUPERGROUP]:
        try: await sent_msg.pin()
        except: pass

@app.on_message(filters.text & ~filters.command(["wordgame", "findword", "game", "flappybird"]))
async def check_answer(client, message):
    chat_id = message.chat.id
    if chat_id not in game_db: return

    if message.text.strip().upper() == game_db[chat_id]["word"]:
        user_id = message.from_user.id
        if user_id in game_db[chat_id]["winners"]: return
        
        game_db[chat_id]["winners"].append(user_id)
        pos = len(game_db[chat_id]["winners"])
        pts = 5 if pos == 1 else 3
        
        await add_score(user_id, pts)
        await message.reply_text(f"🌟 **{message.from_user.mention}** found it! (+{pts} points). Total Winners: {pos}/5")

        if pos >= 5:
            del game_db[chat_id]
            await message.reply_text("🏁 **Game Over!** Next round soon.")