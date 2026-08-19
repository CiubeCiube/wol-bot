import json
import os

parsedList = []
listFile = "whitelist.json"

class whitelist:
  @staticmethod
  def load():
    global parsedList
    if os.path.exists(listFile):
      try:
        with open(listFile, "r") as file:
          data = json.load(file)
          parsedList = data.get("list", [])
          return 0
      except json.JSONDecodeError:
        parsedList = []
    else:
      return 1

  @staticmethod
  def find(tag):
    if tag in parsedList:
      return True
    else:
      return False

  @staticmethod
  def add(tag):
    parsedList.append(tag)
    with open(listFile, "w") as file:
      json.dump({
        "list": parsedList
      }, file)