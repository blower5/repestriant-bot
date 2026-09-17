# repestriant 
# version 1.04c
# 9/16/26

#todo:
#      only build markov model when there's new messages to process
#      styles:
#           wikipedia photo with caption

import discord
from collections import defaultdict, Counter
import random
import re
from os import listdir
from os.path import isfile, join
import textwrap
from PIL import Image, ImageFont, ImageDraw

MESSAGEPATH = 'messages.csv'
BANSPATH = 'bans.csv'
FONTFOLDERPATH = 'font/'
IMAGEFOLDERPATH = 'assets/'
IMAGEOUTPATH = 'out/'

#allowed channels for repestriant
CHANNELS = []
#which channels should have a chance to generate a repestriant message? 
#    (these are the channels people can "converse" with repestriant)
CHANNELS_RANDOM = []
#the chance
RANDOM_CHANCE = 0.01

TOKEN = 'TOKEN-GOES-HERE'

#user id list of operators (can ban, etc.)
OPERATORS = [] 


# ------ setup banned ids  ------------------------------------------------------
BANNED_IDS = [] #user id list
with open(BANSPATH,'r') as f:
    BANNED_IDS = f.readlines()
for i in range(len(BANNED_IDS)):
    BANNED_IDS[i] = int(BANNED_IDS[i][0:-1]) # cut all the newlines off
# -------------------------------------------------------------------------------

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)

'''text wrapping'''
def wrapall(textl, width: int):
    out = []
    for t in textl:
        out.append('\n'.join(textwrap.wrap(t, width)))
    return out

def markov_build_and_gen(lines: int = 1):
    with open(MESSAGEPATH,'r') as f:
        messages = str(f.read())
        
    messages = re.sub(r'\n','\n$$$$',messages).lower()
    model = defaultdict(Counter)

    for i in range(len(messages) - 4):
        state = messages[i:i + 4]
        next = messages[i + 4]
        model[state][next] += 1
    
    state = '$$$$'
    out = list(state)
    newlines = 0
    while newlines < lines:
        out.extend(random.choices(list(model[state]), model[state].values()))
        state = state[1:] + out[-1]
        if (out[-1] == "\n"):
            newlines += 1
    
    return list(re.sub(r'\n','',''.join(out[4:])).split('$$$$'))
  
'''for fake bsky screenshots. cleaner in its own function''' 
def random_relative_time():
    match random.randrange(3):
        case 0:
            return str(random.randrange(59)) + 'm'
        case 1:
            return str(random.randrange(23)) + 'h'
        case 2:
            return str(random.randrange(30)) + 'd'
        case 3:
            return str(random.randrange(11)) + 'mo'
    
'''add a k if there's a thousand'''
def likes_format(i: int):
    if i > 999:
        return str(round(i/1000,1)) + "K"
    return str(i)
    
'''add a comma if there's a thousand'''    
def likes_format_comma(i: int):
    if i > 999:
        return str(i)[:-3] + "," + str(i)[-3:]
    return str(i)
    
def random_bsky_stats():
    if (random.random() > .98):
        return [str(random.randrange(1,300)),str(random.randrange(1,600)),likes_format(random.randrange(1,8000))]
    return [random.choices(["","1","2"],[80,15,5])[0],random.choice(["","1","2","3"]),random.choice(["","1","2","3","4","5","6","7","8","9"])]

def random_tumblr_stats():
    if (random.random() > .98):
        return [str(random.randrange(1,100)),likes_format_comma(random.randrange(1,50000)),likes_format_comma(random.randrange(1,50000))]
    return [random.choices(["","1","2"],[80,15,5])[0],random.choice(["","1","2","3"]),random.choice(["","1","2","3","4","5","6","7","8","9"])]


def make_image(imagepath, type: str = None):

    if type == None or not re.search(r'^(impact|bruh|bsky|whisper|tumblr)$',type):
        type = random.choice(['impact','bruh','bsky','whisper','tumblr'])
        #type = 'tumblr'
        
    with Image.open(imagepath) as image:
        imageratio = image.height/image.width
        if imageratio > 1.25:
            imageratio = 1.25
        image = image.resize((256,int(256*imageratio)))
        image.putalpha(255)
        match type:
            case 'impact':
                font = ImageFont.truetype(FONTFOLDERPATH + "impact.ttf",16)
                draw = ImageDraw.Draw(image)
                gen = markov_build_and_gen(2)
                gen = wrapall(gen,32)
                draw.text((image.width/2, 0), gen[0].upper(), font=font, anchor='ma', align='center', spacing=-2, stroke_width=2, stroke_fill=(0,0,0))
                draw.text((image.width/2, image.height), gen[1].upper(), font=font, anchor='md', align='center', spacing=-2, stroke_width=2, stroke_fill=(0,0,0))
                image.save(IMAGEOUTPATH + "out.png", "png")
                
            case 'bruh':
                font = ImageFont.truetype(FONTFOLDERPATH + "futurastd-cond-extbld.otf",16)
                draw = ImageDraw.Draw(image)
                gen = markov_build_and_gen(1)
                gen = wrapall(gen,32)
                textbbox = draw.textbbox((image.width/2, 0), gen[0], font=font, anchor='ma', align='center', spacing=2)
                padding = 12
                textheight = int(textbbox[3] - textbbox[1]) + padding
                image2 = Image.new('RGBA',(image.width,image.height + textheight),(255,255,255))
                image2.paste(image,(0,textheight))
                
                draw2 = ImageDraw.Draw(image2)
                draw2.text((image.width/2, padding/2), gen[0], font=font, anchor='ma', align='center', spacing=2, fill=(0,0,0))
                
                image2.save(IMAGEOUTPATH + "out.png", "png")
                
            case 'bsky':
                fontb = ImageFont.truetype(FONTFOLDERPATH + "segoeuib.ttf",15)
                font = ImageFont.truetype(FONTFOLDERPATH + "segoeui.ttf",15)
                
                #we need the text bounding box before we make the new background layer
                gen = markov_build_and_gen(1)
                gen = wrapall(gen,64)
                textbbox = ImageDraw.Draw(Image.new("RGBA",(577,415))).textbbox((0, 0), gen[0], font=font, anchor='la', align='left', spacing=2)
                textheight = int(textbbox[3] - textbbox[1])
                #ok that's stupid. whatever
            
            
                image2 = Image.new('RGBA',(577,442 + textheight - 13),(0,0,0)) #13 is about the size of one line
                with Image.open(FONTFOLDERPATH + 'avi.png') as imageavi:
                    image2.alpha_composite(imageavi,(5,5))
                image = image.resize((515,354))
                
                #rounding the corners
                imageblack = Image.new('RGBA',(515,354),(0,0,0))
                imagemask = Image.new('L',(515,354),(0))
                drawmask = ImageDraw.Draw(imagemask)
                drawmask.rounded_rectangle([0,0,515,354],11,(255))
                image = Image.composite(image,imageblack,imagemask)
                #ok done with rounding the corners
                
                image2.alpha_composite(image,(57,56 + textheight - 13))
                
                draw2 = ImageDraw.Draw(image2)
                
                draw2.text((57, 14), "repestriant", font=fontb, anchor='lm', fill=(255,255,255))
                draw2.text((139, 14), "@repestriant.handskin.net · " + random_relative_time(), font=font, anchor='lm', fill=(137,154,174))
                draw2.text((57, 27), gen[0], font=font, anchor='la', align='left', spacing=2, fill=(255,255,255))
                
                with Image.open(FONTFOLDERPATH + 'bskyicons.png') as imageicons:
                    image2.paste(imageicons,(57, 421 + textheight - 13))
                    
                stats = random_bsky_stats()
                draw2.text((78, 428 + textheight - 13), stats[0], font=font, anchor='lm', fill=(137,154,174))
                draw2.text((209, 428 + textheight - 13), stats[1], font=font, anchor='lm', fill=(137,154,174))
                draw2.text((339, 428 + textheight - 13), stats[2], font=font, anchor='lm', fill=(137,154,174))
            
            
                image2.save(IMAGEOUTPATH + "out.png", "png")
                
            case 'whisper':
                image = image.resize((256,int(256*1.778))) #convert to 9:16
                font = ImageFont.truetype(FONTFOLDERPATH + "upright.otf",40)
                draw = ImageDraw.Draw(image)
                gen = markov_build_and_gen(1)
                gen = wrapall(gen,22)
                draw.text((image.width/2, image.height/2), gen[0], font=font, anchor='mm', align='center', spacing=-2, stroke_width=3, stroke_fill=(0,0,0))
                image.save(IMAGEOUTPATH + "out.png", "png")
                
            case 'tumblr':
                fontb = ImageFont.truetype(FONTFOLDERPATH + "favorit-medium.otf",16)
                fontb15 = ImageFont.truetype(FONTFOLDERPATH + "favorit-medium.otf",15)
                font = ImageFont.truetype(FONTFOLDERPATH + "favorit-regular.otf",16)
                
                image = image.resize((542,int(542*imageratio)))
                
                #we need the text bounding box before we make the new background layer
                gen = markov_build_and_gen(1)
                gen = wrapall(gen,64)
                textbbox = ImageDraw.Draw(Image.new("RGBA",(577,415))).textbbox((0, 0), gen[0], font=font, anchor='la', align='left', spacing=2)
                textheight = int(textbbox[3] - textbbox[1])
            
            
                image2 = Image.new('RGBA',(542,178 + image.height + textheight),(26,26,26)) #13 is about the size of one line
                with Image.open(FONTFOLDERPATH + 'avi.png') as imageavi:
                    image2.alpha_composite(imageavi,(16,16))
                
                image2.alpha_composite(image,(0,73))
                
                draw2 = ImageDraw.Draw(image2)
                
                draw2.text((70, 37), "repestriant", font=fontb, anchor='lm', fill=(255,255,255))
                #draw2.text((139, 14), "@repestriant.handskin.net · " + random_relative_time(), font=font, anchor='lm', fill=(137,154,174))
                draw2.text((18, 95 + image.height), gen[0], font=font, anchor='la', align='left', spacing=8, fill=(255,255,255))
                
                with Image.open(FONTFOLDERPATH + 'tumblricons.png') as imageicons:
                    image2.paste(imageicons,(18, 125 + image.height + textheight))
                
                with Image.open(FONTFOLDERPATH + 'tumblricons2.png') as imageicons2:
                    image2.paste(imageicons2,(410, 17))
                    
                stats = random_tumblr_stats()
                draw2.text((49, 144 + image.height + textheight), stats[0], font=fontb15, anchor='lm', fill=(153,153,153))
                draw2.text((210, 144 + image.height + textheight), stats[1], font=fontb15, anchor='lm', fill=(153,153,153))
                draw2.text((372, 144 + image.height + textheight), stats[2], font=fontb15, anchor='lm', fill=(153,153,153))
            
            
                image2.save(IMAGEOUTPATH + "out.png", "png")
                
        

@client.event
async def on_ready():
    print(f'successfully logged in')

@client.event
async def on_message(message):

    if message.channel.id not in CHANNELS:
        if message.channel.id not in CHANNELS_RANDOM:
            return

    if message.author == client.user:
        return
        
    if message.author.id in BANNED_IDS:
        return
    
    #control repestriant's "chatting" behavior
    if message.channel.id in CHANNELS_RANDOM:
        #pinging and replying
        #    if repestriant gets a reply (only works if its a relatively recent message (is cached))
        if message.reference != None:
            if message.reference.cached_message.author == client.user:
                async with message.channel.typing():
                    try:
                        gen = markov_build_and_gen(1)
                        await message.channel.send('\n'.join(gen) ,reference=message, mention_author=True)
                    except:
                        await message.add_reaction('⏳')
                return
            
        if client.user in message.mentions:
            async with message.channel.typing():
                try:
                    gen = markov_build_and_gen(1)
                    await message.channel.send('\n'.join(gen) ,reference=message, mention_author=True)
                except:
                    await message.add_reaction('⏳')
            return
        
        #random chance
        if (random.random() < RANDOM_CHANCE):
            async with message.channel.typing():
                try:
                    gen = markov_build_and_gen(1)
                    await message.channel.send('\n'.join(gen))
                except:
                    await message.add_reaction('⏳')
        return

    if not re.search(r'^r!|^.!',message.content):
        #add image to database if no text in message and only one file
        if message.content == '':
            if len(message.attachments) == 1:
                ext = re.search(r'\.(png|jpg|jpeg|webp)$',message.attachments[0].filename)
                if not ext == None:
                    try:
                        await message.attachments[0].save(IMAGEFOLDERPATH + "image_" + str(random.random())[2:] + ext.group(0))
                        await message.add_reaction('💾')
                    except:
                        await message.add_reaction('⏳')
                else:
                    await message.add_reaction('❌')
        #add message to database if ascii
        elif message.content.isascii:
            try:
                with open(MESSAGEPATH,'a') as f:
                    f.write(message.content)
                    f.write('\n')
                await message.add_reaction('👁️')
            except:
                await message.add_reaction('⏳')
        else:
            await message.add_reaction('❌')
        
        
    
    
    if message.content.startswith('r!ping'):
        await message.channel.send('pong')
        
    if  re.search(r'^r![\?|h]',message.content):
        await message.channel.send('commands: ? help ping generate image data')
    
    if re.search(r'^r!g(enerate)?',message.content):
        #generate some lines
        s = re.search(r'^r!g(enerate)?( [0-9]+)?',message.content)
        #group 0 is everything, group 1 will be 'enerate' if exists, group 2 will be a space and a number, if exists
        if not (s.group(2) == None) and (int(s.group(2)) < 6) and (int(s.group(2)) > 0):
            lines = int(s.group(2))
        else:
            lines = 1
        async with message.channel.typing():
            try:
                gen = markov_build_and_gen(lines)
                await message.channel.send('\n'.join(gen))
            except:
                await message.add_reaction('⏳')
            
    if  re.search(r'^r!d',message.content):
        try:
            with open(MESSAGEPATH,'r') as f:
                count = str(f.read()).count('\n')
            allimages = [f for f in listdir(IMAGEFOLDERPATH) if isfile(join(IMAGEFOLDERPATH, f))]
            await message.channel.send(str(count) + ' lines, ' + str(len(allimages)) + ' images in memory.')
        except:
            await message.add_reaction('⏳')
            
    if re.search(r'^r!$|^r!i(mage)?',message.content):
        async with message.channel.typing():
            try:
                s = re.search(r'^r!$|^r!i(mage)? ?([a-zA-Z]+$)?', message.content)
                allimages = [f for f in listdir(IMAGEFOLDERPATH) if isfile(join(IMAGEFOLDERPATH, f))]
                imagepath = IMAGEFOLDERPATH + random.choices(allimages)[0]
                make_image(imagepath,str(s.group(2)))
                await message.channel.send(file=discord.File(IMAGEOUTPATH + "out.png"))
            except:
                await message.add_reaction('⏳')
    
    
    #------------------------------------------------------------------------------------------------------
    # admin controls
    
    if message.author.id not in OPERATORS:
        return
        
    if  re.search(r'^r!ban',message.content):
        print("ADMIN: banning accessed")
        s = re.search(r'^r!ban ([0-9]+)?',message.content)
        if not s.group(1) == None:
            print("ADMIN: attempting to ban " + s.group(1))
            BANNED_IDS.append(s.group(1))
            with open(BANSPATH,'a') as f:
                f.write(str(s.group(1)) + "\n")

client.run(TOKEN)
