import json
import os

configFile = "config.json"

token = "bot token"
macAddress = ""
ipAddress = ""

def load():
  global macAddress, ipAddress
  if os.path.exists(configFile):
    with open(configFile, "r") as file:
      data = json.load(file)
      macAddress = data.get("macAddress", "")
      ipAddress = data.get("ipAddress", "")
  return {
    "mac": macAddress != "", 
    "ip": ipAddress != ""
  }

class update:
  @staticmethod
  def mac(new):
    global macAddress
    macAddress = new
    with open(configFile, "w") as file:
      json.dump({
        "macAddress": new,
        "ipAddress": ipAddress
      }, file)

  @staticmethod
  def ip(new):
    global ipAddress
    ipAddress = new
    with open(configFile, "w") as file:
      json.dump({
        "macAddress": macAddress,
        "ipAddress": new
      }, file)