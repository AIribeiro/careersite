"""One reporting currency per assessment; no exchange-rate conversion."""
CURRENCIES = {"EUR":"Euro","USD":"US dollar","SEK":"Swedish krona","GBP":"British pound","NOK":"Norwegian krone","DKK":"Danish krone","CHF":"Swiss franc","PLN":"Polish zloty","CAD":"Canadian dollar","AUD":"Australian dollar","JPY":"Japanese yen","CNY":"Chinese yuan","INR":"Indian rupee","BRL":"Brazilian real","MXN":"Mexican peso","AED":"UAE dirham","SAR":"Saudi riyal","SGD":"Singapore dollar","HKD":"Hong Kong dollar","KRW":"South Korean won","ZAR":"South African rand","NZD":"New Zealand dollar","CZK":"Czech koruna","HUF":"Hungarian forint","RON":"Romanian leu","TRY":"Turkish lira","ILS":"Israeli new shekel"}
DEFAULT_CURRENCY = "SEK"
GUIDED_MONEY = ("value","red_run","run","red_inv","ai_inv")
def currency_of(data):
    code=data.get("currency", DEFAULT_CURRENCY)
    if not isinstance(code,str) or code not in CURRENCIES:
        raise ValueError("Choose a supported reporting currency.")
    return code
def amount_unit(key,code):
    return "h" if key.endswith("_hours") else code
