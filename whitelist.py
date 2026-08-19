import json
import os

list = []
listFile = "whitelist.json"

class whitelist:
  @staticmethod
  def load():
    global list
    if os.path.exists(listFile):
      with open(listFile, "r") as file:
        data = json.load(file)
        list = data.get("list", "")
        return 0
    else:
      return 1

  @staticmethod
  def find(tag):
    if tag in list:
      return True
    else:
      return False

  @staticmethod
  def add(tag):
    list.append(tag)
    with open(listFile, "w") as file:
      json.dump({
        "list": list
      }, file)
