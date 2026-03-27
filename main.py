import discord
from discord.ext import commands
import random, os, asyncio
from dotenv import load_dotenv
import yt_dlp

load_dotenv()

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# -------- READY --------
@bot.event
async def on_ready():
    print(f"🚀 {bot.user} is online!")

# -------- WELCOME --------
@bot.event
async def on_member_join(member):
    if member.guild.system_channel:
        await member.guild.system_channel.send(f"🎉 Welcome {member.mention}!")

# -------- RESPONSES --------
responses = {
    "hi": ["Hello 😄", "Hey 👋"],
    "python": ["Python is awesome 🐍🔥"],
    "study": ["Focus 📚 You can do it 💯"],
}
fallback = ["I didn't understand 🤔", "Try something else 😅"]

# -------- XP --------
xp = {}

def add_xp(user_id):
    xp[user_id] = xp.get(user_id, 0) + 10

def get_level(xp_points):
    return xp_points // 100

# -------- MESSAGE FIXED --------
@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    # 👉 Commands skip (IMPORTANT FIX)
    if message.content.startswith("!"):
        await bot.process_commands(message)
        return

    user_id = str(message.author.id)
    add_xp(user_id)

    msg = message.content.lower()

    for key in responses:
        if key in msg:
            await message.channel.send(random.choice(responses[key]))
            return

    await message.channel.send(random.choice(fallback))

# -------- LEVEL --------
@bot.command()
async def level(ctx):
    user_id = str(ctx.author.id)
    xp_points = xp.get(user_id, 0)
    lvl = get_level(xp_points)
    await ctx.send(f"🏆 Level: {lvl} | XP: {xp_points}")

# -------- FUN --------
@bot.command()
async def roll(ctx):
    await ctx.send(f"🎲 {random.randint(1,6)}")

@bot.command()
async def joke(ctx):
    await ctx.send("Debugging = detective 🕵️")

# -------- USER INFO --------
@bot.command()
async def userinfo(ctx):
    user = ctx.author
    embed = discord.Embed(title="User Info", color=discord.Color.purple())
    embed.add_field(name="Name", value=user.name)
    embed.add_field(name="ID", value=user.id)
    await ctx.send(embed=embed)

# -------- REMINDER --------
@bot.command()
async def remind(ctx, time: int, *, msg):
    await ctx.send(f"⏰ Reminder set for {time} sec")
    await asyncio.sleep(time)
    await ctx.send(f"🔔 {ctx.author.mention} {msg}")

# -------- MODERATION --------
@bot.command()
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int):
    await ctx.channel.purge(limit=amount)

@bot.command()
@commands.has_permissions(kick_members=True)
async def kick(ctx, member: discord.Member):
    await member.kick()
    await ctx.send(f"👢 {member} kicked!")

@bot.command()
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member):
    await member.ban()
    await ctx.send(f"🔨 {member} banned!")

# -------- MUSIC --------
@bot.command()
async def join(ctx):
    if ctx.author.voice:
        await ctx.author.voice.channel.connect()
    else:
        await ctx.send("❌ Pehle voice channel join karo")

@bot.command()
async def leave(ctx):
    if ctx.voice_client:
        await ctx.voice_client.disconnect()

@bot.command()
async def play(ctx, url):
    if not ctx.voice_client:
        await ctx.invoke(join)

    vc = ctx.voice_client

    ydl_opts = {'format': 'bestaudio'}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        url2 = info['url']

    vc.play(discord.FFmpegPCMAudio(url2))
    await ctx.send("🎵 Playing music...")

# -------- PING --------
@bot.command()
async def ping(ctx):
    await ctx.send(f"🏓 {round(bot.latency * 1000)}ms")

# -------- ABOUT --------
@bot.command()
async def about(ctx):
    await ctx.send("🤖 Advanced Discord Bot by Shreya 🔥")

# -------- RUN --------
bot.run(os.getenv("DISCORD_TOKEN"))