# PocketWoLBot

A Telegram bot utility for Wake-on-LAN

- Tested with Python 3.13.5
- Tested with Python 3.14.7

| Required Packages |
|---|
| pyTelegramBotAPI |
| wakeonlan |
| ping3 |
| paramiko |

---

### Available commands
| Command | Description |
|---|---|
| /start | Start the bot and restore saved configuration |
| /setmac | Set the target MAC address |
| /setip | Set the target IP address, required to check status |
| /status | Check if the target machine is online |
| /setscript | Set the path of the script to execute on the target machine |
| /runscript | Execute the script at the configured path via SSH |

---

### Any other message
Sending any message that is not a command will trigger a WoL magic packet to the configured MAC address.

---

### Configuration

The bot persists the MAC address, IP address, and script path across restarts in `config.json`, created automatically on first save. The bot token must be set manually in `config.py`:

```python
token = "your-telegram-bot-token"
```

On `/start`, the bot loads any previously saved configuration. If no MAC address is found, the user is prompted to insert one.

---

### Script execution

The `/runscript` command allows you to remotely execute a shell script on the target machine via SSH.

1. Set the script path with `/setscript` (e.g. `/home/user/startup.sh`)
2. Run it with `/runscript`
3. The bot will ask for confirmation, then prompt for SSH username and password
4. The script is executed with `sudo bash` on the target machine
5. Output and errors are sent back to the chat

SSH credentials are used only for the duration of the connection and are never stored.

---

### Whitelist

Only whitelisted Telegram usernames can interact with the bot. The whitelist is stored in `whitelist.json`.

Use `whitelist-template.json` as a starting point — copy it to `whitelist.json` and add your Telegram username(s):

```json
{
  "list": ["yourusername", "otherusername"]
}
```

Any user not in the whitelist will be silently ignored by the bot.