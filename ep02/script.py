"""Episode 2: The Night Asia's Banks Went Dark (AI-agent bank attacks, Asia + Europe, autumn 2026).
One entry per spoken beat. Each beat: say (narration) + shots (shown in order, splitting the beat's time).
Shot kinds (see studio/edit.py):
  pic(file)      Flow clay still <assets>/pics2/<file>.jpg with a slow camera move
  aiv(key)       Flow clip <assets>/clips/<key>.mp4
  vid(name)      Pixabay stock video, id from VIDS, file <assets>/media/v<id>.mp4
  g(kind, **kw)  code-drawn graphic (studio/gfx.py)
tag = date/place label on the beat's first shot; ch = chapter name shown on the next shot.
Facts as reported up to 22 Dec 2026; unconfirmed items are worded as such."""

STYLE = ("cinematic 3D clay render, stylized clay human figures with smooth simple faces, no text, no logos, "
         "moody cold blue and teal light with warm practical lights, soft haze, shallow depth of field, 35mm film look")

def pic(f, move='push', amb=None): return dict(k='img', file=f, move=move, **({'amb': amb} if amb else {}))
def aiv(key, start=0.0, amb=None): return dict(k='aiv', key=key, start=start, **({'amb': amb} if amb else {}))
def vid(name, amb=None, start=None): return dict(k='vid', vid=name, **({'amb': amb} if amb else {}), **({'start': start} if start is not None else {}))
def g(kind, **kw): return dict(k='g', kind=kind, **kw)
def B(say, *shots, tag=None, ch=None, pause=0.0): return dict(say=say, shots=list(shots), tag=tag, ch=ch, pause=pause)

ASIA = [('SEOUL', 126.98, 37.57), ('HONG KONG', 114.17, 22.3), ('SINGAPORE', 103.82, 1.35), ('PESHAWAR', 71.58, 34.0),
        ('PUNE', 73.86, 18.52), ('DHAKA', 90.41, 23.81)]
EUROPE = [('BRUSSELS', 4.35, 50.85), ('BREST', -4.49, 48.39), ('STOCKHOLM', 18.07, 59.33), ('ATHENS', 23.73, 37.98),
          ('PRAGUE', 14.42, 50.08), ('MUNICH', 11.58, 48.14), ('LONDON', -0.12, 51.5)]
OPEN3 = [('SINGAPORE', 103.82, 1.35), ('PUNE', 73.86, 18.52), ('DHAKA', 90.41, 23.81), ('LONDON', -0.12, 51.5)]

BEATS = [
    # ---------------------------------------------------------------- cold open
    B("December 2026.", g('black'), pause=0.3),
    B("In Singapore, customers of one of the world's biggest banks open their app, and find it locked. For almost two days, they can't get in.",
      vid('singapore', amb='citynight0'), pic('P01', amb='citynight0'), tag=("SINGAPORE", "DECEMBER 2026")),
    B("In Pune, India, nine hundred and twenty-five million rupees slip out of a state-run bank in more than a thousand separate transfers.",
      vid('india'), g('ledger', title="OUTGOING TRANSFERS \u2014 CORPORATE PORTAL", total="\u20b992.5 CRORE", n=1113, cur='\u20b9'), tag=("PUNE, INDIA", "DECEMBER 2026")),
    B("In Dhaka, Bangladesh, one night, more than thirty banks switch off their apps at once. By morning, people are queuing outside the banks for cash.",
      vid('dhaka', amb='crowd1'), aiv('queue', amb='crowd1'), tag=("DHAKA, BANGLADESH", "DECEMBER 2026")),
    B("And in London, a government minister suggests something no one expected to hear: maybe you should open a second bank account. Just in case.",
      vid('london', amb='rain1'), pic('P03', amb='rain1'), tag=("LONDON", "DECEMBER 2026")),
    B("Different countries. Different banks. The same few weeks.", g('map', mode='seq', cities=OPEN3, view='world')),
    B("And investigators across the world are now asking the same question.", pic('P30', amb='server1')),
    B("Is this what bank robbery looks like, when the robber is an AI?", aiv('agents', amb='server1'), pause=0.6),
    B("", g('title', text="THE NIGHT ASIA'S BANKS WENT DARK"), pause=2.5),

    # ---------------------------------------------------------------- 1: the tool
    B("This story starts in the summer of 2026, with a piece of free software. It was called ARTEX.",
      vid('code'), g('card', title="ARTEX", lines=["FREE \u00b7 OPEN SOURCE", "RELEASED: SUMMER 2026", "PURPOSE: PENETRATION TESTING"]), ch=("CHAPTER ONE", "THE TOOL")),
    B("It was built for something called penetration testing. Companies pay security experts to break into their own systems, so they can find the weak spots before criminals do.",
      pic('P31', amb='office1')),
    B("ARTEX did that work with AI. Not one AI, but several, working together as a team. These are called AI agents: programs that don't just answer questions, but take actions on their own.",
      pic('P05', amb='server1')),
    B("Give ARTEX a target, and its agents could scan it, look for a weakness, try a way in, and decide what to do next. Again and again. Thousands of times. Without getting tired. Without sleeping.",
      g('agents'), pic('P04', amb='typing1')),
    B("To understand what that means, consider one case the BBC later examined. According to a log it analysed, one attacker typed just one hundred and sixty-six instructions into AI tools.",
      g('stat', big="166", small="INSTRUCTIONS TYPED BY ONE ATTACKER \u00b7 PER A LOG ANALYSED BY THE BBC")),
    B("Those instructions turned into more than one hundred and twenty thousand actions against a university in Japan.",
      g('stat', big="120,000+", small="ACTIONS CARRIED OUT BY AI TOOLS AGAINST A JAPANESE UNIVERSITY")),
    B("One person. A hundred and twenty thousand moves.", g('black'), pause=0.4),
    B("ARTEX was open source. It was posted online. Its page proudly said it had won an AI hacking competition run by Baidu, the Chinese tech giant.",
      pic('P10')),
    B("Anyone could download it. And by the autumn, someone had.", vid('code2'), pause=0.3),

    # ---------------------------------------------------------------- 2: south korea
    B("In late September 2026, South Korea's banks started to fall.", vid('seoul', amb='citynight0'), ch=("CHAPTER TWO", "FIRST STRIKE"), tag=("SEOUL", "SEPTEMBER 2026")),
    B("Shinhan. KB Kookmin. Hana. BNK Busan. Savings banks. Lenders. One after another, they reported break-ins. Customer records were stolen. Some systems went offline.",
      g('wall', names=["SHINHAN", "KB KOOKMIN", "HANA", "BNK BUSAN", "SAVINGS BANK", "LENDER", "SAVINGS BANK", "CARD CO."]), pic('P07', amb='office1')),
    B("By the middle of October, the country's financial regulator confirmed that sixteen financial firms had been breached in just a few weeks.",
      g('stat', big="16", small="FINANCIAL FIRMS BREACHED \u00b7 SOUTH KOREA \u00b7 CONFIRMED MID-OCTOBER 2026")),
    B("Then investigators found a clue. On a server linked to one of the attacks, a Korean security researcher spotted text written in Chinese. It pointed to ARTEX.",
      pic('P08', amb='server1')),
    B("The American security company CrowdStrike investigated. Its conclusion, given with moderate confidence: a Chinese-speaking attacker, motivated by money, had used ARTEX together with several AI models, including the coding assistant Claude Code, to speed up the break-ins.",
      g('report', which='crowdstrike'), pic('P04', move='pull', amb='typing1')),
    B("Reports later described the suspect as a twenty-six-year-old in southern China.", pic('P09', amb='citynight0')),
    B("One person. With a team of AI agents.", aiv('agents', start=3.0), pause=0.3),
    B("The day after CrowdStrike's report, ARTEX's developer shut the project down to the public, saying the tool had been misused.",
      g('notice', title="PROJECT NOTICE", lines=["This project will no longer be updated.", "It will be converted to closed source.", "Reason: misuse of the tool."], tone='paper')),
    B("But it had already been online for months. Copies were out there. Imitations were being built.", g('copies')),
    B("The door had been opened. And it could not be closed again.", pic('P10', move='pull'), pause=0.4),

    # ---------------------------------------------------------------- 3: europe, first shocks
    B("While Korea was counting its losses, Europe was facing its own strange autumn.", vid('brussels'), ch=("CHAPTER THREE", "EUROPE'S STRANGE AUTUMN")),
    B("In October, the European Commission, the government of the European Union, found that its staff systems had been hit. Its spokesman later put it plainly:",
      pic('P11', amb='office1'), tag=("BRUSSELS", "OCTOBER 2026")),
    B("\"This was an AI-generated cyber campaign.\"", g('quote', text="This was an AI-generated cyber campaign.", who="EUROPEAN COMMISSION SPOKESMAN")),
    B("That same month, something even stranger happened in France.", vid('paris')),
    B("Overnight, in hundreds of supermarkets, the fridges and freezers started to warm up. Nobody had touched them. They had been taken over remotely, through the internet.",
      vid('freezer'), g('temp', start=-18, end=12), tag=("FRANCE", "OCTOBER 2026")),
    B("Three weeks later, on the second of November, it happened again. This time across Europe. Sweden, Belgium, Ireland, Italy, Estonia and more.",
      g('map', mode='seq', cities=[('FRANCE', 2.35, 48.85), ('BELGIUM', 4.35, 50.85), ('IRELAND', -6.26, 53.35), ('SWEDEN', 18.07, 59.33), ('ITALY', 12.5, 41.9), ('ESTONIA', 24.75, 59.44)], view='europe')),
    B("In one Swedish store, freezers were set to fifty degrees Celsius. Shop staff threw away tonnes of spoiled food.",
      g('temp', start=-18, end=50), pic('P13', amb='office1')),
    B("Who did it is still disputed. Some officials pointed to pro-Russian hacktivists. Others to Iran. Nobody has proven it.",
      g('stamp', text="DISPUTED")),
    B("But the message was clear. Anything connected to the internet could now be a target.", pic('P12', move='pull')),
    B("And on the first of November, the attackers went after the money.", g('black'), pause=0.4),
    B("Crédit Mutuel Arkéa is a major French banking group, based in Brittany. Over three days, from the first to the third of November, attackers moved money out of the bank's own account.",
      pic('P14', amb='rain1'), tag=("BRITTANY, FRANCE", "1\u20133 NOVEMBER 2026")),
    B("They didn't break in through the front door. They came in through the side. Through the platform of an outside IT company that worked for the bank.",
      g('side')),
    B("The stolen money was sent to other banks across Europe. Some of it was turned into cryptocurrency.", pic('P15', amb='server1')),
    B("At first, the bank said it had lost around one hundred million euros. Prosecutors in Paris now estimate the losses at two hundred and twenty million.",
      g('stat', big="\u20ac220 MILLION", small="PRELIMINARY LOSS ESTIMATE \u00b7 PARIS PROSECUTORS \u00b7 DECEMBER 2026")),
    B("The bank's chairman said the attack was \"very likely aided by advanced AI.\"",
      g('quote', text="Very likely aided by advanced AI.", who="CHAIRMAN, CR\u00c9DIT MUTUEL ARK\u00c9A")),
    B("In December, French investigators placed nine people under formal investigation. Five are in custody. The people who planned it have not been publicly named.",
      g('card', title="THE INVESTIGATION", lines=["9 PEOPLE UNDER FORMAL INVESTIGATION", "5 IN CUSTODY", "PLANNERS: NOT PUBLICLY NAMED"])),

    # ---------------------------------------------------------------- 4: the wave reaches asia
    B("At the end of October, the crypto world had its own shock. On the twenty-ninth, about six point three billion dollars was drained from Binance, the world's biggest crypto exchange, mostly in about twenty minutes.",
      pic('P16', amb='server1'), ch=("CHAPTER FOUR", "THE WAVE")),
    B("Analysts blamed North Korea's state hackers, not ARTEX. But it set the mood for what was coming.",
      g('stat', big="$6.3 BILLION", small="TAKEN FROM BINANCE \u00b7 29 OCTOBER 2026 \u00b7 BLAMED ON NORTH KOREA BY ANALYSTS")),
    B("Because in the weeks that followed, Asia's financial centres were hit one after another.", g('map', mode='seq', cities=ASIA[:3], view='asia')),
    B("On the twenty-seventh of November, Hong Kong's Octopus payment network, the card millions of people use to ride the train and buy coffee.",
      vid('hongkong', amb='citynight0'), pic('P17', amb='crowd1'), tag=("HONG KONG", "27 NOVEMBER 2026")),
    B("Then two financial firms in Singapore. On the fourth of December, the Korea Development Bank, owned by the South Korean state.",
      vid('singapore2', amb='citynight0'), g('card', title="WITHIN DAYS", lines=["26 NOV \u00b7 SINGAPORE \u00b7 INVESTMENT FIRM", "30 NOV \u00b7 SINGAPORE \u00b7 BROKERAGE", "04 DEC \u00b7 SEOUL \u00b7 KOREA DEVELOPMENT BANK"])),
    B("And on the fifth of December, Standard Chartered, one of the biggest banks in Asia, switched off online and mobile banking for its retail customers across Asia and Africa.",
      pic('P18', amb='citynight0'), tag=("ASIA & AFRICA", "5 DECEMBER 2026")),
    B("Singapore. Hong Kong. India. Pakistan. Kenya. Some customers were locked out for about forty-five hours.",
      g('outage', places=["SINGAPORE", "HONG KONG", "INDIA", "PAKISTAN", "KENYA"], hours=45)),
    B("The bank said it was adding security measures, as a precaution. It did not confirm an attack. But its shares fell three percent.",
      g('notice', title="SERVICE NOTICE", lines=["Online and mobile banking are", "temporarily unavailable while we", "add security measures."], tone='screen')),
    B("Two days later, Pakistan's Bank of Khyber shut its digital banking after detecting malicious activity.",
      pic('P19', amb='office1'), tag=("PESHAWAR, PAKISTAN", "7 DECEMBER 2026")),
    B("The wave was moving west.", g('map', mode='seq', cities=ASIA[:4], view='asia'), pause=0.3),

    # ---------------------------------------------------------------- 5: india
    B("Between the fourteenth and seventeenth of December, attackers got into a payment portal used by corporate customers of the Bank of Maharashtra, a state-run bank in Pune.",
      vid('india', start=6.0), pic('P20', amb='office1'), ch=("CHAPTER FIVE", "INDIA"), tag=("PUNE, INDIA", "14\u201317 DECEMBER 2026")),
    B("According to reports, they got around the bank's two-person approval system and its one-time passwords.", g('approve')),
    B("Then they moved fast. One thousand, one hundred and thirteen transactions. Ninety-two and a half crore rupees. Spread across accounts at fifty-seven different banks, to make it harder to follow.",
      g('ledger', title="OUTGOING TRANSFERS \u2014 CORPORATE PORTAL", total="\u20b992.5 CRORE", n=1113, cur='\u20b9'), g('scatter', label="\u20b992.5 CR", n=57)),
    B("Among the accounts drained: one belonging to the Board of Control for Cricket in India, the richest cricket board on Earth. And a state government programme for building rural roads.",
      vid('cricket'), pic('P21')),
    B("Most of the money was recovered. But by one count, this was the fourth Indian bank hit in five months.",
      g('stat', big="4", small="INDIAN BANKS HIT IN FIVE MONTHS \u00b7 BY ONE COUNT")),
    B("And next door, something much bigger was about to happen.", g('map', mode='seq', cities=ASIA, view='asia'), pause=0.4),

    # ---------------------------------------------------------------- 6: bangladesh
    B("In Bangladesh, the warnings had come early. In November, the government's cyber emergency team told banks to prepare for attacks driven by artificial intelligence.",
      vid('dhaka2', amb='citynight0'), ch=("CHAPTER SIX", "THE BIGGEST SHUTDOWN"), tag=("DHAKA, BANGLADESH", "NOVEMBER 2026")),
    B("On the third of December, hackers took fifty thousand taka each from seventy-six customers of Islami Bank, the country's biggest private bank.",
      g('stat', big="76 \u00d7 \u09f350,000", small="TAKEN FROM CUSTOMERS' ACCOUNTS \u00b7 3 DECEMBER 2026")),
    B("On the ninth, the government raised a critical alert. Attackers had broken into several state institutions, using weak passwords and old, unpatched software.",
      g('stamp', text="CRITICAL"), pic('P22', amb='server1')),
    B("They created hidden accounts so they could come back. On some government websites, they even left adverts for online gambling.",
      pic('P23')),
    B("Then the banks.", g('black'), pause=0.3),
    B("On the night of the nineteenth, at Bangladesh Development Bank, reports describe the hackers testing first. One taka. Then one hundred. Then they emptied six accounts, up to twenty transfers from a single account.",
      g('ledger', title="ACCOUNT ACTIVITY \u2014 NIGHT OF 19 DECEMBER", total="", n=20, cur='\u09f3', test=True)),
    B("Customers said the one-time passwords that should have protected every transfer never even reached their phones.",
      g('phone', who='Messages', lines=["Waiting for verification code\u2026"])),
    B("A newspaper editor in Dhaka said one million taka left his account in five minutes.",
      pic('P24', amb='citynight0'), g('stat', big="\u09f31,000,000", small="GONE IN FIVE MINUTES \u00b7 AS DESCRIBED BY A DHAKA NEWSPAPER EDITOR")),
    B("On the night of Sunday, the twentieth of December, the country's banks began switching off. Apps. Internet banking. Agent banking.",
      g('switchoff', n=35)),
    B("By the next day, at least thirty-five banks had suspended or restricted digital services.",
      g('stat', big="35 BANKS", small="DIGITAL SERVICES SUSPENDED OR RESTRICTED \u00b7 BANGLADESH \u00b7 21 DECEMBER 2026")),
    B("Customers couldn't move money into bKash, the mobile wallet tens of millions of people rely on. Families couldn't collect money sent from abroad.",
      pic('P25', amb='crowd1')),
    B("In the first twenty days of December, remittances were down twenty-one percent from a year before.",
      g('stat', big="\u221221%", small="REMITTANCES, 1\u201320 DECEMBER, COMPARED WITH A YEAR EARLIER")),
    B("And outside the banks, people queued for cash.", pic('P02', amb='crowd1'), aiv('queue', start=2.5, amb='crowd1')),
    B("A government data centre official told reporters the attack was carried out using AI agents. That claim has not been independently confirmed. Nobody has been named.",
      g('stamp', text="NOT CONFIRMED")),

    # ---------------------------------------------------------------- 7: europe on alert
    B("In Europe, December did not bring relief.", vid('europe'), ch=("CHAPTER SEVEN", "EUROPE ON ALERT")),
    B("In Greece, the national tax portal was knocked offline. The government said it faced around twenty thousand break-in attempts in ten to fifteen minutes. Its digital minister pointed to AI tools.",
      vid('athens'), g('stat', big="20,000", small="BREAK-IN ATTEMPTS IN 10\u201315 MINUTES \u00b7 GREEK TAX PORTAL"), tag=("ATHENS", "DECEMBER 2026")),
    B("In the Czech Republic, the interior ministry took systems offline. The prime minister said the intruders had been inside for seventeen months, and warned that the banking sector could have been harmed.",
      vid('prague'), g('stat', big="17 MONTHS", small="HOW LONG INTRUDERS WERE INSIDE \u00b7 CZECH INTERIOR MINISTRY"), tag=("PRAGUE", "DECEMBER 2026")),
    B("In Germany, Munich Re, one of the world's biggest insurers, shut down its internet-connected systems after attacks.",
      pic('P26', amb='office1'), tag=("MUNICH", "7 DECEMBER 2026")),
    B("In Britain, the investment platform Hargreaves Lansdown said hackers had accessed customer names, dates of birth, and account balances. The money itself, it said, was safe.",
      g('card', title="DATA ACCESSED", lines=["NAMES", "DATES OF BIRTH", "ACCOUNT BALANCES", "FUNDS: SAFE, SAYS THE COMPANY"])),
    B("A government department that pays pensions and benefits had to take systems offline. Prime Minister Andy Burnham told lawmakers that attack was \"enabled using AI tools.\"",
      pic('P28', amb='rain1'), tag=("LONDON", "LATE NOVEMBER 2026")),
    B("Then came the warnings.", g('black'), pause=0.3),
    B("The Ministry of Defence's new head of innovation, Anthony Reeves, had described what he called a \"seven-minute war\".",
      g('stat', big="7 MINUTES", small="\"THE SEVEN-MINUTE WAR\" \u00b7 A WARNING SCENARIO, NOT A REAL ATTACK")),
    B("An AI-driven attack, he said, could take down a country's power, transport, banks, communications and water, all within minutes. Faster than any government could react.",
      g('grid', items=["POWER", "TRANSPORT", "BANKS", "COMMUNICATIONS", "WATER"])),
    B("Britain's AI minister suggested people might consider opening a second bank account, in case their main bank was hit. The Prime Minister's office quickly said that was not official advice.",
      pic('P03', move='pull', amb='rain1')),
    B("But after a meeting of world leaders in December, Burnham himself said:", pic('P29')),
    B("\"We are potentially months, possibly weeks, away from quite a dangerous incident.\"",
      g('quote', text="Potentially months, possibly weeks, away from quite a dangerous incident.", who="UK PRIME MINISTER ANDY BURNHAM, DECEMBER 2026")),
    B("He added that he was not telling anyone to take out cash.", pic('P03', move='pan')),

    # ---------------------------------------------------------------- 8: america and the numbers
    B("In the United States, the FBI issued two warnings. Attackers, it said, were using AI agent tools to run break-ins from start to finish, from the first scan to stealing the data.",
      pic('P30', amb='server1'), ch=("CHAPTER EIGHT", "THE NUMBERS"), tag=("UNITED STATES", "NOVEMBER\u2013DECEMBER 2026")),
    B("In some cases, they reached the most powerful access inside a network in under three hours.",
      g('stat', big="UNDER 3 HOURS", small="TO THE MOST POWERFUL ACCESS INSIDE A NETWORK \u00b7 FBI WARNING, 5 DECEMBER 2026")),
    B("The security firm CrowdStrike reported a nearly hundred-fold jump in AI-assisted intrusions since July.",
      g('bars', label="AI-ASSISTED INTRUSIONS", note="NEARLY 100\u00d7 SINCE JULY \u00b7 CROWDSTRIKE")),
    B("According to The Wall Street Journal, several of America's largest banks believe state-backed hackers, including from China, are behind many of the attacks hitting them. China's embassy said it does not condone hacking.",
      vid('newyork', amb='citynight0')),
    B("And the International Monetary Fund pointed to a frightening number. For more than seventy percent of the software weaknesses exploited this year, companies had almost no time to fix them before the attacks began.",
      g('stat', big="70%+", small="OF WEAKNESSES EXPLOITED IN 2026 LEFT ALMOST NO TIME TO FIX \u00b7 IMF")),
    B("In 2021, they usually had close to three hundred days. Three hundred days, down to almost nothing.",
      g('countdown', start=300, label="DAYS TO FIX A WEAKNESS")),
    B("AI hasn't just made attacks faster. It has made the time to defend almost disappear.", aiv('agents', start=5.0)),

    # ---------------------------------------------------------------- 9: who is behind it
    B("So, is it all one campaign? The honest answer is: we don't know.", g('stamp', text="UNKNOWN"), ch=("CHAPTER NINE", "WHO IS BEHIND IT?")),
    B("Only the South Korean attacks have been publicly linked to ARTEX by investigators. The attacks in India and Bangladesh have not been tied to it. Neither has the theft in France.",
      g('links')),
    B("Some cases may be ordinary fraud: stolen codes, fake apps, borrowed accounts. Some victims may blame AI without proof.", pic('P32')),
    B("Criminal gangs, state-backed hackers, and political hacktivists may all be using the same new tools, for very different reasons.",
      pic('P04', move='pan', amb='typing1')),
    B("No government has officially named who is behind this wave.", g('map', mode='seq', cities=ASIA + EUROPE, view='world')),
    B("But one thing is clear. The tools that once needed a team of experts are now in far more hands. And they work at machine speed.",
      g('copies')),

    # ---------------------------------------------------------------- 10: protect yourself
    B("So what can you do? Never share a one-time password. Not with a caller. Not with a message. Not with someone who says they're from your bank. Your bank will never ask for it.",
      pic('P32', move='pull'), ch=("", "PROTECT YOURSELF")),
    B("Lower your daily transfer limit if your bank allows it. Turn on alerts for every transaction.", g('board', step='bank1')),
    B("Use only your bank's official app. And never install a screen-sharing or remote-access app because someone told you to.", g('board', step='bank2')),
    B("Keep a little cash at home, and know how to reach your bank by phone and in person, in case the apps go dark.", pic('P33')),
    B("If money disappears, call your bank immediately, on the number printed on your card. The faster they know, the better the chance it can be frozen.",
      g('board', step='bank3')),

    # ---------------------------------------------------------------- ending
    B("Ten years ago, in 2016, hackers broke into the central bank of Bangladesh. They used its own payment system to steal eighty-one million dollars from its account at the Federal Reserve Bank of New York.",
      pic('P34', amb='citynight0'), g('map', mode='route2', a=('DHAKA', 90.41, 23.81), b=('NEW YORK', -74.0, 40.7)), ch=("", "UNTOLD"), tag=("DHAKA", "FEBRUARY 2016")),
    B("It became one of the most famous bank heists in history. It took months of planning, by a team of skilled hackers.",
      g('stat', big="$81 MILLION", small="STOLEN FROM BANGLADESH BANK'S ACCOUNT AT THE NEW YORK FED \u00b7 2016")),
    B("Today, one person with a free AI tool can try the same doors in hours. In many countries at once.", aiv('agents', start=1.0)),
    B("Asia's banks are coming back online. The apps will work again. The queues will shrink.", vid('dhaka', amb='citynight0')),
    B("But the tools are still out there. And Europe's leaders are already warning that the next attack could be bigger.",
      g('map', mode='seq', cities=ASIA + EUROPE, view='world')),
    B("So the next time your banking app goes quiet…", pic('P01', move='push', amb='citynight0')),
    B("…who is on the other side?", g('black'), pause=1.4),
    B("", g('end'), pause=4.0),
]

# Pixabay stock video ids (filled after hand-picking on pixabay.com)
VIDS = dict(singapore=308609, singapore2=198477, india=24544, dhaka=53176, dhaka2=339016, london=145582, paris=106217,
            brussels=372254, europe=182580, athens=365564, prague=23670, newyork=202824, code=129370, code2=37106,
            cricket=189845, freezer=20910, hongkong=267744, seoul=337459, stocks=307616)
for _b in BEATS:
    for _s in _b['shots']:
        if _s['k'] == 'vid' and isinstance(_s['vid'], str): _s['vid'] = VIDS[_s['vid']]

# Flow (Nano Banana) stills, saved as <assets>/pics2/<key>.jpg
PICS = {
    'P01': "a young woman sitting on a sofa in a Singapore high-rise apartment at night, holding a smartphone whose screen shows a grey locked padlock icon, city skyline through the window",
    'P02': "a long queue of people waiting outside a bank branch on a busy Dhaka street in the morning, rickshaws passing, people holding phones, worried mood",
    'P03': "a man at a kitchen table in a London terraced house on a rainy evening, reading the news on a tablet with a worried look, rain on the window",
    'P04': "a hooded figure seen from behind in a dark room facing several monitors filled with network maps and scrolling code, cold blue light",
    'P05': "inside a computer screen, a team of small glowing clay robot assistants working together at tiny desks, passing glowing data cards along a conveyor",
    'P07': "staff in a South Korean bank operations room at night gathered around monitors showing red error windows, tense mood",
    'P08': "a security researcher at a desk examining lines of code on a monitor in a dim lab, magnifying glass on the desk, one line of code highlighted in red",
    'P09': "a young man seen from behind in a small apartment at night with three laptops glowing, neon signs of a southern Chinese city outside the window",
    'P10': "a glowing open code window floating in darkness, a big metal padlock closing over it while many glowing copies of the window drift away in all directions",
    'P11': "a long corridor in a modern European government office building in Brussels, office screens glowing red, staff looking at their monitors",
    'P12': "a supermarket freezer aisle at night, frost melting and dripping from the glass doors, the temperature display glowing red, empty store",
    'P13': "supermarket staff at dawn throwing away spoiled frozen food into large bins at the back of a store, cardboard boxes, cold light",
    'P14': "a modern bank headquarters building in a coastal town in Brittany at dusk, rain, lights on in the windows",
    'P15': "glowing streams of light flowing out of a bank building, passing through several other bank buildings and turning into glowing coins, night, map-like ground",
    'P16': "a dark crypto trading room with many screens showing red falling charts and draining coin icons, a lone trader holding his head",
    'P17': "a Hong Kong metro station with commuters at the ticket gates, a card reader glowing red, rush hour",
    'P18': "the financial district of Singapore at dusk seen from the water, glass towers, a soft red alert glow in some windows",
    'P19': "staff in a small bank branch in Peshawar gathered around a computer screen showing a warning, ceiling fans, evening",
    'P20': "an accountant in a corporate office in Pune looking at a payment portal with a very long list of transactions on the screen, late night",
    'P21': "an empty cricket stadium at night with floodlights on, green field, no people",
    'P22': "an old government server room in Dhaka with dusty server racks, tangled cables, a blinking red warning light",
    'P23': "a laptop on an office desk showing an official looking website covered with garish flashing casino and gambling banners, dark office",
    'P24': "a man in his Dhaka home at night staring at his smartphone in shock, the glow of the screen on his face, ceiling fan",
    'P25': "a small mobile money agent shop on a Dhaka street with its shutter half closed, people waiting outside with phones, evening",
    'P26': "the lobby of a large German insurance headquarters in Munich, staff walking past screens that show a system offline message",
    'P28': "a government office in London with rows of computers switched off and a few staff talking, grey morning light through tall windows",
    'P29': "a round table summit of world leaders seen from a distance, simple clay figures, flags softly blurred in the background, serious mood",
    'P30': "a cyber operations centre with a huge wall screen showing a world map with red attack lines, analysts at desks, dark room",
    'P31': "two security testers in an office examining a bank's own computer systems on large screens, friendly daytime mood",
    'P32': "a hand holding a smartphone showing an incoming text message with a code, a second hand reaching towards it, dark room, tense",
    'P33': "a small amount of cash in an envelope on a kitchen table next to a phone and a bank card, warm evening lamp light",
    'P34': "the Bangladesh central bank building in Dhaka at night in 2016, tall modern tower, street lights, light traffic",
}
# Flow clips: key -> (start picture, motion)
CLIPS = {
    'queue': ('P02', "people in the queue shuffle forward slowly, rickshaws pass by in the street, slight handheld camera push"),
    'agents': ('P04', "the monitors multiply and fill with racing code, small glowing windows open and close by themselves, slow push in"),
}
MUSIC = []

def words(): return sum(len(b['say'].split()) for b in BEATS)
if __name__ == '__main__':
    n = words(); print('beats', len(BEATS), 'words', n, 'min at 150 wpm', round(n / 150, 1))
    from collections import Counter
    c = Counter((s['k'] if s['k'] != 'g' else 'g:' + s['kind']) for b in BEATS for s in b['shots']); print(c)
    used = sorted(set(s['file'] for b in BEATS for s in b['shots'] if s['k'] == 'img')); print('pics', len(used), [u for u in used if u not in PICS])
    print('vids', sorted(set(s['vid'] for b in BEATS for s in b['shots'] if s['k'] == 'vid')))
