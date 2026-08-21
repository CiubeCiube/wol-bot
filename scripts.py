import telebot
import paramiko
import os
import subprocess

import config

def runScript(bot, message):
    chatID = message.chat.id
    pendingData = {}

    markup = telebot.types.InlineKeyboardMarkup()
    markup.row(
        telebot.types.InlineKeyboardButton("Yes", callback_data="confirmRun"),
        telebot.types.InlineKeyboardButton("No", callback_data="abortRun"),
    )
    bot.send_message(
        chatID,
        f"Script to execute:\n`{config.scriptPath}`\n\nDo you want to proceed?",
        parse_mode="Markdown",
        reply_markup=markup
    )

    @bot.callback_query_handler(func=lambda call: call.data in ["confirmRun", "abortRun"])
    def handleConfirm(call):
        if call.message.chat.id != chatID:
            return
        bot.answer_callback_query(call.id)

        if call.data == "abortRun":
            bot.edit_message_text("Aborted.", chatID, call.message.message_id)
            return

        bot.edit_message_text(
            f"Script to execute:\n`{config.scriptPath}`",
            chatID,
            call.message.message_id,
            parse_mode="Markdown"
        )

        sent = bot.send_message(chatID, "Please insert the SSH username:")
        bot.register_next_step_handler(sent, handleUsername)

    def handleUsername(message):
        pendingData["username"] = message.text
        pendingData["usernameMsgID"] = message.message_id

        sent = bot.send_message(chatID, "Please insert the SSH password:")
        bot.register_next_step_handler(sent, handlePassword)

    def handlePassword(message):
        pendingData["password"] = message.text
        pendingData["passwordMsgID"] = message.message_id

        markup = telebot.types.InlineKeyboardMarkup()
        markup.row(
            telebot.types.InlineKeyboardButton("Yes", callback_data="executeRun"),
            telebot.types.InlineKeyboardButton("No", callback_data="abortRun2"),
        )
        bot.send_message(
            chatID,
            f"Confirm execution?\n\n"
            f"Username: `{pendingData['username']}`\n"
            f"Password: `{pendingData['password']}`\n"
            f"Script: `{config.scriptPath}`",
            parse_mode="Markdown",
            reply_markup=markup
        )

    @bot.callback_query_handler(func=lambda call: call.data in ["executeRun", "abortRun2"])
    def handleExecute(call):
        if call.message.chat.id != chatID:
            return
        bot.answer_callback_query(call.id)

        if call.data == "abortRun2":
            bot.delete_message(chatID, pendingData["usernameMsgID"])
            bot.delete_message(chatID, pendingData["passwordMsgID"])
            bot.edit_message_text("Aborted.", chatID, call.message.message_id)
            return

        bot.delete_message(chatID, pendingData["usernameMsgID"])
        bot.delete_message(chatID, pendingData["passwordMsgID"])

        bot.edit_message_text(
            f"Launching script `{config.scriptPath}`...",
            chatID,
            call.message.message_id,
            parse_mode="Markdown"
        )

        try:
            client = paramiko.SSHClient()
            client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            client.connect(
                config.ipAddress,
                username=pendingData["username"],
                password=pendingData["password"]
            )

            stdin, stdout, stderr = client.exec_command(f"sudo -S bash {config.scriptPath}")
            stdin.write(pendingData["password"] + "\n")
            stdin.flush()

            output = stdout.read().decode().strip()
            error = stderr.read().decode().strip()
            client.close()

            error_lines = [l for l in error.splitlines() if "[sudo]" not in l]
            error = "\n".join(error_lines).strip()

            if output:
                bot.send_message(chatID, f"Output:\n```\n{output}\n```", parse_mode="Markdown")
            if error:
                bot.send_message(chatID, f"Errors:\n```\n{error}\n```", parse_mode="Markdown")
            if not output and not error:
                bot.send_message(chatID, "Script executed with no output.")

        except Exception as e:
            bot.send_message(chatID, f"Connection error: {e}")

        pendingData.clear()

# def reboot(bot, message):
#     chatID = message.chat.id
#     pendingData = {}

#     markup = telebot.types.InlineKeyboardMarkup()
#     markup.row(
#         telebot.types.InlineKeyboardButton("Yes", callback_data="confirmReboot"),
#         telebot.types.InlineKeyboardButton("No", callback_data="abortReboot"),
#     )
#     bot.send_message(
#         chatID,
#         f"Do you want to proceed with reboot?",
#         parse_mode="Markdown",
#         reply_markup=markup
#     )

#     @bot.callback_query_handler(func=lambda call: call.data in ["confirmReboot", "abortReboot"])
#     def handleConfirm(call):
#         if call.message.chat.id != chatID:
#             return
#         bot.answer_callback_query(call.id)

#         if call.data == "abortReboot":
#             bot.edit_message_text("Aborted.", chatID, call.message.message_id)
#             return

#         sent = bot.send_message(chatID, "Please insert the SSH username:")
#         bot.register_next_step_handler(sent, handleUsername)

#     def handleUsername(message):
#         pendingData["username"] = message.text
#         pendingData["usernameMsgID"] = message.message_id

#         sent = bot.send_message(chatID, "Please insert the SSH password:")
#         bot.register_next_step_handler(sent, handlePassword)

#     def handlePassword(message):
#         pendingData["password"] = message.text
#         pendingData["passwordMsgID"] = message.message_id

#         markup = telebot.types.InlineKeyboardMarkup()
#         markup.row(
#             telebot.types.InlineKeyboardButton("Yes", callback_data="executeReboot"),
#             telebot.types.InlineKeyboardButton("No", callback_data="abortReboot2"),
#         )
#         bot.send_message(
#             chatID,
#             f"Confirm execution?\n\n"
#             f"Username: `{pendingData['username']}`\n"
#             f"Password: `{pendingData['password']}`\n"
#             f"Script: `{config.scriptPath}`",
#             parse_mode="Markdown",
#             reply_markup=markup
#         )

#     @bot.callback_query_handler(func=lambda call: call.data in ["executeReboot", "abortReboot2"])
#     def handleExecute(call):
#         if call.message.chat.id != chatID:
#             return
#         bot.answer_callback_query(call.id)

#         if call.data == "abortReboot2":
#             bot.delete_message(chatID, pendingData["usernameMsgID"])
#             bot.delete_message(chatID, pendingData["passwordMsgID"])
#             bot.edit_message_text("Aborted.", chatID, call.message.message_id)
#             return

#         bot.delete_message(chatID, pendingData["usernameMsgID"])
#         bot.delete_message(chatID, pendingData["passwordMsgID"])

#         bot.edit_message_text(
#             "Rebooting...",
#             chatID,
#             call.message.message_id,
#             parse_mode="Markdown"
#         )

#         try:
#             client = paramiko.SSHClient()
#             client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
#             client.connect(
#                 config.ipAddress,
#                 username=pendingData["username"],
#                 password=pendingData["password"]
#             )

#             stdin, stdout, stderr = client.exec_command(f"sudo reboot")
#             stdin.write(pendingData["password"] + "\n")
#             stdin.flush()

#             output = stdout.read().decode().strip()
#             error = stderr.read().decode().strip()
#             client.close()

#             error_lines = [l for l in error.splitlines() if "[sudo]" not in l]
#             error = "\n".join(error_lines).strip()

#             if output:
#                 bot.send_message(chatID, f"Output:\n```\n{output}\n```", parse_mode="Markdown")
#             if error:
#                 bot.send_message(chatID, f"Errors:\n```\n{error}\n```", parse_mode="Markdown")
#             if not output and not error:
#                 bot.send_message(chatID, "Script executed with no output.")

#         except Exception as e:
#             bot.send_message(chatID, f"Connection error: {e}")

#         pendingData.clear()