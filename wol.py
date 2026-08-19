import wakeonlan
import conf

def handleWoL():
  try:
    wakeonlan.wake(conf.targetAddress)
    return{"code": 0, "message": "packet sent"}
  except Exception as err:
    return{"code": 1, "message": f"error - {err}"}

def setMAC(mac):
  conf.targetAddress = mac