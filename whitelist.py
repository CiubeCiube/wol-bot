import json
import os

whitelist = None
listFile = "whitelist.json"

class whitelist:
  @staticmethod
  def load():
    global whitelist
    if os.path.exists(listFile):
      with open(listFile, "r") as file:
        data = json.load(file)
        whitelist = data.get("whitelist", "")
        return 0
    else:
      return 1

  @staticmethod
  def find(tag):
    if tag in whitelist:
      return True
    else:
      return False

  @staticmethod
  def add(tag):
    whitelist.append(tag)
    with open(listFile, "w") as file:
      json.dump({
        "whitelist": whitelist
      })
      