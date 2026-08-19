import telebot
from ping3 import ping

import conf
from wol import handleWoL

def runBot():
  bot = telebot.TeleBot(conf.token)

  pendingText = {}

  @bot.message_handler(commands=['start'])
  def start(message):
    bot.reply_to(message, "Hello there, I am WoLBot.\nFrom now on any sent message will send a WoL packet")

  @bot.message_handler(commands=['status'])
  def status(message):
    if ping('192.168.0.3') > 0:
      bot.reply_to(message, "Online")
    else:
      bot.reply_to(message, "Offline")

  @bot.message_handler(commands=['settarget'])
  def askTarget(message):
    sent = bot.reply_to(message, "Please insert new MAC adress: ")
    bot.register_next_step_handler(sent, handleNewTarget)

  def handleNewTarget(message):
    messageID = message.chat.id
    input = message.text
    pendingText[messageID] = input

    markup = telebot.types.InlineKeyboardMarkup()
    markup.row(
      telebot.types.InlineKeyboardButton("Confirm", callback_data="save"),
      telebot.types.InlineKeyboardButton("Cancel", callback_data="cancel"),
    )

    bot.send_message(
      messageID,
      f"New target: \n*\"{input}\"*",
      parse_mode="Markdown",
      reply_markup=markup
    )

  @bot.callback_query_handler(
      func=lambda call: call.data in ["save", "cancel"]
  )
  def handleSave(call):
    chatID = call.message.chat.id

    if call.data == "save":
      conf.targetAddress = pendingText[chatID]

      bot.edit_message_text(
        f"MAC address updated!\nThe updated target is {conf.targetAddress}",
        chatID,
        call.message.message_id
      )
    elif conf.targetAddress != "" and call.data == "cancel":
      bot.edit_message_text(
        f"Target not updated, the current target is {conf.targetAddress}",
        chatID,
        call.message.message_id
      )
    else:
      bot.edit_message_text(
        "Target not updated",
        chatID,
        call.message.message_id
      )

      askAgain = bot.send_message(
        chatID,
        "No valid target was inserted, please try again"
      )

      bot.register_next_step_handler(askAgain, handleNewTarget)

    pendingText.pop(chatID, None)

  @bot.message_handler(func=lambda message: True)
  def reply(message):
    packetStatus = handleWoL()
    bot.reply_to(message, packetStatus["message"])

  bot.set_my_commands([
    telebot.types.BotCommand("start", "Start WoLBot"),
    telebot.types.BotCommand("settarget", "Set new target MAC address")
  ])

  bot.infinity_polling()