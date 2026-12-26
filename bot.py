import asyncio
import json
import os
import random
import re
import sys
import time
import webbrowser
from collections import namedtuple
from datetime import datetime, timedelta
from multiprocessing import Process, Value
from pathlib import Path
import shutil
import glob
import dotenv

import keyboard
import playsound
import pyttsx3
import requests
import websockets

TTS_REWARD_ID = '259c7354-82f7-4d5b-90c7-d85a1434ddac'
BAN_REWARD_ID = '7cda13cb-d15d-4652-89ac-a492b39d42a9'
QUACK_ID = 'e0f41bbb-7c09-4767-91e3-f586438ee411'
BIG_QUACK_ID = '5e12b9ef-b5ae-448f-ac11-3caa5607531b'
GOT_EM_ID = "76f82a23-63a6-4799-906c-0d1cd6c1df3e"
WHOMSTDVE_ID = "9b42cebf-0958-416b-b712-5749326231eb"
GROUND_REWARD_ID = "3bf0310b-4182-4673-9977-c1531650cc49"
VINE_BOOM_REWARD_ID = "5e9adf48-6df6-4e02-8e39-fe9e7535e7c4"
CHRISTMAS_ID = "4a10ec1c-8c3f-42cb-bd6f-20bda8b37d3e"
ADD_EXP_ID = 'c8432ff9-3675-425d-85e5-1a867a39c861'
REMOVE_EXP_ID = '986d744d-5a72-407f-8952-4aa809718a1e'
PICKUP_BG_COLOR_ID = 'd5aeb54b-2e39-44dc-aed2-c20f94d3b8ee'
MW_PICKUP_BG_COLOR_ID = '5c45678f-52e4-42cf-8810-7a7f148b6271'
MEGA_HEALTH_DISPLAY_ID = '2daa1c32-da64-476d-a747-04906f38062f'
RENAME_ANYTHING_ID = '5c110f9d-b996-4093-9be1-aeda9415a7cd'
MLG_ID = 'a4a6d304-ba25-4d0a-896f-640d09351df1'

MINECRAFT_GAME_ID = '27471'

ORI_FOLDER = Path("E:\SteamLibrary\steamapps\common\Ori DE")
EXP_FILE_NAME = ORI_FOLDER / "ExpNames.txt"
LOCAL_EXP_FILE_NAME = Path('current_exp_names.txt')
RANDO_SETTINGS_FILE_NAME = ORI_FOLDER / "RandomizerSettings.txt"
LOCAL_RANDO_SETTINGS_FILE_NAME = Path('current_rando_settings.txt')
PICKUP_NAMES_FILE_NAME = ORI_FOLDER / "PickupNames.txt"
LOCAL_PICKUP_NAMES_FILE_NAME = Path('current_pickup_names.txt')
CHATLOG_FOLDER = Path('chatlogs')
TTS_FOLDER = Path('tts_sounds')
BANS_FOLDER = Path('bans')
BAN_FILE = str(BANS_FOLDER / 'bans.txt')

ChatMessage = namedtuple('ChatMessage', ['user', 'message', 'command'])
Color = namedtuple('Color', ['r', 'g', 'b', 'a'])
MegaDisplay = namedtuple('MegaDisplay', ['height', 'width', 'size'])
PickupNameRule = namedtuple('PickupNameRule', ['pickup', 'new_name'])

class Bot:

    def __init__(self, chatlog_file, restream_link=None):
        envs = dotenv.dotenv_values()
        self.client_id = 'lil5xkerbfl7lsj2pk1qhvgsi8fro4'
        self.client_secret = envs['TWITCH_CLIENT_SECRET']
        self.pubsub_connection = None
        self.eventsub_id = None
        self.chat_connection = None
        self.conor_chat = None
        self.next_ping = datetime.now()
        self.tts = pyttsx3.init()
        self.tts.setProperty('volume', 1.5)
        self.tts.setProperty('rate', 150)
        self.num_tts_redemptions = 0
        self.num_tts_read = Value('i', 0)
        self.is_speaking = Value('b', False)
        self.tts_process = None
        self.next_reminder = datetime.now()
        self.chatlog_file = chatlog_file
        self.bot_chatlog_name = '####JMAL116_CHATBOT####'
        if restream_link is not None:
            self.do_reminder = True
            self.restream_link = restream_link
        else:
            self.do_reminder = False
            self.restream_link = None

        self.relic_emotes = [
            'CoolCat'
            ,'jmal11HideBash'
            ,'jmal11DustyStick'
            ,'jmal11GG'
            ,'PizzaTime'
            ,'Lechonk'
            ,'MrDestructoid'
            ,'BOP'
            ,'TwitchSings'
            ,'PixelBob'
            ,'PopCorn'
            ,'TheIlluminati'
            ,'DoritosChip'
            ,'OhMyDog'
            ,'SSSsss'
        ]


        #Get an app access token
        self.app_access_token = requests.post('https://id.twitch.tv/oauth2/token',
        params={
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'grant_type': 'client_credentials'
        }).json()['access_token']
        print('Successfully acquired app access token')

        #verify channel id
        self.channel_id = requests.get('https://api.twitch.tv/helix/users',
            headers=self._format_api_headers(),
            params={
                'login': 'jmal116'
            }
        ).json()['data'][0]['id']
        print('Successfully fetched channel id')

        # print('Paste code for the chatbot account:\n')
        # self.chatbot_token, _ = self.get_user_tokens()
        print('Paste code for the main channel:\n')
        self.user_token, self.refresh_token = self.get_user_tokens()
        self.chatbot_token = self.user_token

    def _format_api_headers(self, use_auth=False):
        default = {
            'Client-Id': self.client_id,
            'Authorization': f'Bearer {self.user_token if use_auth else self.app_access_token}',
            'Content-Type': 'application/json'
        }
        return default

    def get_user_tokens(self):
        webbrowser.open(r'https://id.twitch.tv/oauth2/authorize?client_id=lil5xkerbfl7lsj2pk1qhvgsi8fro4&response_type=code&redirect_uri=http%3A%2F%2Flocalhost&force_verify=false&scope=channel:read:redemptions%20channel:moderate%20chat:edit%20chat:read%20moderator:manage:banned_users%20channel:manage:redemptions')
        temp_code = input()
        resp = requests.post('https://id.twitch.tv/oauth2/token',
        params={
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'grant_type': 'authorization_code',
            'code': temp_code,
            'redirect_uri': 'http://localhost'
        }).json()
        return resp['access_token'], resp['refresh_token']

    async def connect_pubsub(self):
        '''
           Connecting to webSocket server
           websockets.client.connect returns a WebSocketClientProtocol, which is used to send and receive messages
        '''
        self.pubsub_connection = await websockets.client.connect('wss://eventsub.wss.twitch.tv/ws?keepalive_timeout_seconds=600')
        message = json.loads(await self.pubsub_connection.recv())
        self.eventsub_id = message['payload']['session']['id']
        event_response = requests.post('https://api.twitch.tv/helix/eventsub/subscriptions',
            headers=self._format_api_headers(use_auth=True),
            data=json.dumps({
                'type': 'channel.channel_points_custom_reward_redemption.add',
                'version': 1,
                'condition': {'broadcaster_user_id': self.channel_id},
                'transport': {
                    'method': 'websocket',
                    'session_id': self.eventsub_id
                }
            })
        ).json()
        # print(event_response)
        print('event sub connection established')

    async def connect_chatbot(self):
        self.chat_connection = await websockets.client.connect('wss://irc-ws.chat.twitch.tv:443')
        if self.chat_connection.open:
            print('chatbot connection established.')
            await self.send_irc(f'PASS oauth:{self.chatbot_token}', self.chat_connection)
            await self.recieve_irc(self.chat_connection)
            await self.send_irc('NICK therealmrspancakes', self.chat_connection)
            await self.recieve_irc(self.chat_connection)
            await self.send_irc('JOIN #jmal116', self.chat_connection)

    async def connect_command(self):
        self.command_connection = await websockets.client.connect('wss://irc-ws.chat.twitch.tv:443')
        if self.command_connection.open:
            print('command connection established.')
            await self.send_irc(f'PASS oauth:{self.user_token}', self.command_connection)
            await self.recieve_irc(self.command_connection)
            await self.send_irc('NICK jmal116', self.command_connection)
            await self.recieve_irc(self.command_connection)
            await self.send_irc('JOIN #jmal116', self.command_connection)

    async def connect_conor(self):
        self.conor_chat = await websockets.client.connect('wss://irc-ws.chat.twitch.tv:443')
        if self.conor_chat.open:
            print('conor connection established.')
            await self.send_irc(f'PASS oauth:{self.user_token}', self.conor_chat)
            await self.recieve_irc(self.conor_chat)
            await self.send_irc('NICK jmal116', self.conor_chat)
            await self.recieve_irc(self.conor_chat)
            await self.send_irc('JOIN #wespr_', self.conor_chat)

    async def send_pubsub(self, message):
        '''Sending message to webSocket server'''
        json_message = json.dumps(message)
        # print(f'Sending to pubsub: {message}')
        try:
            await self.pubsub_connection.send(json_message)
        except websockets.exceptions.ConnectionClosed:
            print('Connection with pubsub closed, retrying')
            await self.connect_pubsub()
        

    async def receive_pubsub(self):
        '''Receiving all server messages and handling them'''
        try:
            message = json.loads(await asyncio.wait_for(self.pubsub_connection.recv(), 1/60))
            # print(f'Received message from pubsub: {message}')
            message_type = message['metadata']['message_type']
            if message_type == 'session_reconnect':
                print('pubsub reconnect message recieved, doing it')
                old_conn = self.pubsub_connection
                new_url = message['payload']['session']['reconnect_url']
                self.pubsub_connection = await websockets.client.connect(new_url)
                message = json.loads(await self.pubsub_connection.recv())
                self.eventsub_id = message['payload']['session']['id']
                old_conn.close()
            if message_type == 'notification':
                # print(message)
                await self.process_redemption(message)
        except asyncio.exceptions.TimeoutError:
            return
        except websockets.exceptions.ConnectionClosed:
            print('Connection with pubsub server closed, retrying')
            await self.connect_pubsub()

    async def send_irc(self, message, connection):
        # print(f'< {message}')
        try:
            await connection.send(f'{message}')
        except websockets.exceptions.ConnectionClosed:
            print('Connection with IRC server closed, retrying')
            await self.connect_chatbot()
            await self.connect_command()

    async def recieve_irc(self, connection, parse_message=False):
        try:
            message = await asyncio.wait_for(connection.recv(), 1/60)
            message = message.strip()
            # print(f'> {message}')
            if message[:4] == 'PING':
                await self.send_irc('PONG', connection)
            elif parse_message:
                parsed = self.parse_chat(message)
                if not parsed:
                    # this shouldn't ever happen, but it probably will at some point because I put ~2 minutes of thought into this solution
                    return
                self.log_chat_message(parsed)
                if parsed.command:
                    await self.process_chat_command(parsed)
                else: 
                    await self.process_plain_chat(parsed)
                
        except asyncio.exceptions.TimeoutError:
            return
        except websockets.exceptions.ConnectionClosed:
            print('Connection with IRC server closed, retrying')
            await self.connect_chatbot()
            await self.connect_command()

    async def send_chat_message(self, message):
        self.log_chat_message(ChatMessage(self.bot_chatlog_name, message, False))
        await self.send_irc(f'PRIVMSG #jmal116 :{message}', self.chat_connection)

    async def send_conor_message(self, message):
        await self.send_irc(f'PRIVMSG #wespr_ :{message}', self.conor_chat)

    async def send_command(self, cmd):
        await self.send_irc(f'PRIVMSG #jmal116 :{cmd}', self.command_connection)

    def parse_chat(self, msg):
        result = re.match(r'^:(.*?)!\1@\1.tmi.twitch.tv PRIVMSG #jmal116 :(.*?)$', msg)
        if result:
            user = result[1]
            message = result[2]
            command = (re.match(r'!([^\W]*)', message) or {1: None})[1]
            return ChatMessage(user, message, command)
        return None

    async def process_chat_command(self, message):
        if self.do_reminder:
            return
        cmd = message.command
        if cmd == 'thonk':
            await self.send_chat_message('⠀⠰⡿⠿⠛⠛⠻⠿⣷')
            await self.send_chat_message('⠀⠀⠀⠀⠀⠀⣀⣄⡀⠀⠀⠀⠀⢀⣀⣀⣤⣄⣀⡀')
            await self.send_chat_message('⠀⠀⠀⠀⠀⢸⣿⣿⣷⠀⠀⠀⠀⠛⠛⣿⣿⣿⡛⠿⠷')
            await self.send_chat_message('⠀⠀⠀⠀⠀⠘⠿⠿⠋⠀⠀⠀⠀⠀⠀⣿⣿⣿⠇')
            await self.send_chat_message('⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠉⠁')
            await self.send_chat_message('⠀⠀⠀⠀⣿⣷⣄⠀⢶⣶⣷⣶⣶⣤⣀')
            await self.send_chat_message('⠀⠀⠀⠀⣿⣿⣿⠀⠀⠀⠀⠀⠈⠙⠻⠗')
            await self.send_chat_message('⠀⠀⠀⣰⣿⣿⣿⠀⠀⠀⠀⢀⣀⣠⣤⣴⣶⡄')
            await self.send_chat_message('⠀⣠⣾⣿⣿⣿⣥⣶⣶⣿⣿⣿⣿⣿⠿⠿⠛⠃')
            await self.send_chat_message('⢰⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡄')
            await self.send_chat_message('⢸⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⡁')
            await self.send_chat_message('⠈⢿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⠁')
            await self.send_chat_message('⠀⠀⠛⢿⣿⣿⣿⣿⣿⣿⡿⠟')
            await self.send_chat_message('⠀⠀⠀⠀⠀⠉⠉⠉')
        elif cmd == 'seed':
            await self.send_current_seed()
        elif cmd == 'relic':
            await self.send_relic_get_chat()
        else:
            responses = {
                'furnace': r'https://www.twitch.tv/videos/452470158',
                'youtube': r'Youtube: https://www.youtube.com/@jmal116    Vods: https://www.youtube.com/@Jmal116Vods',
                'expnames': r'https://github.com/jmal116/twitch-bot/blob/master/current_exp_names.txt',
                'xpnames': r'https://github.com/jmal116/twitch-bot/blob/master/current_exp_names.txt',
                'worstseed': r'https://orirando.com/?param_id=5142336589791232', # Required logical progression: cjump + climb + glide + stomp + sunstone -> clean water in L2 -> base in swamp swim -> WV MS7, with 8 available mapstones. Notable mapstones include vanilla SS, forlorn escape, LGLS, VLS, DG underwater energy door 
                'badseeds': r'https://orirando.com/?param_id=5142336589791232' r'https://orirando.com/?param_id=5113274911686656 https://orirando.com/?param_id=6260102851985408 https://orirando.com/?param_id=5120055155097600',
                'readme': r'https://github.com/jmal116/twitch-bot/blob/master/README.md',
                'info': r'https://github.com/jmal116/twitch-bot/blob/master/README.md',
                'redemptions': r'https://github.com/jmal116/twitch-bot/blob/master/README.md',
                'help': r'https://github.com/jmal116/twitch-bot/blob/master/README.md',
                'rewards': r'https://github.com/jmal116/twitch-bot/blob/master/README.md',
            }
            to_send = responses.get(cmd, None)
            if to_send is not None:
                await self.send_chat_message(to_send)

    async def send_relic_get_chat(self):
        chosen = random.choice(self.relic_emotes)
        composed = f' {chosen} '.join('RELICGET')
        await self.send_chat_message(f'{chosen} {composed} {chosen}')

    async def send_current_seed(self):
        with open('./current_seed.txt') as file:
            url = file.readline()
        await self.send_chat_message(url)

    async def process_plain_chat(self, message: ChatMessage):
        if self.should_auto_ban(message):
            self.log_chat_message(ChatMessage(self.bot_chatlog_name, f'AUTO BANNING {message.user}', False))
            await self.ban_user(message.user, should_unban=False)
            return
        if self.do_reminder:
            return
        if "so brave" in message.message.lower():
            await self.send_chat_message('So soggy!')
        if "bad water" in message.message.lower():
            await self.send_chat_message('Sad water!')
        if self.is_relic_chat(message):
            await self.send_relic_get_chat()

    def should_auto_ban(self, message: ChatMessage):
        if 'boostprox.online' in message.message.replace(' ', ''): return True
        if 'streamboo.live' in message.message.replace(' ', ''): return True
        if 'streamboo.com' in message.message.replace(' ', ''): return True
        try:
            is_unicode = not all(ord(c) < 128 for c in message.message)
            return ('.com' in message.message or '.ru' in message.message or '.net' in message.message) and is_unicode
        except Exception as e:
            self.log_error_message(f'{e.__class__} deciding to ban a user, you should look at that')
    
    def log_chat_message(self, message: ChatMessage):
        try:
            with open(self.chatlog_file, 'a', encoding='utf-8') as file:
                file.write(f'{datetime.now().strftime("%H:%M:%S")} {message.user}: {message.message}\n')
        except:
            with open(self.chatlog_file, 'a', encoding='utf-8') as file:
                file.write(f'{datetime.now().strftime("%H:%M:%S")} ERROR LOGGING MESSAGE\n')

    def log_error_message(self, message: str):
        with open(self.chatlog_file, 'a', encoding='utf-8') as file:
            file.write(f'{datetime.now().strftime("%H:%M:%S")} ERROR!!!! {message}\n')

    def is_relic_chat(self, message: ChatMessage):
        chosen = None
        for emote in self.relic_emotes:
            if emote in message.message:
                chosen = emote
                break
        if chosen is None:
            return False
        
        reduced: str = message.message.replace(chosen, '')
        reduced = reduced.replace(' ', '')
        return reduced.upper() == 'RELICGET'

    def throw_on_ground(self):
        game_id =  requests.get('https://api.twitch.tv/helix/channels',
            headers=self._format_api_headers(),
            params={
                'broadcaster_id': self.channel_id
            }
        ).json()['data'][0]['game_id']
        Process(target=throw_on_ground_helper, args=(game_id == MINECRAFT_GAME_ID,)).start()

    def add_exp_name(self, name):
        with open(LOCAL_EXP_FILE_NAME, 'a') as file:
            file.write(f'{name}\n') 
        shutil.copyfile(LOCAL_EXP_FILE_NAME, EXP_FILE_NAME)

    async def remove_exp_name(self, name: str, redemption_id, username):
        name_comp = name.upper().strip()
        with open(LOCAL_EXP_FILE_NAME, 'r') as file:
            lines = file.readlines()
        lines_comp = [line.upper().strip() for line in lines]
        if name_comp in lines_comp:
            with open(LOCAL_EXP_FILE_NAME, 'w') as file:
                for line, line_comp in zip(lines, lines_comp):
                    if name_comp != line_comp:
                        file.write(line)
            shutil.copyfile(LOCAL_EXP_FILE_NAME, EXP_FILE_NAME)
            is_complete = True
        else:
            is_complete = False

        self.complete_redemption(redemption_id, REMOVE_EXP_ID, not is_complete)
        if not is_complete:
            await self.send_chat_message(f'@{username} that experience name isn\'t in the list!')

    def _parse_color(self, input: str):
        # try parsing RBGA first
        input_pieces = input.split(',')
        valid = False
        if len(input_pieces) == 3: input_pieces.append(255)
        if len(input_pieces) == 4:
            try:
                r = int(input_pieces[0])
                g = int(input_pieces[1])
                b = int(input_pieces[2])
                a = int(input_pieces[3])
                valid = True
            except ValueError:
                pass
        
        # try parsing hex next
        if not valid:
            input = input.strip().strip('#')
            input = input if len(input) == 8 else input+'ff'
            if len(input) == 8:
                try:
                    r = int(input[0:2], 16)
                    g = int(input[2:4], 16)
                    b = int(input[4:6], 16)
                    a = int(input[6:8], 16)
                    valid = True
                except ValueError:
                    pass

        # Make sure values are valid range
        if valid:
            for val in (r, g, b, a):
                valid = False if val < 0 or val > 255 else valid

        if valid:
            return Color(r, g, b, a)
        else:
            return None

    def change_rando_setting(self, setting_name, new_value):
        """Update the local settings file and the real game settings file"""
        if not _edit_setting_line(LOCAL_RANDO_SETTINGS_FILE_NAME, setting_name, new_value):
            return False
        return _edit_setting_line(RANDO_SETTINGS_FILE_NAME, setting_name, new_value)
    
    async def change_color_setting(self, setting_name, user_input, username, event_id, reward_id):
        color = self._parse_color(user_input)
        # print(f'color: {color}')
        if color is None:
            await self.send_chat_message(f'@{username} That\'s not a valid color! See https://github.com/jmal116/twitch-bot/blob/master/README.md#change-pickup-background-color')
            self.complete_redemption(event_id, reward_id, True)
            return
        new_val = f"{color.r}, {color.g}, {color.b}, {color.a}"
        if self.change_rando_setting(setting_name, new_val):
            self.complete_redemption(event_id, reward_id, False)
            return
        
    def _parse_mega_display(self, user_input: str):
        pieces = user_input.split(',')
        if len(pieces) != 3:
            return None, "Input must contain 3 numbers"
        try:
            height = float(pieces[0])
            width = float(pieces[1])
            size = float(pieces[2])
        except ValueError:
            return None, "Inputs must all be numbers"
        if size < 0.2 or size > 2.0:
            return None, "Size must be between 0.2 and 2.0"
        return MegaDisplay(height, width, size), None
        
        
    async def change_mega_health_display(self, user_input, username, event_id, reward_id):
        values, error = self._parse_mega_display(user_input)
        if error is not None:
            await self.send_chat_message(f'@{username} That\'s not valid input! {error}. See https://github.com/jmal116/twitch-bot/blob/master/README.md#change-mega-healthenergy-display')
            self.complete_redemption(event_id, reward_id, True)
            return
        worked = self.change_rando_setting('Temp Row Spacing', values.height)
        worked = worked and self.change_rando_setting('Temp Row Horizontal Offset', values.width)
        worked = worked and self.change_rando_setting('Temp Row Scale', values.size)
        if worked:
            self.complete_redemption(event_id, reward_id, False)
        else:
            await self.send_chat_message(f'@{username} Something went wrong, I should probably look into that!')
            self.complete_redemption(event_id, reward_id, True)

    def _parse_pickup_type(self, pickup: str) -> tuple[str, str]:
        # Warp tips use a different format from everything else so they need to go first
        allowed_tips = {
            'WARPTIPEXPERIENCED': 'WarpTipExperienced',
            'WARPTIPENCOURAGING': 'WarpTipEncouraging'
        }
        if pickup.upper() in allowed_tips:
            return allowed_tips[pickup.upper()], None
        if pickup.upper() == 'WARPTIPNEWPLAYER':
            return None, "I do not have the new player tips enabled."

        # And now for all the normal ones
        pickup_pieces = pickup.split('|')
        if len(pickup_pieces) !=2:
            return None, "You must use the format <CODE>|<ID>=<COUNT>: <NAME>"
        prefix = pickup_pieces[0].strip().upper()

        id_pieces = pickup_pieces[1].split('=')
        if len(id_pieces) == 2:
            id = id_pieces[0].strip()
            count = id_pieces[1].strip()
        elif len(id_pieces) == 1:
            id = id_pieces[0].strip()
            count = None
        else:
            return None, "You must use the format <CODE>|<ID>=<COUNT>: <NAME>"
        if id == '' or count == '':
            return None, "Missing pickup ID or count"
        if count is not None:
            try:
                int(count)
            except:
                return None, "Pickup count must be a number"

        # Make sure prefix is supported and expected
        allowed_prefixes = [
            'HC',
            'EC',
            'AC',
            'KS',
            'MS',
            'EX',
            'SK',
            'EV',
            'TP',
            'RB',
            'WT',
            'TW',
            'EN'
        ]
        if prefix not in allowed_prefixes:
            return None, f"{prefix} is not a supported code"

        # Special prefixes that can only have * as an ID
        star_prefixes = [
            'TW',
        ]
        if prefix in star_prefixes and id != '*':
            return None, f"{prefix} pickups must use * as the ID"
        
        # static prefixes can only be ID 1
        static_prefixes = [
            'KS',
            'MS',
            'HC',
            'EC'
        ]
        if prefix in static_prefixes:
            if id != '1':
                return None, f"{prefix} pickups must use 1 as the ID"

        # If countable item, then it may have a count, otherwise count is invalid
        countable_prefixes = [
            'KS',
            'MS',
            'HC',
            'EC',
            'RB'
        ]
        if prefix not in countable_prefixes and count is not None:
                return None, f"{prefix} pickups do not support the count parameter"

        if prefix in countable_prefixes:
            range_list = count.split('-')
            if len(range_list) == 2:
                range_low = range_list[0]
                range_high = range_list[1]
            else:
                return None, f"Count parameter must have 1 or 2 values"

            try:
                range_low = int(range_low)
                range_high = int(range_high)
            except ValueError:
                return None, f"count values must be numbers"
            
            if range_low < 1 or range_high < 1 or range_low >= range_high:
                return None, f"count range is impossible"

        # Experience pickups must have a numeric ID or range
        if prefix == 'EX':
            range_list = id.split('-')
            if len(range_list) == 2:
                range_low = range_list[0]
                range_high = range_list[1]
            elif len(range_list) == 1:
                range_low = range_list[0]
                range_high = 1E20 # I dare someone to put a bigger number than this
            else:
                return None, f"Too many EX values provided"

            try:
                range_low = int(range_low)
                range_high = int(range_high)
            except ValueError:
                return None, f"EX values must be numbers"
            
            if range_low < 1 or range_high < 1 or range_low >= range_high:
                return None, f"EX range is impossible"

            if range_high - range_low > 20 and range_high != 1E20:
                return None, f"EX range is too large, maximum range is 20"

        # Skills must actually exist in the game
        allowed_skills = [
            '0', # Bash
            '2', # Charge Flame
            '3', # Wall Jump
            '4', # Stomp
            '5', # Double Jump
            '8', # Change Jump
            '12', # Climb
            '14', # Glide
            '15', # Spirit Flame
            '50', # Dash
            '51' # Grenade
        ]
        if prefix == 'SK':
            if id not in allowed_skills:
                return None, f"SK|{id} is not a valid skill"

        # Events must actually exist in the game
        allowed_events = [
            '0', # Water Vein
            '1', # Clean Water
            '2', # Gumon Seal
            '3', # Wind Restored
            '4', # Sunstone
            '5' # Warmth Returned
        ]
        if prefix == 'EV':
            if id not in allowed_events:
                return None, f"EV|{id} is not a valid world event"

        # TPs must actually exist in the game
        allowed_tps = [
            'GLADES',
            'GROVE',
            'SWAMP',
            'GROTTO',
            'GINSO',
            'VALLEY',
            'FORLORN',
            'SORROW',
            'HORU',
            'BLACKROOT'
        ]
        if prefix == 'TP':
            if id.upper() not in allowed_tps:
                return None, f"TP|{id} is not a valid teleporter"
            id = id.title()

        # Relics must actually exist in the game
        allowed_relics = [
            'GLADES',
            'GROVE',
            'SWAMP',
            'GROTTO',
            'GINSO',
            'VALLEY',
            'FORLORN',
            'SORROW',
            'HORU',
            'BLACKROOT',
            'MISTY'
        ]
        if prefix == 'WT':
            if id.upper() not in allowed_relics:
                return None, f"WT|{id} is not a valid relic"
            id = id.title()

        # RBs must be a number, I don't feel like doing any more validation than that
        if prefix == 'RB':
            try:
                id = int(id)
            except ValueError:
                return None, "RB ID must be a number"

        allowed_entrances = [
            '522,1', # Ginso Inner Door
            '-717,-408', # Forlorn Inner Door
            '68,169', # Horu Inner Door
            '-24,369', # L1 Inner Door
            '-13,301', # L2 Inner Door
            '-28,244', # L3 Inner Door
            '-12,188', # L4 Inner Door
            '163,266', # R2 Inner Door
            '171,218', # R3 Inner Door
            '144,151', # R4 Inner Door
            '-242,489', # Horu Escape Inner Door
            '527,-43', # Ginso Outer Door
            '-668,-246', # Forlorn Outer Door
            '-78,2', # Horu Outer Door
            '20,371', # L1 Outer Door
            '13,293', # L2 Outer Door
            '18,248', # L3 Outer Door
            '14,191', # L4 Outer Door
            '128,288', # R2 Outer Door
            '126,245', # R3 Outer Door
            '126,196', # R4 Outer Door
            '18,100', # Horu Escape Outer Door
            '125,382', # R1 Outer Door
            '153,413', # R1 Inner Door
        ]
        if prefix == 'EN':
            id_pieces = id.split(',')
            if len(id_pieces) != 2:
                return None, "Entrance coordinates must be 2 numbers"
            try:
                x = int(id_pieces[0])
                y = int(id_pieces[1])
            except ValueError:
                return None, "Entrance coordinates must be 2 numbers"
            coords = f'{x},{y}'
            if coords not in allowed_entrances:
                return None, "Entrance coordinates do not correspond to any door"
        
        # All done :)
        if count is not None:
            return f'{prefix}|{id}={count}', None
        else:
            return f'{prefix}|{id}', None

    def _parse_pickup_rename_rule(self, user_input: str) -> tuple[PickupNameRule, str]:
        if ':' not in user_input:
            return None, "You must use the format <CODE>|<ID>=<COUNT>: <NAME>"
        pickup = user_input[:user_input.index(':')].strip()
        new_name = user_input[user_input.index(':')+1:].strip()
        if pickup == '' or new_name == '':
            return None, "You must use the format <CODE>|<ID>=<COUNT>: <NAME>"

        pickup, error = self._parse_pickup_type(pickup)
        if error is not None:
            return None, error

        pipes = new_name.count('|')
        escaped_pipes = new_name.count('\|')
        if pipes != escaped_pipes:
            return None, r'"|" is a special character, use "\|" to include one in the pickup name'

        return PickupNameRule(pickup, new_name), None
        

    async def process_pickup_rename(self, user_input, username, event_id, reward_id):
        parsed_input, error = self._parse_pickup_rename_rule(user_input)
        if error is not None:
            await self.send_chat_message(f'@{username} That pickup rule is invalid. {error}')
            self.complete_redemption(event_id, reward_id, True)
            return
        
        try:
            with open(LOCAL_PICKUP_NAMES_FILE_NAME, 'r') as file:
                lines = file.readlines()
            with open(LOCAL_PICKUP_NAMES_FILE_NAME, 'w') as file:
                found = False
                for line in lines:
                    current_pickup = line.split(':')[0]
                    if current_pickup == parsed_input.pickup:
                        found = True
                        file.write(f"{line.strip()} | {parsed_input.new_name}\n")
                    else:
                        file.write(line)
                if not found:
                    file.write(f'{parsed_input.pickup}: {parsed_input.new_name}\n')
            shutil.copyfile(LOCAL_PICKUP_NAMES_FILE_NAME, PICKUP_NAMES_FILE_NAME)
        except:
            await self.send_chat_message(f'@{username} Something went wrong, I should probably look into that!')
            self.complete_redemption(event_id, reward_id, True)
            return

        self.complete_redemption(event_id, reward_id, False)

    def complete_redemption(self, redemption_id, reward_id, should_refund):
        """Either marks the reward as fulfilled, or refunds points if it couldn't be completed"""
        resp = requests.patch(r'https://api.twitch.tv/helix/channel_points/custom_rewards/redemptions',          
            headers=self._format_api_headers(use_auth=True),
            params={
                'broadcaster_id': self.channel_id,
                'id': redemption_id,
                'reward_id': reward_id
            },
            json= {
                'status': 'CANCELED' if should_refund else 'FULFILLED'
            }
        )
        # print(resp.json())
        return resp

    async def process_redemption(self, response):
        if self.do_reminder:
            return
        event = response['payload']['event']
        reward_id = event['reward']['id']
        user_id = event['user_id']
        username = event['user_name']
        reward_name = event['reward']['title']
        user_input = event.get('user_input', '')
        self.log_chat_message(ChatMessage(self.bot_chatlog_name, f'REDEMPTION - user: {username}, reward: {reward_name}, input: {user_input}', False))

        if reward_id == TTS_REWARD_ID:
            text = user_input
            self.tts.save_to_file(text, f'{str(TTS_FOLDER)}\\tts-{self.num_tts_redemptions}.wav')
            self.tts.runAndWait()
            self.num_tts_redemptions += 1
        elif reward_id == QUACK_ID:
            play_sound_effect('quack')
        elif reward_id == BIG_QUACK_ID:
            play_sound_effect('many_quack')
        elif reward_id == GOT_EM_ID:
            play_sound_effect('gotem')
        elif reward_id == WHOMSTDVE_ID:
            play_sound_effect('whomstdve')
        elif reward_id == MLG_ID:
            play_sound_effect('airhorn')
        elif reward_id == BAN_REWARD_ID:
            await self.ban_user(username, user_id)
            play_sound_effect('coffin_dance')
        elif reward_id == GROUND_REWARD_ID:
            self.throw_on_ground()
        elif reward_id == VINE_BOOM_REWARD_ID:
            Process(target=random_vine_boom, args=(random.randint(60, 5*60),)).start()
        elif reward_id == CHRISTMAS_ID:
            if random.choice([1, 0]) == 1:
                play_sound_effect('defy_gravity')
            else:
                play_sound_effect('mariah_carey')
        elif reward_id == ADD_EXP_ID:
            self.add_exp_name(user_input)
        elif reward_id == REMOVE_EXP_ID:
            await self.remove_exp_name(user_input, event['id'], username)
        elif reward_id == PICKUP_BG_COLOR_ID:
            await self.change_color_setting('Pickup Message Background Color', user_input, username, event['id'], reward_id)
        elif reward_id == MW_PICKUP_BG_COLOR_ID:
            await self.change_color_setting('Multiworld Outbound Message Background Color', user_input, username, event['id'], reward_id)
        elif reward_id == MEGA_HEALTH_DISPLAY_ID:
            await self.change_mega_health_display(user_input, username, event['id'], reward_id)
        elif reward_id == RENAME_ANYTHING_ID:
            await self.process_pickup_rename(user_input, username, event['id'], reward_id)
        
    def tts_sound_check(self):
        files = os.listdir(str(TTS_FOLDER))
        if files and not self.is_speaking.value:
            self.is_speaking.value = True
            self.tts_process = Process(target=play_next_tts, args=(self.num_tts_read, self.is_speaking))
            self.tts_process.start()
            
    async def ban_user(self, username, user_id=None, should_unban=True):
        reasons = [
            '@{username} has chosen death. Good riddance. ¯\_(ツ)_/¯',
            '@{username} girlbossed too close to the sun',
            'Was it really worth it, @{username}?',
            '@{username} played stupid games and won stupid prizes',
            '@{username} failed the FitnessGram™ Pacer Test',
        ]
        reason = random.choice(reasons).format(username=username)
        if should_unban: await self.send_chat_message(reason)

        if user_id is None:
            user_id = requests.get('https://api.twitch.tv/helix/users',
                headers=self._format_api_headers(),
                params={
                    'login': username
                }
            ).json()['data'][0]['id']
        # print(f'username: {username}, user_id: {user_id}')

        resp = requests.post(r'https://api.twitch.tv/helix/moderation/bans',          
            headers=self._format_api_headers(use_auth=True),
            params={
                'broadcaster_id': self.channel_id,
                'moderator_id': self.channel_id
            },
            json= {
                'data': {
                    'user_id': user_id,
                    'reason': reason
                }
            }
        )
        # print(resp.json())
        if should_unban:
            with open(BAN_FILE, 'a') as file:
                file.write(f'{user_id}\n')

    async def unban_users(self):
        with open(BAN_FILE) as file:
            for user_id in file:
                user_id = user_id.strip()
                resp = requests.delete(r'https://api.twitch.tv/helix/moderation/bans',
                    headers=self._format_api_headers(use_auth=True),
                    params={
                        'broadcaster_id': self.channel_id,
                        'moderator_id': self.channel_id,
                        'user_id': user_id
                    }
                )
        os.remove(BAN_FILE)
        with open(BAN_FILE, 'w') as _:
            pass

    async def create_channel_reward(self, title, cost):
        """Twitch only lets the bot mark a reward as complete if the bot
        was the one that created the reward, for mystical reasons"""
        resp = requests.post(r'https://api.twitch.tv/helix/channel_points/custom_rewards',
            headers=self._format_api_headers(use_auth=True),
            params={
                'broadcaster_id': self.channel_id
            },
            json={
                'title': title,
                'cost': cost
            }
        )
        print(resp.json())

    async def check_reminder(self):
        if self.do_reminder and self.next_reminder < datetime.now():
            await self.send_chat_message(rf"This game is part of the doubles tournament. I'm not reading chat, have my mic turned off, and have disabled all channel rewards and chatbot features. Watch the race with commentary: {self.restream_link}")
            self.next_reminder = datetime.now() + timedelta(minutes=5)


    async def loop(self):
        while True:
            await self.receive_pubsub()
            await self.recieve_irc(self.command_connection)
            await self.recieve_irc(self.conor_chat)
            await self.recieve_irc(self.chat_connection, True)
            await self.check_reminder()
            self.tts_sound_check()

def throw_on_ground_helper(throw):
    play_sound_effect('ground')
    if throw:
        time.sleep(1.2)
        keyboard.send('t')

def random_vine_boom(delay):
    time.sleep(delay)
    play_sound_effect('vine_boom')

def play_sound_effect(filename):
    sound_file = f'sound_effects\\{filename}.wav'
    Process(target=playsound.playsound, args=(sound_file,)).start()

def play_next_tts(num_tts_read, is_speaking):
    next_file = f'{str(TTS_FOLDER)}\\tts-{num_tts_read.value}.wav'
    while is_speaking.value:
        try:
            playsound.playsound(next_file)
            num_tts_read.value += 1
            is_speaking.value = False
            return
        except playsound.PlaysoundException:
            continue

def keyboard_break(bot):
    print('Skipping')
    try:
        bot.sound_process.terminate()
        bot.num_tts_read.value += 1
        bot.is_speaking.value = False
    except Exception:
        print('Nothing to skip')

def fuck_with_conor(bot: Bot):
    # pool = [
    #     'uwu',
    #     '🤔',
    #     '( ´･･)ﾉ(._.`)',
    #     '(ﾉ◕ヮ◕)ﾉ*:･ﾟ✧',
    #     '(⌐■_■)',
    #     '( •_•)>⌐■-■',
    #     '( ͡°( ͡° ͜ʖ( ͡° ͜ʖ ͡°)ʖ ͡°) ͡°)',
    #     '¯\_(ツ)_/¯',
    #     '¯\_( ͡° ͜ʖ ͡°)_/¯',
    #     "What the fuck did you just fucking say about me, you little bitch? I'll have you know I graduated top of my class in the Navy Seals, and I've been involved in numerous secret raids on Al-Quaeda, and I have over 300 confirmed kills. I am trained in gorilla warfare and I'm the top sniper in the entire US armed forces. You are nothing to me but just another target. I will wipe you the fuck out with precision the likes of which has never been seen before on this Earth, mark my fucking words. You thi",
    #     'The FitnessGram™ Pacer Test is a multistage aerobic capacity test that progressively gets more difficult as it continues. The 20 meter pacer test will begin in 30 seconds. Line up at the start. The running speed starts slowly, but gets faster each minute after you hear this signal. [beep] A single lap should be completed each time you hear this sound. [ding] Remember to run in a straight line, and run as long as possible. The second time you fail to complete a lap before the sound, your test is over. The test will begin on the word start. On your mark, get ready, start.',
    #     'O-oooooooooo AAAAE-A-A-I-A-U- JO-oooooooooooo AAE-O-A-A-U-U-A- E-eee-ee-eee AAAAE-A-E-I-E-A-JO-ooo-oo-oo-oo EEEEO-A-AAA-AAAA',
    #     "I'm the Scatman Ski-bi dibby dib yo da dub dub Yo da dub dub Ski-bi dibby dib yo da dub dub Yo da dub dub (I'm the Scatman) Ski-bi dibby dib yo da dub dub Yo da dub dub Ski-bi dibby dib yo da dub dub Yo da dub dub Ba-da-ba-da-ba-be bop bop bodda bope Bop ba bodda bope Be bop ba bodda bope Bop ba bodda Ba-da-ba-da-ba-be bop ba bodda bope Bop ba bodda bope Be bop ba bodda bope Bop ba bodda bope Ski-bi dibby dib yo da dub dub",
    #     'Good luck on your rando!',
    #     'jmal11HideBashS',
    # ]
    # choice = random.choice(pool)
    # asyncio.run(bot.send_conor_message(choice[:500]))
    # asyncio.run(bot.send_chat_message(f'Sending message to wespr_: {choice}'[:500]))
    asyncio.run(bot.send_chat_message(r'https://www.tsa.gov/travel/security-screening/whatcanibring/items/live-lobster'))

def _edit_setting_line(file_name, setting_name, new_value):
    try:
        with open(file_name, 'r') as file:
            lines = file.readlines()
        found = False
        with open(file_name, 'w') as file:
            for line in lines:
                setting = line.split(':')[0]
                if setting == setting_name:
                    found = True
                    file.write(f"{setting_name}: {new_value}\n")
                else:
                    file.write(line)
    except:
        return False
    return found

async def main():
    if len(sys.argv) == 1:
        link = None
    else:
        link = sys.argv[1]

    # chatlog maintenance
    now_obj = datetime.now()
    now = now_obj.strftime('%Y%m%d%H%M%S')
    prefix_len = len(str(CHATLOG_FOLDER)) + 1
    for file in glob.glob(str(CHATLOG_FOLDER / '*.txt')):
        log_date = file[prefix_len : prefix_len + 14]
        log_date = datetime.strptime(log_date, '%Y%m%d%H%M%S')
        if (now_obj - log_date).days > 14:
            os.remove(file)
    chatlog_file = f'chatlogs\\{now}.txt'
    if not os.path.isfile(chatlog_file):
        with open(chatlog_file, 'w') as _:
            pass

    # sanity check
    if not EXP_FILE_NAME.exists():
        raise Exception('ExpNames file not found, make sure directory didn\'t change through some unknown black magic')
    shutil.copyfile(LOCAL_EXP_FILE_NAME, EXP_FILE_NAME)

    # Initialize pickup names to match whatever is currently in local file
    if not LOCAL_PICKUP_NAMES_FILE_NAME.exists():
        raise Exception('PickupsNames file not found, make sure directory didn\'t change through some unknown black magic')
    shutil.copyfile(LOCAL_PICKUP_NAMES_FILE_NAME, PICKUP_NAMES_FILE_NAME)

    # Initialize in game settings to match whatever is currently in local file
    with open(LOCAL_RANDO_SETTINGS_FILE_NAME, 'r') as file:
        lines = file.readlines()
        for line in lines:
            if line[:2] == '//' or ':' not in line: continue
            name, val = line.split(':')
            _edit_setting_line(RANDO_SETTINGS_FILE_NAME, name.strip(), val.strip())


    # The real stuff
    client = Bot(chatlog_file=chatlog_file, restream_link=link)
    keyboard.add_hotkey('ctrl+alt+1', lambda: keyboard_break(client))
    keyboard.add_hotkey('ctrl+alt+backspace', lambda: fuck_with_conor(client))
    await client.connect_pubsub()
    await client.connect_chatbot()
    await client.connect_command()
    await client.connect_conor()
    await client.unban_users()
    # await client.create_channel_reward('Rename ANY pickup', 200)
    await client.loop()

if __name__ == "__main__":
    if not os.path.isdir(str(TTS_FOLDER)):
        os.mkdir(str(TTS_FOLDER))
    if not os.path.isdir(str(BANS_FOLDER)):
        os.mkdir(str(BANS_FOLDER))
    if not os.path.isdir(str(CHATLOG_FOLDER)):
        os.mkdir(str(CHATLOG_FOLDER))
    if not os.path.isfile(BAN_FILE):
        with open(BAN_FILE, 'w') as _:
            pass
    for name in os.listdir(str(TTS_FOLDER)):
        os.remove(str(TTS_FOLDER / name))
    asyncio.run(main())
