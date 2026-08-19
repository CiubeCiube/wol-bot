# PocketWoLBot

A Telegram bot utility for Wake-on-LAN

- Tested with Python 3.14.7

---

###Required Packages

| Name |
|---|
| pyTelegramBotAPI |
| wakeonlan |
| ping3 |

---

### Available commands
| Command | Description |
|---|---|
| /start | Start the bot and restore saved configuration |
| /setmac | Set the target MAC address |
| /setip | Set the target IP address, required to check status |
| /status | Check if the target machine is online |

---

### Any other message
Sending any message that is not a command will trigger a WoL magic packet to the configured MAC address.

---

### Configuration

The bot persists the MAC and IP address across restarts in `config.json`, created automatically on first save. The bot token must be set manually in `config.py`:

On `/start`, the bot loads any previously saved configuration. If no MAC address is found, the user is prompted to insert one.