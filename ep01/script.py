"""Episode 1: The $25 Million Video Call (Arup deepfake heist, Hong Kong, 2024).
One entry per spoken beat. Each beat: say (narration) + shots (shown in order, splitting the beat's time).
Shot kinds:
  img(prompt, move)        AI still (3D-render style) with a slow camera move / 2.5D parallax
  aiv(key, prompt, motion) AI still turned into a short moving clip (image-to-video); falls back to img if missing
  stock(query)             Pixabay stock video
  g(kind, **kw)            code-drawn graphic: call, email, invite, transfers, accounts, stat, quote, card, map, board, phone, report
tag = date/place label laid over the beat's first shot; ch = chapter card shown before the beat.
Facts and sources are listed in ep01/SOURCES.md."""

STYLE = ("cinematic 3D render, stylized clay-like human figures with smooth simple faces, no text, no logos, "
         "moody cold blue and teal lighting with warm practical lights, volumetric haze, shallow depth of field, "
         "35mm film look, high detail, octane render")
MOOD = dict(grade='cold', accent=(0.95, 0.66, 0.23), music='tension')

def img(p, move='push'): return dict(k='img', p=p, move=move)
def aiv(key, p, motion): return dict(k='aiv', key=key, p=p, motion=motion)
def stock(q, alt=None): return dict(k='stock', q=q, alt=alt)
def g(kind, **kw): return dict(k='g', kind=kind, **kw)
def B(say, *shots, tag=None, ch=None, pause=0.0): return dict(say=say, shots=list(shots), tag=tag, ch=ch, pause=pause)

HK_NIGHT = "Hong Kong skyline at night seen from Victoria Harbour, dense glowing skyscrapers, mist, reflections on the water"
OFFICE = "modern open-plan finance office in a Hong Kong tower at night, rows of empty desks, one desk lit by a monitor, city lights through the windows"
WORKER = "a lone office worker seen from behind sitting at a desk, face lit only by a computer monitor, dark office, city lights outside"

BEATS = [
    # ---------------------------------------------------------------- cold open
    B("January, 2024. Hong Kong.", stock("hong kong night city", alt=HK_NIGHT), tag=("HONG KONG", "JANUARY 2024")),
    B("A finance worker logs into a video call.", aiv('join', WORKER, "slow push in, the monitor light flickers on as the call connects")),
    B("On the screen, he sees faces he knows. The company's chief financial officer, dialing in from London. A few colleagues.",
      g('call', state='live', focus='cfo')),
    B("Everyone looks normal. Everyone sounds normal.", g('call', state='live', focus=None)),
    B("They need his help with something urgent. Something secret.", g('call', state='talk', focus='cfo')),
    B("Over the next few days, he sends two hundred million Hong Kong dollars, about twenty-five million US dollars, to five different bank accounts.",
      g('transfers', upto=15, fast=True)),
    B("There is just one problem.", g('black'), pause=0.6),
    B("Not one of the people on that call was real.", g('call', state='glitch')),
    B("This is the story of one of the first great robberies of the AI age. No guns. No masks. No break-in. Just a video call.",
      aiv('dissolve', "a video conference grid of stylized clay figures on a laptop screen in a dark room, the figures dissolving into glowing particles",
          "the figures on the screen slowly dissolve into drifting particles, camera pushes in")),
    B("", g('title', text="THE $25 MILLION VIDEO CALL"), pause=2.5),

    # ---------------------------------------------------------------- chapter 1: the company
    B("To understand how this happened, you first need to understand who it happened to.",
      stock("london city aerial", alt="aerial view of the City of London at dusk, the river Thames, office towers"), ch=("CHAPTER ONE", "THE COMPANY")),
    B("Arup is not a small business. Founded in London in 1946, it is one of the most respected engineering firms in the world.",
      img("an elegant architecture and engineering studio with large drafting tables, models of bridges and towers, soft daylight"),
      g('card', title="ARUP", lines=["FOUNDED: LONDON, 1946", "ENGINEERING & DESIGN"])),
    B("Its engineers helped bring the Sydney Opera House to life. Since then, they have worked on bridges, airports and stadiums all over the world.",
      stock("sydney opera house", alt="the Sydney Opera House at golden hour seen from the harbour"),
      stock("bridge aerial", alt="a huge modern cable-stayed bridge at dawn, aerial view")),
    B("Thousands of employees. Offices in dozens of countries.", g('map', mode='dots')),
    B("Which means money moves through a company like this all the time. Large payments, between offices, between countries.",
      img("abstract visualisation of glowing money transfer lines connecting office towers across a dark world map, blue light")),
    B("For a finance team, a big transfer is not unusual. It's routine.", img(OFFICE, move='pan')),
    B("And one of those offices is in Hong Kong.", g('map', mode='route', a='LONDON', b='HONG KONG')),
    B("Hong Kong is one of the biggest financial centres on the planet. Billions of dollars move through its banks every day. A few more transfers do not stand out.",
      stock("hong kong skyscrapers", alt="looking up at glass skyscrapers in Central, Hong Kong, daytime"),
      img("a Hong Kong bank lobby with marble floors and glass walls, people as soft blurred clay figures walking through")),

    # ---------------------------------------------------------------- chapter 2: the message
    B("In January 2024, a worker in Arup's Hong Kong finance department receives a message.",
      img("inside a Hong Kong office tower in the morning, a desk with a computer showing an inbox, coffee cup, city through the glass"),
      ch=("CHAPTER TWO", "THE MESSAGE"), tag=("ARUP, HONG KONG OFFICE", "JANUARY 2024")),
    B("It appears to come from the company's chief financial officer, based in the United Kingdom.", g('email', step=0)),
    B("The message talks about a confidential transaction. Something that needs to be handled quickly, and quietly.", g('email', step=1)),
    B("And here is the important part. At first, the worker is suspicious.",
      img("close-up of a clay figure office worker leaning back from a monitor, arms crossed, doubtful posture, cold monitor light")),
    B("A secret deal. A request to move money. A message out of nowhere. It has all the signs of a phishing scam, the kind every company warns its staff about.",
      g('card', title="PHISHING", lines=["URGENT", "SECRET", "MOVE MONEY NOW"], warn=True)),
    B("So he doesn't simply trust an email.", img(WORKER, move='push')),
    B("But the people behind it had planned for that. They invite him to a video conference.", g('invite')),

    # ---------------------------------------------------------------- chapter 3: the call
    B("He joins the call.", aiv('click', "close-up of a hand on a computer mouse in a dark office, the screen glow on the desk",
                                "the finger clicks the mouse, the screen light flashes brighter"), ch=("CHAPTER THREE", "THE CALL")),
    B("And there they are. The CFO. Other senior staff. People he recognises. The faces he knows. The voices he knows.",
      g('call', state='live', focus='cfo'), g('call', state='live', focus='all')),
    B("Picture it from his side. A normal workday. A meeting invite from the top of the company. You click join, and the room is already full.",
      img("point of view of an office worker looking at a laptop showing a video meeting grid of stylized clay figures, a coffee mug beside it")),
    B("Until then, most scams like this used one fake voice, or one fake face, on a one-to-one call. This was different. This was a whole meeting.",
      g('call', state='live', focus='all')),
    B("Hong Kong police would later describe what happened in that meeting.",
      stock("hong kong police", alt="a Hong Kong police station entrance at night, blue light, wet street")),
    B("The worker is asked to introduce himself. But the others barely talk with him. Mostly, they give instructions.",
      g('call', state='talk', focus='cfo')),
    B("And then, the meeting ends. Abruptly.", g('call', state='ended'), pause=0.5),
    B("It was short. It was a little strange. But it worked.", img(WORKER, move='pull')),
    B("Because how do you doubt your own boss, when you have just seen his face, and heard his voice?",
      aiv('doubt', "a clay figure office worker sitting alone at a desk in a dark office, a laptop showing an ended video call",
          "very slow push in, the worker slowly lowers his head, monitor light flickers")),
    B("Whatever doubt he had, it was gone.", g('black'), pause=0.6),
    B("Think about how clever this was. The email alone wasn't enough. The worker didn't believe it. So the scammers didn't argue with his doubt. They answered it.",
      g('board', step='psych0'), ch=("", "WHY IT WORKED")),
    B("They used four simple pressures. Authority: the request came from the very top.", g('board', step='psych1')),
    B("Secrecy: it was confidential, so he couldn't talk about it with the people around him.", g('board', step='psych2')),
    B("Urgency: it had to be done quickly, with no time to stop and think.", g('board', step='psych3')),
    B("And the most powerful one of all. Other people. A whole room of senior colleagues, all calm, all agreeing. When everyone around you acts like something is normal, it feels normal.",
      g('board', step='psych4')),
    B("Police called it a kind of peer pressure. And it was built entirely out of pixels.", g('call', state='live', focus='all')),

    # ---------------------------------------------------------------- chapter 4: the money
    B("Over the following days, he does what he was told.",
      img("close-up of hands typing on a keyboard, a banking screen glowing, dark office"), ch=("CHAPTER FOUR", "THE MONEY")),
    B("Transfer after transfer. Fifteen in total.", g('transfers', upto=15)),
    B("To five different bank accounts, all in Hong Kong.", g('accounts')),
    B("Two hundred million Hong Kong dollars. Around twenty-five point six million US dollars.",
      g('stat', big="HK$200,000,000", small="≈ US$25.6 MILLION · 15 TRANSFERS · 5 ACCOUNTS")),
    B("Every payment looks legitimate. Every one of them was approved, by the people he saw on that call.", g('transfers', upto=15, done=True)),
    B("In scams like this, investigators say, the money rarely stays where it lands. It is usually split up and moved on again, through more accounts, often within hours.",
      g('accounts', spread=True)),
    B("For about a week, nobody notices a thing.",
      stock("city timelapse night", alt="time-lapse of Hong Kong streets at night, traffic light trails")),

    # ---------------------------------------------------------------- chapter 5: the truth
    B("Then the worker contacts the company's head office about the payments.",
      img("an office desk phone and a laptop on a desk in daylight, Hong Kong skyline outside, tense quiet mood"), ch=("CHAPTER FIVE", "THE TRUTH")),
    B("And head office has no idea what he is talking about.",
      aiv('phone', "a clay figure office worker standing by a window holding a phone to his ear, Hong Kong towers outside, overcast",
          "the worker slowly turns away from the window, shocked, the phone lowers")),
    B("There was no secret deal. The CFO never sent that message. Nobody from London had joined any video call.",
      g('call', state='empty')),
    B("On the twenty-ninth of January, the case is reported to Hong Kong police.", g('report'), tag=("REPORTED TO POLICE", "29 JANUARY 2024")),
    B("A few days later, police go public. They don't name the company. But they share one detail that makes headlines around the world.",
      stock("news camera press", alt="a row of television cameras and microphones at a press conference, flashes, dark background")),
    B("In this video conference, they said, everyone the worker saw was fake.",
      g('quote', text="\u201cEveryone you see is fake.\u201d", who="BARON CHAN, HONG KONG POLICE, FEB 2024")),
    B("For months, the world wonders which company it was. Then, in May 2024, the answer comes out.",
      img("a rain-streaked window at night with blurred city lights, a newspaper on a table, moody")),
    B("It was Arup.", g('card', title="ARUP", lines=["CONFIRMED AS THE VICTIM", "MAY 2024"])),
    B("The company confirms that fake voices and images were used. It says its finances and its operations were not affected, and that none of its internal systems were compromised.",
      g('card', title="WHAT ARUP SAID", lines=["FAKE VOICES AND IMAGES WERE USED", "FINANCES & OPERATIONS NOT AFFECTED", "NO INTERNAL SYSTEMS COMPROMISED"])),
    B("And Arup was not the only one in Hong Kong that year. In May 2024, police reported another case. A worker at a different company spent almost thirty minutes on a video call with a fake UK finance chief, and sent nearly four million Hong Kong dollars.",
      g('stat', big="HK$4,000,000", small="ANOTHER FAKE UK CFO · MAY 2024 · HONG KONG"), tag=("HONG KONG", "MAY 2024")),
    B("And that last detail might be the most frightening part of this whole story.", g('black'), pause=0.6),

    # ---------------------------------------------------------------- chapter 6: how do you fake a CFO
    B("Because nothing was hacked.",
      img("a dark server room with rows of servers and small blinking lights, perfectly quiet, cold blue"), ch=("CHAPTER SIX", "HOW DO YOU FAKE A CFO?")),
    B("No passwords were stolen. No systems were broken into. The criminals didn't hack a computer. They hacked a person.",
      aiv('mask', "a stylized clay head on a dark background, a thin glowing digital wireframe mesh slowly wrapping over its face",
          "the glowing wireframe mesh spreads over the face, camera orbits slightly")),
    B("Police believe the scammers downloaded real videos of the executives in advance. Recordings of real meetings and talks, the kind anyone can find online.",
      img("a wall of many small screens showing blurred recordings of business conference talks and meetings, dark room")),
    B("Then they used artificial intelligence to copy their faces, and to add fake voices.",
      aiv('voice', "a glowing audio waveform floating in front of a stylized clay face in a dark studio, blue and amber light",
          "the waveform pulses and morphs as if speaking, slow push in")),
    B("Police said most of the call probably wasn't even live. It was closer to a recorded performance, built to look like a meeting.",
      g('call', state='replay')),
    B("The word deepfake only appeared in 2017, on an internet forum, where people used early AI tools to swap faces in videos.",
      img("a dark bedroom at night with an old gaming computer, a screen glowing with a blurry face being swapped, no readable text"), tag=("THE FIRST DEEPFAKES", "2017")),
    B("Back then, it took powerful computers, a lot of skill, and days of work. And the results often looked strange.",
      img("a messy desk with several graphics cards and cables, a glowing computer case, fans spinning, dim room")),
    B("But every year, the tools got better, faster, and easier to use. Today, apps can do in minutes what once took experts days.",
      g('stat', big="2017 → 2024", small="FROM DAYS OF WORK TO MINUTES")),
    B("And making something like that is not as hard as it sounds.", g('black'), pause=0.4),
    B("After the attack, Arup's own chief information officer, Rob Greig, decided to test it himself.",
      img("a silhouette of a man at a laptop in a dark home office at night, face hidden in shadow, screen glow")),
    B("Using free, open source software, he tried to make a live deepfake of himself.",
      img("close-up of a laptop screen showing face-mapping software with a wireframe face, dark room, no readable text")),
    B("It took him about forty-five minutes.", g('stat', big="45 MINUTES", small="TO MAKE A LIVE DEEPFAKE WITH FREE SOFTWARE")),
    B("Forty-five minutes, to become someone else.", g('black'), pause=0.8),

    # ---------------------------------------------------------------- chapter 7: it was coming
    B("And the warning signs had been there for years.", stock("old computer", alt="an old office at night with a 2010s desktop computer, dim light"),
      ch=("CHAPTER SEVEN", "THE WARNING SIGNS")),
    B("In 2019, the boss of a British energy company got a phone call from his German boss. Or so he thought.",
      img("a European office in 2019, a man in a suit on a phone call by a window, grey daylight, face turned away"), tag=("UNITED KINGDOM", "2019")),
    B("The voice asked him to urgently send money to a supplier. He sent about two hundred and forty thousand dollars.",
      g('stat', big="\u20ac220,000", small="≈ US$243,000 · ONE PHONE CALL")),
    B("The voice, according to reports, had been cloned with AI.", aiv('clone', "a glowing sound wave splitting into two identical copies in a dark space",
                                                                         "the sound wave duplicates itself and both copies pulse")),
    B("A year later, in the United Arab Emirates, a bank manager reportedly received a call from a company director he knew. The director needed money for a business deal.",
      stock("dubai skyline night", alt="Dubai skyline at night with glowing towers"), tag=("UNITED ARAB EMIRATES", "2020")),
    B("The voice was fake. And thirty-five million dollars disappeared.", g('stat', big="$35,000,000", small="REPORTED LOSS · CLONED VOICE")),
    B("First it was voices. Then, in Hong Kong, it became faces too. A whole meeting, full of people who were never there.",
      g('call', state='glitch')),

    # ---------------------------------------------------------------- chapter 8: not the only one
    B("And after Arup, the attempts kept coming.", g('map', mode='world'), ch=("CHAPTER EIGHT", "THE NEXT TARGETS")),
    B("In May 2024, criminals went after WPP, the world's biggest advertising company.", g('map', mode='pin', at='LONDON', label='WPP')),
    B("They created a WhatsApp account using the photo of its chief executive, Mark Read. Then they set up an online meeting, using a cloned voice, and video taken from YouTube.",
      g('phone', who="CEO", lines=["Can we set up a quick call?", "It's important."])),
    B("Their target was a senior leader inside the company. But the leader didn't fall for it. The plan failed.", g('stamp', text="FAILED")),
    B("Two months later, it was Ferrari's turn.", g('map', mode='pin', at='MARANELLO', label='FERRARI'), tag=("MARANELLO, ITALY", "JULY 2024")),
    B("An executive receives WhatsApp messages from someone claiming to be the CEO, Benedetto Vigna. He talks about a big acquisition. He might need help.",
      g('phone', who="CEO", lines=["Hey, did you hear about the big acquisition we're planning?", "I could need your help."])),
    B("Then comes a phone call. The voice sounds just like him. Even the southern Italian accent is right.",
      aiv('ferrari', "a clay figure executive holding a phone to his ear in a sleek red-accented car factory office, evening light",
          "slow push in, the executive listens carefully, then frowns")),
    B("But something feels off. So the executive asks one simple question.", g('black'), pause=0.5),
    B("What was the title of the book you recommended to me a few days ago?",
      g('quote', text="\u201cWhat was the book you recommended to me?\u201d", who="FERRARI EXECUTIVE, JULY 2024")),
    B("The caller can't answer. And the call ends.", g('phone', who="CEO", lines=[], ended=True), pause=0.6),
    B("One question. That is all it took to stop it.", img("a single old hardcover book on a dark wooden desk under a warm lamp, quiet")),

    # ---------------------------------------------------------------- chapter 9: a new kind of crime
    B("These cases may only be the beginning.", stock("crowd city street", alt="busy city crowd crossing a street at night, motion blur"),
      ch=("CHAPTER NINE", "A NEW KIND OF CRIME")),
    B("In April 2026, the FBI published its yearly report on internet crime. And for the first time ever, it counted scams involving AI on their own.",
      g('report', which='fbi')),
    B("In 2025 alone, Americans reported more than eight hundred and ninety million dollars in losses to scams involving AI.",
      g('stat', big="$893 MILLION", small="AI-RELATED SCAM LOSSES REPORTED IN THE US, 2025 · FBI IC3")),
    B("And that is only what people noticed, and reported.", g('black'), pause=0.5),
    B("Cloning a voice can take less than a minute of audio. Copying a face needs a few public videos. And most of us have put plenty of both online.",
      img("a smartphone on a table showing a social media style grid of video thumbnails with blurred faces, dark room")),
    B("For years, we were told one simple rule. If you're not sure, call them. See their face. Hear their voice.",
      img("a person in a dark room on a video call on a laptop, seen from behind, warm lamp")),
    B("The Arup case broke that rule.", g('call', state='glitch')),

    # ---------------------------------------------------------------- ending
    B("So how do you protect yourself? The companies that stopped these attacks did not use expensive technology. They used simple habits.",
      img("a calm office in daylight, a clay figure worker holding a phone and looking at a notebook, warm light"), ch=("", "HOW TO STOP IT")),
    B("If someone asks for money, call them back on a number you already know. Not the number in the message.", g('board', step='rule1')),
    B("Ask a question only the real person would know. Just like Ferrari did.", g('board', step='rule2')),
    B("And when a request is urgent and secret at the same time, slow down. Because that is exactly the moment a scammer wants you to hurry.",
      g('board', step='rule3')),
    B("So, what happened to the money?", g('accounts', question=True), ch=("", "UNTOLD")),
    B("As of the latest public reports, nobody has been charged for the Arup heist. And the people behind that video call have never been publicly identified.",
      g('board', step='unknown')),
    B("Twenty-five million dollars. Fifteen transfers. Five bank accounts. And a meeting full of people who were never there.",
      g('transfers', upto=15, done=True), g('call', state='empty')),
    B("So the next time your boss calls you on video, asking for something urgent, and something secret…",
      aiv('final', "a laptop on a desk in a dark room showing an incoming video call, the screen glowing, rain on the window",
          "slow push in towards the glowing screen, rain runs down the window")),
    B("…how sure are you that it's really them?", g('call', state='you'), pause=1.2),
    B("", g('end'), pause=4.0),
]

def words():
    return sum(len(b['say'].split()) for b in BEATS)

if __name__ == '__main__':
    n = words(); print('beats', len(BEATS), 'words', n, 'minutes at 145 wpm', round(n / 145, 1))
    from collections import Counter
    c = Counter((s['k'] if s['k'] != 'g' else 'g:' + s['kind']) for b in BEATS for s in b['shots']); print(c)
    print('ai clips', sum(1 for b in BEATS for s in b['shots'] if s['k'] == 'aiv'))
