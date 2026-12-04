import sys,json
from unittest.mock import patch,MagicMock
sys.path.insert(0,'src')
import weather_service as w

def test_missing_weather():
 with patch.object(w,'WEATHER_API_KEY',''),patch.object(w.time,'time',return_value=10000):
  result=w.fetch_live_weather()
 assert result['source']=='synthetic_diurnal_fallback'
 assert result['observed_at'] is None and result['age_seconds'] is None
 assert 'not observed' in result['source_label']

def test_stale_weather():
 response=MagicMock();response.__enter__.return_value.read.return_value=json.dumps({'main':{'temp':28},'dt':1000}).encode()
 with patch.object(w,'WEATHER_API_KEY','test-only'),patch.object(w.urllib.request,'urlopen',return_value=response),patch.object(w.time,'time',return_value=5000):
  result=w.fetch_live_weather()
 assert result['stale'] and result['age_seconds']==4000 and result['observed_at']==1000
