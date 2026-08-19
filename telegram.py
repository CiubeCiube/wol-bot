import telebot
from ping3 import ping

import config
from network import handleWoL
from whitelist import whitelist

auth = False

def checkPerms(bot, chatID):
  global auth
  if not auth:
    bot.send_message(
      chatID,
      "User not authorized"
    )
    return -1

def runBot():
  bot = telebot.TeleBot(config.token)

  pendingText = {}

  @bot.message_handler(commands=['start'])
  def start(message):
    global auth
    chatID = message.chat.id

    if whitelist.load() != 0:
      bot.send_message(
        chatID,
        "Error while loading whitelist"
      )
      return 1;

    username = message.from_user.username
    if whitelist.find(username) == True:
      auth = True

    checkPerms(bot, chatID)
    
    configLoaded = config.load();
    sent = bot.reply_to(message, "Hello there, I am PocketWoLBot.\nFrom now on any sent message will send a WoL packet\nDeveloped by @CiubeCiube");
    if configLoaded["ip"]:
      bot.send_message(
        chatID, 
        f"restored IP address: {config.ipAddress}"
      )

    if configLoaded["mac"]:
      bot.send_message(
        chatID,
        f"restored MAC address: {config.macAddress}"
      )
    else:
      bot.send_message(
        chatID,
        "Please insert the new MAC address"
      )
      bot.register_next_step_handler(sent, handleNewMac)

  @bot.message_handler(commands=['status'])
  def status(message):
    chatID = message.chat.id
    checkPerms(bot, chatID)
    if(config.ipAddress != ""):
      result = ping(config.ipAddress)
      if result is not None and result > 0:
        bot.reply_to(message, "Online")
      else:
        bot.reply_to(message, "Unreachable")

    else:
      bot.reply_to(message, "Please set an IP address first with /setip")

  @bot.message_handler(commands=['setmac'])
  def askMAC(message):
    chatID = message.chat.id
    checkPerms(bot, chatID)
    sent = bot.reply_to(message, "Please insert the new MAC adress: ")
    bot.register_next_step_handler(sent, handleNewMac)

  def handleNewMac(message):
    messageID = message.chat.id
    input = message.text
    pendingText[messageID] = input

    markup = telebot.types.InlineKeyboardMarkup()
    markup.row(
      telebot.types.InlineKeyboardButton("Confirm", callback_data="saveMAC"),
      telebot.types.InlineKeyboardButton("Cancel", callback_data="cancelMAC"),
    )

    bot.send_message(
      messageID,
      f"New Mac: \n*\"{input}\"*",
      parse_mode="Markdown",
      reply_markup=markup
    )

  @bot.message_handler(commands=['setip'])
  def askIP(message):
    chatID = message.chat.id
    checkPerms(bot, chatID)
    sent = bot.reply_to(message, "Please insert the new IP adress: ")
    bot.register_next_step_handler(sent, handleNewIP)

  def handleNewIP(message):
    messageID = message.chat.id
    input = message.text
    pendingText[messageID] = input

    markup = telebot.types.InlineKeyboardMarkup()
    markup.row(
      telebot.types.InlineKeyboardButton("Confirm", callback_data="saveIP"),
      telebot.types.InlineKeyboardButton("Cancel", callback_data="cancelIP"),
    )

    bot.send_message(
      messageID,
      f"New IP: \n*\"{input}\"*",
      parse_mode="Markdown",
      reply_markup=markup
    )

  @bot.callback_query_handler(
    func=lambda call: call.data in ["saveMAC", "cancelMAC", "saveIP", "cancelIP"]
  )
  def handleSave(call):
    chatID = call.message.chat.id

    if call.data == "saveMAC":
      config.update.mac(pendingText[chatID])

      bot.edit_message_text(
        f"The updated MAC address is {config.macAddress}",
        chatID,
        call.message.message_id
      )
    elif call.data == "cancelMAC":
      if config.macAddress != "":
        bot.edit_message_text(
            f"Nothing changed, the current MAC address is {config.macAddress}",
            chatID,
            call.message.message_id
        )
      else:
        bot.edit_message_text("Nothing changed", chatID, call.message.message_id)
        askAgain = bot.send_message(chatID, "MAC address is missing")
        bot.register_next_step_handler(askAgain, handleNewMac)

    elif call.data == "saveIP":
      config.update.ip(pendingText[chatID])

      bot.edit_message_text(
        f"The updated IP address is {config.ipAddress}",
        chatID,
        call.message.message_id
      )

    elif call.data == "cancelIP":
      bot.edit_message_text(
        f"Nothing changed, the current IP address is {config.ipAddress}",
        chatID,
        call.message.message_id
      )

    pendingText.pop(chatID, None)

  @bot.message_handler(func=lambda message: True)
  def reply(message):
    chatID = message.chat.id
    checkPerms(bot, chatID)
    packetStatus = handleWoL()
    bot.reply_to(message, packetStatus["message"])

  bot.set_my_commands([
    telebot.types.BotCommand("start", "Start WoLBot"),
    telebot.types.BotCommand("setmac", "Set new MAC address"),
    telebot.types.BotCommand("setip", "Set new IP address, required to check status"),
    telebot.types.BotCommand("status", "Check if the target is online")
  ])

  bot.infinity_polling()