import json
import os

configFile = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")

macAddress = ""
ipAddress = ""
scriptPath = ""

def load():
  global macAddress, ipAddress, scriptPath
  if os.path.exists(configFile):
    with open(configFile, "r") as file:
      data = json.load(file)
      macAddress = data.get("macAddress", "")
      ipAddress = data.get("ipAddress", "")
      scriptPath = data.get("scriptPath", "")
  return {
    "mac": macAddress != "", 
    "ip": ipAddress != "",
    "script": scriptPath != ""
  }

class update:
  @staticmethod
  def mac(new):
    global macAddress
    macAddress = new
    with open(configFile, "w") as file:
      json.dump({
        "macAddress": new,
        "ipAddress": ipAddress,
        "scriptPath": scriptPath
      }, file)

  @staticmethod
  def ip(new):
    global ipAddress
    ipAddress = new
    with open(configFile, "w") as file:
      json.dump({
        "macAddress": macAddress,
        "ipAddress": new,
        "scriptPath": scriptPath
      }, file)

  @staticmethod
  def script(new):
    global scriptPath
    scriptPath = new
    with open(configFile, "w") as file:
      json.dump({
        "macAddress": macAddress,
        "ipAddress": ipAddress,
        "scriptPath": scriptPath
      }, file)
  