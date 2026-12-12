"""One ISO 4217 currency per assessment; legacy records use SEK. No FX conversion."""
CURRENCIES=("SEK","EUR","USD","GBP","NOK","DKK","CHF","PLN","CAD","AUD","JPY","CNY","INR","BRL","AED","SGD","NZD","ZAR","MXN","KRW")
NAMES=("Swedish krona","Euro","US dollar","British pound","Norwegian krone","Danish krone","Swiss franc","Polish zloty","Canadian dollar","Australian dollar","Japanese yen","Chinese yuan","Indian rupee","Brazilian real","UAE dirham","Singapore dollar","New Zealand dollar","South African rand","Mexican peso","South Korean won")
GUIDED_MONEY=("value","red_run","run","red_inv","ai_inv")
ESTIMATE_MONEY=("redesign_monthly","incremental_ai_monthly","redesign_first_year","incremental_ai_first_year")
def currency_of(record):
    c=record.get("currency","SEK")
    if c not in CURRENCIES:raise ValueError("Unsupported assessment currency.")
    return c
def currency_label(code):
    return code+" — "+NAMES[CURRENCIES.index(code)]
def estimate_label(key,code):
    return key.replace("_"," ").capitalize()+(" ("+code+")" if key in ESTIMATE_MONEY else " (h/month)" if key.endswith("_hours") else "")
