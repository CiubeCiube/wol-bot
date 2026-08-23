import telebot
from ping3 import ping
import os
import json

import config
from network import handleWoL
from whitelist import whitelist
import scripts

auth = False

botTokenFile = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bot-token.json")

def runBot():
  if not os.path.exists(botTokenFile):
    print("Missing bot token\nAdd it in bot-token.json")
    return 1

  with open(botTokenFile) as file:
    data = json.load(file)
    botToken = data.get("token", "")
  bot = telebot.TeleBot(botToken)

  pendingText = {}

  print("Bot started!")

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

    if not auth:
      return -1
    
    configLoaded = config.load();
    sent = bot.reply_to(message, "Hello there, I am PocketWoLBot.\nTo send a magic packet use /wakeup\nDeveloped by @CiubeCiube");

    if configLoaded["script"]:
      bot.send_message(
        chatID,
        f"restored script path: {config.scriptPath}"
      )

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
    if not auth:
      return -1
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
    if not auth:
      return -1
    sent = bot.reply_to(message, "Please insert the new MAC address: ")
    bot.register_next_step_handler(sent, handleNewMac)

  def handleNewMac(message):
    messageID = message.chat.id
    input = message.text
    pendingText[messageID] = input

    markup = telebot.types.InlineKeyboardMarkup()
    markup.row(
      telebot.types.InlineKeyboardButton("Yes", callback_data="saveMAC"),
      telebot.types.InlineKeyboardButton("No", callback_data="cancelMAC"),
    )

    bot.send_message(
      messageID,
      f"New Mac: \n*\"{input}\"*",
      parse_mode="Markdown",
      reply_markup=markup
    )

  @bot.message_handler(commands=['setip'])
  def askIP(message):
    if not auth:
      return -1
    sent = bot.reply_to(message, "Please insert the new IP address: ")
    bot.register_next_step_handler(sent, handleNewIP)

  def handleNewIP(message):
    messageID = message.chat.id
    input = message.text
    pendingText[messageID] = input

    markup = telebot.types.InlineKeyboardMarkup()
    markup.row(
      telebot.types.InlineKeyboardButton("Yes", callback_data="saveIP"),
      telebot.types.InlineKeyboardButton("No", callback_data="cancelIP"),
    )

    bot.send_message(
      messageID,
      f"New IP: \n*\"{input}\"*",
      parse_mode="Markdown",
      reply_markup=markup
    )

  @bot.message_handler(commands=['setscript'])
  def askscript(message):
    if not auth:
      return -1
    sent = bot.reply_to(message, "Please insert the new script path: ")
    bot.register_next_step_handler(sent, handleNewScript)

  def handleNewScript(message):
    messageID = message.chat.id
    input = message.text
    pendingText[messageID] = input

    markup = telebot.types.InlineKeyboardMarkup()
    markup.row(
      telebot.types.InlineKeyboardButton("Yes", callback_data="saveScript"),
      telebot.types.InlineKeyboardButton("No", callback_data="cancelScript"),
    )

    bot.send_message(
      messageID,
      f"New script path: \n*\"{input}\"*",
      parse_mode="Markdown",
      reply_markup=markup
    )

  @bot.message_handler(commands=['runscript'])
  def handleRunScript(message):
    if not auth:
      return -1
    scripts.runScript(bot, message)

  @bot.message_handler(commands=['wakeup'])
  def reply(message):
    if not auth:
      return -1
    packetStatus = handleWoL()
    bot.reply_to(message, packetStatus["message"])

  # @bot.message_handler(commands=['reboot'])
  # def handleReboot(message):
  #   if not auth:
  #     return -1
  #   scripts.reboot(bot, message)

  @bot.callback_query_handler(
    func=lambda call: call.data in ["saveMAC", "cancelMAC", "saveIP", "cancelIP", "saveScript", "cancelScript"]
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

    elif call.data == "saveScript":
      config.update.script(pendingText[chatID])

      bot.edit_message_text(
        f"The updated script path is {config.scriptPath}",
        chatID,
        call.message.message_id
      )

    elif call.data == "cancelScript":
      bot.edit_message_text(
        f"Nothing changed, the current script path is {config.scriptPath}",
        chatID,
        call.message.message_id
      )

    pendingText.pop(chatID, None)

  bot.set_my_commands([
    telebot.types.BotCommand("start", "Start WoLBot"),
    telebot.types.BotCommand("wakeup", "Send a magic packet"),
    telebot.types.BotCommand("status", "Check if the target is online"),
    telebot.types.BotCommand("runscript", "Execute the script at the set path"),
    # telebot.types.BotCommand("reboot", "Reboot the device hosting this bot"),
    telebot.types.BotCommand("setmac", "Set new MAC address"),
    telebot.types.BotCommand("setip", "Set new IP address, required to check status"),
    telebot.types.BotCommand("setscript", "Set the script path to execute"),
  ])

  bot.infinity_polling()