"""Download the Hillstrom email dataset into data/hillstrom.csv."""
import os
import urllib.request

URL = ("http://www.minethatdata.com/"
       "Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv")
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "hillstrom.csv")

if os.path.exists(OUT):
    print("data/hillstrom.csv already exists, nothing to do")
else:
    urllib.request.urlretrieve(URL, OUT)
    print("saved", os.path.normpath(OUT))
