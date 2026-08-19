import wakeonlan
import config

def handleWoL():
  try:
    wakeonlan.wake(config.macAddress)
    return{"code": 0, "message": "packet sent"}
  except Exception as err:
    return{"code": 1, "message": f"error - {err}"}