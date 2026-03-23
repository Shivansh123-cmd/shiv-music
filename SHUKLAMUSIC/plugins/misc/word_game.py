import random
import io
import os
from pyrogram import filters
from SHUKLAMUSIC import app
from PIL import Image, ImageDraw, ImageFont
from SHUKLAMUSIC.core.mongo import mongodb

# Database collection
worddb = mongodb.wordgame_points

async def add_score(user_id, points):
    user = await worddb.find_one({"user_id": user_id})
    if user:
        new_points = user["points"] + points
        await worddb.update_one({"user_id": user_id}, {"$set": {"points": new_points}})
    else:
        await worddb.insert_one({"user_id": user_id, "points": points})

# Word Loading with fallback
words_path = "SHUKLAMUSIC/plugins/misc/words.txt"
if os.path.exists(words_path):
    with open(words_path, "r") as f:
        HARD_WORDS = [line.strip().upper() for line in f.readlines() if len(line.strip()) > 2]
else:
    HARD_WORDS = ["PYTHON", "TELEGRAM", "SHUKLA", "MUSIC", "BOT"] # Fallback agar file na mile

game_db = {}

def generate_hard_grid(word):
    size = 12
    cell = 45
    img_size = size * cell
    grid = [['' for _ in range(size)] for _ in range(size)]
    direction = random.choice(['H', 'V', 'D'])
    
    try:
        if direction == 'H':
            r, c = random.randint(0, size-1), random.randint(0, size-len(word))
            for i in range(len(word)): grid[r][c+i] = word[i]
        elif direction == 'V':
            r, c = random.randint(0, size-len(word)), random.randint(0, size-1)
            for i in range(len(word)): grid[r+i][c] = word[i]
        else:
            r, c = random.randint(0, size-len(word)), random.randint(0, size-len(word))
            for i in range(len(word)): grid[r+i][c+i] = word[i]
    except:
        r, c = 0, 0
        for i in range(len(word)): grid[r][c+i] = word[i]

    for r in range(size):
        for c in range(size):
            if grid[r][c] == '':
                grid[r][c] = random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")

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
    chat_id = message.chat.id
    word = random.choice(HARD_WORDS).upper()
    hint = f"Length: {len(word)} letters | Ends with: '{word[-1]}'"
    photo = generate_hard_grid(word)
    
    caption = (
        "<b><emoji id='5445211910603580554'>🧠</emoji> HARD WORD CHALLENGE <emoji id='5445211910603580554'>🧠</emoji></b>\n\n"
        f"<b>💡 Hint:</b> {hint}\n"
        "<b>🏆 Points:</b> 1st: 5pt | Others: 3pt\n\n"
        "<i>Find the hidden word in the grid!</i>"
    )

    sent_msg = await message.reply_photo(photo=photo, caption=caption)
    game_db[chat_id] = {"word": word, "winners": []}
    
    if message.chat.type in [filters.chat_type.GROUP, filters.chat_type.SUPERGROUP]:
        try: await sent_msg.pin()
        except: pass

@app.on_message(filters.text & ~filters.command(["wordgame", "findword", "leaderboard", "game", "flappybird"]))
async def check_answer(client, message):
    chat_id = message.chat.id
    if chat_id not in game_db: return

    if message.text.strip().upper() == game_db[chat_id]["word"]:
        user_id = message.from_user.id
        if user_id in game_db[chat_id]["winners"]: return
        
        game_db[chat_id]["winners"].append(user_id)
        pos = len(game_db[chat_id]["winners"])
        pts = 5 if pos == 1 else 3
        
        # Points save ho rahe hain database mein
        await add_score(user_id, pts)
        
        await message.reply_text(f"🌟 **{message.from_user.mention}** found the word! (+{pts} points)")

        if pos >= 5:
            del game_db[chat_id]
            await message.reply_text("🏁 **Game Over!** All winners found.")