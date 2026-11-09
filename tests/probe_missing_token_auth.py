import ast,asyncio,json,logging,unittest
from pathlib import Path
from datetime import datetime,timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock
root=Path(__file__).resolve().parents[1]
tree=ast.parse((root/'api.py').read_text(encoding='utf8'))
cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='InverterApiClient')
methods=[n for n in cls.body if isinstance(n,ast.AsyncFunctionDef) and n.name in ['fetch_realtime_data','_try_realtime_endpoint']]
class AuthError(Exception):pass
ns={'Any':object,'datetime':datetime,'timezone':timezone,'json':json,'asyncio':asyncio,'TokenExpiredError':AuthError,'ENDPOINT_REALTIME':'primary','ENDPOINT_REALTIME_FALLBACK':'fallback','_LOGGER':logging.getLogger('probe'),'aiohttp':SimpleNamespace(ClientError=OSError)}
exec(compile(ast.fix_missing_locations(ast.Module(body=methods,type_ignores=[])),'api.py','exec'),ns)
class Response:
 status=200
 def __init__(self,payload):self.payload=payload
 async def __aenter__(self):return self
 async def __aexit__(self,*a):pass
 async def text(self):return json.dumps(self.payload)
async def main():
 for payload in [{'code':100009},{'code':'100009'},{'code':-1,'message':'Token missing'},{'code':9}]:
  api=SimpleNamespace(device_sn='selected-device',_apply_rate_limit=AsyncMock(),_build_headers=lambda *a:{},_session=SimpleNamespace(get=lambda *a,**k:Response(payload)))
  try:await ns['_try_realtime_endpoint'](api,'primary')
  except AuthError:pass
  else:raise AssertionError(payload)
 api=SimpleNamespace(device_sn='selected-device',_try_realtime_endpoint=AsyncMock(side_effect=[AuthError(),{'pvPower':18}]),_ensure_authenticated=AsyncMock())
 assert await ns['fetch_realtime_data'](api)=={'pvPower':18}
 assert api._ensure_authenticated.await_count==1
 api._try_realtime_endpoint=AsyncMock(side_effect=AuthError());api._ensure_authenticated=AsyncMock()
 try:await ns['fetch_realtime_data'](api)
 except AuthError:pass
 else:raise AssertionError('retry not bounded')
 assert api._ensure_authenticated.await_count==1
 print('6 production-method auth probes PASS')
asyncio.run(main())

