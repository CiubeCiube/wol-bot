# PocketWoLBot

A Telegram bot utility for Wake-on-LAN

- Tested with Python 3.13.5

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
| /wakeup | Send a WoL magic packet to the configured MAC address |
| /status | Check if the target machine is online |
| /runscript | Execute the script at the configured path via SSH |
| /setmac | Set the target MAC address |
| /setip | Set the target IP address, required to check status |
| /setscript | Set the path of the script to execute on the target machine |

---

### Configuration

The bot token must be set in `bot-token.json`:

```json
{"token": "your-telegram-bot-token"}
```

The bot persists the MAC address, IP address, and script path across restarts in `config.json`, created automatically on first save.

On `/start`, the bot loads any previously saved configuration. If no MAC address is found, the user is prompted to insert one.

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

### Running the bot

Launch the bot manually using the provided shell script:

```bash
./wol-bot.sh
```

Before running, edit `wol-bot.sh` and replace the `PROJECT_PATH` placeholder with the actual path to your project directory. Logs are written to `/var/log/wol-bot.log`.

---

### Running as a systemd service

To run the bot automatically on startup, use the provided `wol-bot.service` file.

1. Edit `wol-bot.service` and replace `/PROJECT DIRECTORY/` with the actual path to `wol-bot.sh`
2. Copy it to the systemd directory:

```bash
sudo cp wol-bot.service /etc/systemd/system/
```

3. Enable and start the service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable wol-bot.service
sudo systemctl start wol-bot.service
```

Check logs with:

```bash
sudo journalctl -u wol-bot -f
```