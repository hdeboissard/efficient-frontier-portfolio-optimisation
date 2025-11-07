
# importing relevant librairies
import numpy as np
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt
from scipy.optimize import minimize
import requests

# importing the Federal Reserve Economic Data (FRED) api key
from config import FRED_API_KEY
# GICS sectors → 10 large-cap tickers each (Yahoo Finance symbols)

# GICS sectors → tickers
gics_sector_tickers = {
    "Energy": [
        "XOM","CVX","COP","EOG","SLB","TTE","SHEL","BP","EQNR","OXY",
        "CNQ","CVE","ENB","KMI","EPD","PBR","MRO","APA","HES","DVN",
        "HAL","BKR","PSX","VLO","EQT"
    ],
    "Materials": [
        "LIN","SHW","APD","BHP","RIO","FCX","NEM","ECL","NUE","DOW",
        "LYB","VALE","SCCO","MLM","VMC","PKG","BALL","IP","ALB","MOS",
        "CF","IFF","AA","TECK"
    ],
    "Industrials": [
        "GE","RTX","HON","CAT","DE","UPS","UNP","LMT","BA","NOC",
        "ETN","PH","EMR","ITW","ROP","ROK","GD","CMI","FDX","OTIS",
        "CARR","IR","MMM","DAL","LUV","UAL"
    ],
    "Consumer Discretionary": [
        "AMZN","TSLA","TM","HD","NKE","SBUX","BKNG","LOW","TGT","HMC",
        "MCD","TJX","ROST","MAR","HLT","GM","F","ORLY","AZO","ULTA",
        "MELI","PDD","BABA","BBY","EBAY"
    ],
    "Consumer Staples": [
        "PG","UL","CL","KMB","CHD","HENKY","RKT.L",
        "KO","PEP","WMT","COST","MDLZ","KHC","GIS","HSY","CLX","PM",
        "MO","STZ","KR","SYY","EL","KDP","K","NSRGY","ADRNY","HEINY"
    ],
    "Health Care": [
        "UNH","LLY","JNJ","PFE","MRK","TMO","ABT","ABBV","NVO","AZN",
        "BMY","GILD","DHR","SYK","ISRG","ZTS","MDT","BDX","CI","HUM",
        "MCK","CVS","REGN","BIIB","GSK","SNY","EW","IQV","ILMN","GEHC","RMD"
    ],
    "Financials": [
        "JPM","BAC","WFC","GS","MS","BLK","BRK-B","AXP","HSBC","USB",
        "C","SCHW","BK","TFC","PNC","COF","AIG","CB","ICE","CME",
        "SPGI","MCO","PRU","MET","UBS","BCS","BNPQY","SAN","HDB","TD","RY"
    ],
    "Information Technology": [
        "AAPL","MSFT","NVDA","AVGO","ASML","TSM","ORCL","ADBE","CRM","SAP",
        "AMD","INTC","QCOM","TXN","MU","IBM","NOW","SNOW","SHOP","PANW",
        "ADI","LRCX","KLAC","AMAT","INTU","CDNS","ANSS","CRWD","PYPL","SQ"
    ],
    "Communication Services": [
        "GOOGL","META","NFLX","DIS","TMUS","CMCSA","CHTR","T","VZ","WBD",
        "PARA","FOXA","EA","TTWO","ROKU","BIDU","SNAP","MTCH","SPOT","TME",
        "LYV","WPP"
    ],
    "Utilities": [
        "NEE","DUK","SO","NGG","EXC","SRE","AEP","XEL","D","PCG",
        "ED","PEG","EIX","PPL","FE","WEC","ETR","ES","AWK","DTE",
        "NI","CMS","LNT"
    ],
    "Real Estate": [
        "AMT","PLD","CCI","SPG","EQIX","O","PSA","WELL","VTR","CBRE",
        "DLR","SBAC","IRM","AVB","EQR","ESS","ARE","HST","VICI","BXP",
        "KIM","FRT","PEAK","CPT","INVH","AMH","CSGP"
    ],
}

# Create "All" category with all tickers from all sectors
all_tickers = []
for sector_tickers in gics_sector_tickers.values():
    all_tickers.extend(sector_tickers)

# Add "All" to the dictionary
gics_sector_tickers["All"] = all_tickers

# Ticker to company name mapping
ticker_to_name = {
    # Energy
    "XOM":"Exxon Mobil","CVX":"Chevron","COP":"ConocoPhillips","EOG":"EOG Resources","SLB":"Schlumberger",
    "TTE":"TotalEnergies","SHEL":"Shell","BP":"BP","EQNR":"Equinor","OXY":"Occidental Petroleum",
    "CNQ":"Canadian Natural Resources","CVE":"Cenovus Energy","ENB":"Enbridge","KMI":"Kinder Morgan",
    "EPD":"Enterprise Products Partners","PBR":"Petrobras","MRO":"Marathon Oil","APA":"APA Corporation",
    "HES":"Hess","DVN":"Devon Energy","HAL":"Halliburton","BKR":"Baker Hughes",
    "PSX":"Phillips 66","VLO":"Valero Energy","EQT":"EQT Corporation",
    # Materials
    "LIN":"Linde","SHW":"Sherwin-Williams","APD":"Air Products and Chemicals","BHP":"BHP Group",
    "RIO":"Rio Tinto","FCX":"Freeport-McMoRan","NEM":"Newmont","ECL":"Ecolab","NUE":"Nucor","DOW":"Dow",
    "LYB":"LyondellBasell","VALE":"Vale","SCCO":"Southern Copper","MLM":"Martin Marietta Materials",
    "VMC":"Vulcan Materials","PKG":"Packaging Corporation of America","BALL":"Ball Corporation",
    "IP":"International Paper","ALB":"Albemarle","MOS":"The Mosaic Company","CF":"CF Industries",
    "IFF":"International Flavors & Fragrances","AA":"Alcoa","TECK":"Teck Resources",
    # Industrials
    "GE":"GE Aerospace","RTX":"RTX","HON":"Honeywell","CAT":"Caterpillar","DE":"Deere & Company",
    "UPS":"United Parcel Service","UNP":"Union Pacific","LMT":"Lockheed Martin","BA":"Boeing","NOC":"Northrop Grumman",
    "ETN":"Eaton","PH":"Parker-Hannifin","EMR":"Emerson Electric","ITW":"Illinois Tool Works","ROP":"Roper Technologies",
    "ROK":"Rockwell Automation","GD":"General Dynamics","CMI":"Cummins","FDX":"FedEx","OTIS":"Otis Worldwide",
    "CARR":"Carrier Global","IR":"Ingersoll Rand","MMM":"3M","DAL":"Delta Air Lines","LUV":"Southwest Airlines",
    "UAL":"United Airlines",
    # Consumer Discretionary
    "AMZN":"Amazon","TSLA":"Tesla","TM":"Toyota","HD":"Home Depot","NKE":"Nike","SBUX":"Starbucks",
    "BKNG":"Booking Holdings","LOW":"Lowe's","TGT":"Target","HMC":"Honda",
    "MCD":"McDonald's","TJX":"TJX Companies","ROST":"Ross Stores","MAR":"Marriott International",
    "HLT":"Hilton Worldwide","GM":"General Motors","F":"Ford","ORLY":"O'Reilly Automotive",
    "AZO":"AutoZone","ULTA":"Ulta Beauty","MELI":"MercadoLibre","PDD":"PDD Holdings",
    "BABA":"Alibaba Group","BBY":"Best Buy","EBAY":"eBay",
    # Consumer Staples
    "PG":"Procter & Gamble","UL":"Unilever","CL":"Colgate-Palmolive","KMB":"Kimberly-Clark",
    "CHD":"Church & Dwight","HENKY":"Henkel","RKT.L":"Reckitt Benckiser",
    "KO":"Coca-Cola","PEP":"PepsiCo","WMT":"Walmart","COST":"Costco Wholesale",
    "MDLZ":"Mondelez International","KHC":"Kraft Heinz","GIS":"General Mills","HSY":"Hershey",
    "CLX":"Clorox","PM":"Philip Morris International","MO":"Altria","STZ":"Constellation Brands",
    "KR":"Kroger","SYY":"Sysco","EL":"Estée Lauder","KDP":"Keurig Dr Pepper","K":"Kellanova",
    "NSRGY":"Nestlé","ADRNY":"Ahold Delhaize","HEINY":"Heineken",
    # Health Care
    "UNH":"UnitedHealth Group","LLY":"Eli Lilly","JNJ":"Johnson & Johnson","PFE":"Pfizer","MRK":"Merck",
    "TMO":"Thermo Fisher Scientific","ABT":"Abbott Laboratories","ABBV":"AbbVie","NVO":"Novo Nordisk","AZN":"AstraZeneca",
    "BMY":"Bristol Myers Squibb","GILD":"Gilead Sciences","DHR":"Danaher","SYK":"Stryker","ISRG":"Intuitive Surgical",
    "ZTS":"Zoetis","MDT":"Medtronic","BDX":"Becton Dickinson","CI":"The Cigna Group","HUM":"Humana",
    "MCK":"McKesson","CVS":"CVS Health","REGN":"Regeneron Pharmaceuticals","BIIB":"Biogen",
    "GSK":"GSK","SNY":"Sanofi","EW":"Edwards Lifesciences","IQV":"IQVIA","ILMN":"Illumina",
    "GEHC":"GE HealthCare","RMD":"ResMed",
    # Financials
    "JPM":"JPMorgan Chase","BAC":"Bank of America","WFC":"Wells Fargo","GS":"Goldman Sachs","MS":"Morgan Stanley",
    "BLK":"BlackRock","BRK-B":"Berkshire Hathaway (Class B)","AXP":"American Express","HSBC":"HSBC",
    "USB":"U.S. Bancorp","C":"Citigroup","SCHW":"Charles Schwab","BK":"Bank of New York Mellon",
    "TFC":"Truist Financial","PNC":"PNC Financial Services","COF":"Capital One","AIG":"AIG",
    "CB":"Chubb","ICE":"Intercontinental Exchange","CME":"CME Group","SPGI":"S&P Global",
    "MCO":"Moody's","PRU":"Prudential Financial","MET":"MetLife","UBS":"UBS Group","BCS":"Barclays",
    "BNPQY":"BNP Paribas","SAN":"Banco Santander","HDB":"HDFC Bank","TD":"Toronto-Dominion Bank","RY":"Royal Bank of Canada",
    # Information Technology
    "AAPL":"Apple","MSFT":"Microsoft","NVDA":"Nvidia","AVGO":"Broadcom","ASML":"ASML Holding",
    "TSM":"Taiwan Semiconductor","ORCL":"Oracle","ADBE":"Adobe","CRM":"Salesforce","SAP":"SAP",
    "AMD":"Advanced Micro Devices","INTC":"Intel","QCOM":"Qualcomm","TXN":"Texas Instruments",
    "MU":"Micron Technology","IBM":"IBM","NOW":"ServiceNow","SNOW":"Snowflake","SHOP":"Shopify",
    "PANW":"Palo Alto Networks","ADI":"Analog Devices","LRCX":"Lam Research","KLAC":"KLA",
    "AMAT":"Applied Materials","INTU":"Intuit","CDNS":"Cadence Design Systems","ANSS":"Ansys",
    "CRWD":"CrowdStrike","PYPL":"PayPal","SQ":"Block",
    # Communication Services
    "GOOGL":"Alphabet (Class A)","META":"Meta Platforms","NFLX":"Netflix","DIS":"Walt Disney",
    "TMUS":"T-Mobile US","CMCSA":"Comcast","CHTR":"Charter Communications","T":"AT&T","VZ":"Verizon",
    "WBD":"Warner Bros. Discovery","PARA":"Paramount Global","FOXA":"Fox (Class A)","EA":"Electronic Arts",
    "TTWO":"Take-Two Interactive","ROKU":"Roku","BIDU":"Baidu","SNAP":"Snap","MTCH":"Match Group",
    "SPOT":"Spotify","TME":"Tencent Music","LYV":"Live Nation Entertainment","WPP":"WPP plc",
    # Utilities
    "NEE":"NextEra Energy","DUK":"Duke Energy","SO":"Southern Company","NGG":"National Grid",
    "EXC":"Exelon","SRE":"Sempra","AEP":"American Electric Power","XEL":"Xcel Energy","D":"Dominion Energy",
    "PCG":"PG&E","ED":"Consolidated Edison","PEG":"Public Service Enterprise Group","EIX":"Edison International",
    "PPL":"PPL Corporation","FE":"FirstEnergy","WEC":"WEC Energy Group","ETR":"Entergy","ES":"Eversource Energy",
    "AWK":"American Water Works","DTE":"DTE Energy","NI":"NiSource","CMS":"CMS Energy","LNT":"Alliant Energy",
    # Real Estate
    "AMT":"American Tower","PLD":"Prologis","CCI":"Crown Castle","SPG":"Simon Property Group","EQIX":"Equinix",
    "O":"Realty Income","PSA":"Public Storage","WELL":"Welltower","VTR":"Ventas","CBRE":"CBRE Group",
    "DLR":"Digital Realty","SBAC":"SBA Communications","IRM":"Iron Mountain","AVB":"AvalonBay Communities",
    "EQR":"Equity Residential","ESS":"Essex Property Trust","ARE":"Alexandria Real Estate Equities",
    "HST":"Host Hotels & Resorts","VICI":"VICI Properties","BXP":"Boston Properties","KIM":"Kimco Realty",
    "FRT":"Federal Realty Investment Trust","PEAK":"Healthpeak Properties","CPT":"Camden Property Trust",
    "INVH":"Invitation Homes","AMH":"American Homes 4 Rent","CSGP":"CoStar Group"
}


def get_sector_tickers(sector):
    return gics_sector_tickers[sector]

# yfinance usage example:
# import yfinance as yf
# prices = yf.download(GICS_SECTOR_TICKERS["Information Technology"], period="1y")

tickers = get_sector_tickers("Information Technology") # nb we had KVUE before
start = "2020-01-01"
end = None
trading_days = 252 # 252 trading days per year on average

# now defining a function to get the 10-Year treasury from FRED (which we will call the risk free rate)
def get_fred_ten_year(api_key: str, series_id: str = "DGS10") -> tuple[float, str]:
    # getting 10 yr from FRED and returning it as a decimal
    url = "https://api.stlouisfed.org/fred/series/observations"
    parameters = {
        "series_id": series_id,
        "api_key": api_key,
        "file_type": "json",
        "sort_order": "desc",
        "limit": 10 }

    # getting the response with GET request
    response = requests.get(url, params=parameters)

    #raises errors if caught    
    response.raise_for_status()

    #converting raw json response into python
    data = response.json()
    
    # returns array with dictionary inside
    observations = data.get('observations', [])
    
    # checking for missing observation key
    if not observations:
        raise RuntimeError('FRED returned no observations.')

    for obs in observations:
        val = obs.get("value")
        if val and val != ".":
            pct_rate = float(val)
            return pct_rate / 100, obs.get("date", "") 

#downloading financial data
prices = yf.download(
    tickers, 
    start=start,
    end=end,
    auto_adjust=True,
    progress=False
)["Close"]

# dropping any column where ticker has null entries throughout the time frame
prices = prices.dropna(axis=1, how="all")
# dropping any row where there are null entries
prices = prices.dropna(axis=0, how="any")
# sorting prices by date
prices = prices.sort_index()
# computing the log returns
log_returns = np.log( prices / prices.shift(1)).dropna()
# getting the mean and covariance
mu_annual = log_returns.mean() * trading_days
cov_matrix = log_returns.cov() * trading_days
# getting simple annual rfr and rfr observation date
rf_simple_annual, rf_obs_date = get_fred_ten_year(FRED_API_KEY)
rf_log_annual = np.log1p(rf_simple_annual)
# collecting the list of tickers, renaming in second line for clarity
assets = mu_annual.index.tolist()
sigma_annual = cov_matrix

# portfolio stats function
def portfolio_stats(w, mu=mu_annual, sigma= sigma_annual, rfr=rf_log_annual):
    # converting weights to a numpy array
    w=np.asarray(w)
    # computing weighted average (wa) annual return using matrix multiplication
    wa_return = float(w @ mu.values)
    wa_var = float(w @ sigma.values @ w)
    wa_vol = float(np.sqrt(max(wa_var, 0.0))) # guarding against tiny negatives due to using float
    # defining sharpe ratio (note max function to avoid dividing by 0)
    wa_sharpe = (wa_return - rfr) / (max(wa_vol, 1e-12))
    return wa_return, wa_vol, wa_sharpe 



print(get_fred_ten_year(FRED_API_KEY))

def solve_max_sharpe(mu=mu_annual, sigma=sigma_annual, rfr=rf_log_annual, long_only=True):
    mu_v = mu.values
    sig = sigma.values
    # defining how many assets we have
    num_assets = len(mu_v)

    def neg_sharpe(w):
        returns = w @ mu_v
        variance = w @ sig @ w
        volatility = np.sqrt(max(variance, 0.0))
        return -1 * (returns - rfr) / max(volatility, 1e-12)
    
    w_equal = np.ones(num_assets) / num_assets
    # setting bounds. asset weight > 1 implies leverage. below 0 implies shorting.
    bounds = [(0.0, 0.13)] * num_assets if long_only else None
    # constrait setting the type to equality, and the function requiring all capital to be invested
    # (ie sum of weights is 100%)
    cons = ({'type': 'eq', 'fun': lambda w: np.sum(w) - 1.0},)

    # running the minimise function
    res = minimize(
        neg_sharpe, # minimising the negative sharpe ratio
        w_equal, # starting from an equal weighed portfolio 
        method='SLSQP', # iterative algorithm 
        bounds=bounds, # set to the bounds defined above
        constraints=cons, # set to the constraints defined above
        options={"maxiter": 10000, "ftol": 1e-12}
    )

    if not res.success:
        raise RuntimeError(f"Max-Sharpe failed: {res.message}") # f to indicate formatted string literal (?)
    
    return res.x # returns the argument that minimised neg_sharpe (the optimal weights)


# Solve max Sharpe and evaluate
w_ms = solve_max_sharpe()
ret_ms, vol_ms, sharpe_ms = portfolio_stats(w_ms)

print("\n== Max-Sharpe (tangency) ==")
print(f"Return: {ret_ms:.2%} | Vol: {vol_ms:.2%} | Sharpe: {sharpe_ms:.3f}")
print("Weights (largest first):")
for tkr, wt in sorted(zip(assets, w_ms), key=lambda x: -x[1]):
    if wt > 1e-6:
        print(f"  {tkr:<8s} {ticker_to_name[tkr]} {wt:6.2%}")
print("Sum of weights:", round(w_ms.sum()*100, 2), "%")

