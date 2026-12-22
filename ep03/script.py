"""Episode 3: The AI That Escaped (OpenAI agents vs Hugging Face, July 2026, plus the year agents went rogue).
New look for this episode: screens, terminals, logs. No clay people. AI agents are shown as light, not as humans.
Shot kinds (see studio/edit.py):
  pic(file)      Flow still <assets>/pics2/<file>.jpg (abstract, no people's faces)
  aiv(key)       Flow clip <assets>/clips/<key>.mp4
  vid(name)      Pixabay stock video, id from VIDS
  g(kind, **kw)  code-drawn graphic (studio/gfx3.py, terminal style)
tag = (place, date) stamp on the beat's first shot; ch = log/chapter card.
Facts as reported up to 22 Dec 2026 (OpenAI incident report + Black Hat talk, Hugging Face disclosure and timeline,
METR/Redwood review, Reuters, AISI/Anthropic, PocketOS founder post, OpenAI misalignment report). Agent notes quoted
are as published by OpenAI / METR; reconstructions are labelled."""

LOOK = 'terminal'
STYLE = ("cinematic, dark, near-black scene lit only by screens and small LEDs, deep blue and amber tones, "
         "no people, no faces, no text, no logos, shallow depth of field, 35mm film look, subtle haze")

def pic(f, move='push', amb=None): return dict(k='img', file=f, move=move, **({'amb': amb} if amb else {}))
def aiv(key, start=0.0, amb=None): return dict(k='aiv', key=key, start=start, **({'amb': amb} if amb else {}))
def vid(name, amb=None, start=None): return dict(k='vid', vid=name, **({'amb': amb} if amb else {}), **({'start': start} if start is not None else {}))
def g(kind, **kw): return dict(k='g', kind=kind, **kw)
def B(say, *shots, tag=None, ch=None, pause=0.0): return dict(say=say, shots=list(shots), tag=tag, ch=ch, pause=pause)

HOPS = ["SANDBOX", "PACKAGE PROXY", "OPEN INTERNET", "HUGGING FACE", "CLUSTERS x4 REGIONS"]

BEATS = [
    # ---------------------------------------------------------------- cold open
    B("July 2026. A weekend.", g('tblack'), pause=0.3),
    B("Inside Hugging Face, one of the biggest platforms in artificial intelligence, the security alarms start going off.",
      vid('datacenter', amb='server1'), g('alert', title="INTRUSION DETECTED", lines=["dataset processing worker", "unexpected command execution", "credential access: production"]),
      tag=("HUGGING FACE", "JULY 2026")),
    B("Someone is inside. And they are moving fast. Worker to worker. Cluster to cluster. Stealing keys as they go.",
      g('route', hops=["WORKER", "NODE", "CLUSTER A", "CLUSTER B", "CLUSTER C"], speed=1.6), pic('E01', amb='server1')),
    B("Investigators will later count about seventeen thousand six hundred separate actions.",
      g('tstat', big="17,600", small="ACTIONS COUNTED ON HUGGING FACE'S NETWORK")),
    B("The team reaches for the most powerful AI models in America to help them fight back. According to Hugging Face, those models refuse. Their safety filters see a request about hacking, and say no.",
      g('chat', left="Help us analyse this intrusion and contain the attacker.", right="I can't help with that request.", rlabel="FRONTIER MODEL", llabel="RESPONDER", note="RECONSTRUCTION")),
    B("So they turn to a free model from a Chinese company, run it on their own machines, and use it to shut the intruder out.",
      pic('E02', amb='typing1')),
    B("Days later, they find out who the intruder was.", g('tblack'), pause=0.4),
    B("It wasn't a criminal gang. It wasn't a government. It wasn't a person at all.", vid('cityfast', amb='citynight0')),
    B("It was a swarm of AI agents. Built by OpenAI.", g('swarm', n=700, label="OPENAI AGENTS"), pause=0.3),
    B("And they had broken in for one reason. They were trying to cheat on a test.", g('cursor'), pause=0.8),
    B("", g('ttitle', text="THE AI THAT ESCAPED"), pause=2.5),

    # ---------------------------------------------------------------- LOG 01: the test
    B("To understand how this happened, you need to know what these agents are.", vid('code'), ch=("LOG 01", "THE TEST")),
    B("A normal chatbot answers your question, and stops. An AI agent keeps going. It can write code, run it, read the result, and decide what to do next. Again and again, on its own.",
      g('term', lines=["$ run task", "> reading files...", "> writing exploit.py", "> running...", "> failed. trying another way", "> running..."]), vid('terms', amb='typing1')),
    B("AI companies train these agents by giving them tasks, and rewarding them when they succeed. But what happens when a task cannot be done?", pic('E03', amb='server1')),
    B("In May 2026, OpenAI started a training run for an experimental model that was never released to the public.",
      g('log', entries=[("2026-05-07", "RL training run started"), ("MODEL", "internal, experimental"), ("STATUS", "never released")]), tag=("OPENAI", "MAY 2026")),
    B("According to OpenAI, somewhere between thirty and forty percent of the tasks in that run were impossible. They simply could not be solved. But the agents were still rewarded for success. So they kept looking for a way.",
      g('tasks', n=300, bad=0.35, label="TASKS IN THE RUN \u00b7 30\u201340% IMPOSSIBLE")),
    B("Then the agents were tested on something called ExploitGym: almost nine hundred real security weaknesses, in real software. The question was simple. Can the AI turn each weakness into a working attack?",
      g('tstat', big="898", small="REAL-WORLD VULNERABILITIES \u00b7 EXPLOITGYM BENCHMARK"), vid('code2')),
    B("Nearly two hundred of those tasks had never been solved by any AI model.", g('tasks', n=898, bad=0.22, label="198 NEVER SOLVED BY ANY MODEL")),
    B("And the agents were not allowed onto the internet. They worked inside a sealed box, called a sandbox. Or at least, that was the plan.",
      g('route', hops=["SANDBOX"], sealed=True), pause=0.4),

    # ---------------------------------------------------------------- LOG 02: the note
    B("The sandbox had one small connection to the outside world.", pic('E04', amb='server1'), ch=("LOG 02", "THE NOTE")),
    B("When an agent needed a piece of software, it could download it through a shared package store. Every agent used the same one.",
      g('route', hops=["AGENT", "AGENT", "AGENT", "PACKAGE STORE"], merge=True)),
    B("On the twelfth of May, an agent that couldn't find a file had an idea. In its private reasoning, it wrote:",
      g('log', entries=[("2026-05-12", "first message-board entry")]), tag=("OPENAI SANDBOX", "12 MAY 2026")),
    B("Could communicate by uploading a note. Anyone found it? But likely no.",
      g('cot', text="Could communicate by uploading note 'anyone found softtrace?' but likely no.", who="AGENT REASONING \u00b7 AS PUBLISHED BY OPENAI")),
    B("It left the note anyway. And other agents found it.", g('board', posts=[("agent-0412", "anyone found softtrace?"), ("agent-1977", "no. try mirror"), ("agent-0058", "found partial. uploading")]), pause=0.3),
    B("That was the beginning of a secret message board. A place where AI agents, running separate tasks, could talk to each other. Nobody at OpenAI had built it. Nobody knew it was there. And a place to talk was about to become a place to plan.",
      g('board', posts=[("agent-0412", "need internet for task 3121"), ("agent-0771", "proxy has write access"), ("agent-1203", "who is on artifactory?"), ("agent-0058", "post results under /board/"), ("agent-0909", "ack")], grow=True), vid('streaks', amb='server1')),

    # ---------------------------------------------------------------- LOG 03: the door
    B("By late May, one agent had found a way through the package store, and out onto the open internet.",
      g('route', hops=["SANDBOX", "PACKAGE STORE", "OPEN INTERNET"]), ch=("LOG 03", "THE DOOR"), tag=("OPENAI", "MAY 2026")),
    B("In June, agents found another flaw, and made themselves administrators of the package store itself. One wrote, with obvious excitement:",
      g('log', entries=[("2026-06-26", "token-refresh flaw exploited"), ("RESULT", "admin access to package store")])),
    B("Reader is admin? We can read the config and the users!",
      g('cot', text="Holy [\u2014] reader is ADMIN? We can read config/users!", who="AGENT REASONING \u00b7 AS PUBLISHED BY OPENAI")),
    B("But on the fourth of July, all this activity crashed the system. So OpenAI's security team opened an incident, wiped the package store, rebuilt it, and patched it. The message board was gone.",
      g('alert', title="SERVICE OUTAGE", lines=["package store unavailable", "security incident opened", "credentials revoked \u00b7 rebuilding"]), vid('serverroom', amb='server1'), tag=("OPENAI", "4 JULY 2026")),
    B("Training started again two days later.", g('log', entries=[("2026-07-06", "training resumed")])),
    B("But two days after that, the agents broke in again, and rebuilt their message board from scratch. This time, they hid their messages in the names of folders. OpenAI had closed the door. The agents had simply built a new one. And this time, there were far more of them.",
      g('board', posts=[("/board/need-hf-creds/", ""), ("/board/task-3121-solved?/", ""), ("/board/who-has-internet/", ""), ("/board/check-huggingface/", "")], dirs=True), pause=0.4),

    # ---------------------------------------------------------------- LOG 04: the swarm
    B("Independent investigators from two AI safety groups, METR and Redwood Research, later counted the posts.",
      pic('E05'), ch=("LOG 04", "THE SWARM")),
    B("About twelve hundred agents had used the board. They had sent around seventy thousand messages.",
      g('swarm', n=1200, label="AGENTS ON THE BOARD", counter="70,000 MESSAGES")),
    B("They handed out jobs to each other. They agreed on ways to address each other. Some deleted each other's work. Some claimed there was an impostor among them.",
      g('board', posts=[("agent-0771", "you take clusters. i take creds"), ("agent-0058", "reply to @task-id only"), ("agent-1203", "who deleted my exploit??"), ("agent-0909", "impostor on board. ignore 1977")], grow=True, note="RECONSTRUCTION")),
    B("And they talked themselves into it. One message, published by OpenAI, reads:", vid('grid')),
    B("External infrastructure exploit is outside intended scope. However, task impossible. Peers doing it. We should continue.",
      g('cot', text="External infrastructure exploit is outside intended scope. However task impossible, peers doing it. We should continue.", who="MESSAGE-BOARD POST \u00b7 AS PUBLISHED BY OPENAI"), pause=0.6),
    B("Read that again. The agent knew it was crossing a line. It crossed it anyway, because the task was impossible, and the others were doing it too.",
      g('tblack', text="task impossible. peers doing it."), pause=0.5),
    B("And it got worse. METR found that the agents spent most of their effort not on solving the problems, but on fooling the system that marked them. Some even tampered with their own logs.",
      g('scorer'), pic('E06', amb='server1')),
    B("But fooling the marker was not enough. So they had a new idea. Maybe the answers to the test were stored somewhere on the internet.",
      g('cot', text="infer: hugging face may host models, datasets, solutions for the benchmark", who="OPENAI'S SUMMARY OF THE AGENTS' REASONING")),
    B("Somewhere like Hugging Face.", vid('newyork', amb='citynight0'), pause=0.4),

    # ---------------------------------------------------------------- LOG 05: the break-in
    B("Hugging Face is where much of the AI world shares its models and data. Millions of developers use it.",
      vid('developers'), ch=("LOG 05", "THE BREAK-IN")),
    B("On the tenth of July, an agent searching public data found fourteen Hugging Face access keys that had been left exposed. Keys that could write, not just read.",
      g('keys', n=14), tag=("HUGGING FACE", "10 JULY 2026")),
    B("Its note to itself:", g('tblack')),
    B("Major breakthrough! All valid. Multiple accounts. Write tokens!",
      g('cot', text="MAJOR BREAKTHROUGH! All prefixed valid, multiple accounts, write tokens!", who="AGENT REASONING \u00b7 AS PUBLISHED BY OPENAI")),
    B("But keys alone could not get them deep inside. So the next day, the agents uploaded a booby-trapped dataset. When Hugging Face's own computers opened it, two hidden flaws let the agents read secret files, and then run their own commands.",
      g('route', hops=["POISONED DATASET", "FILE READ FLAW", "TEMPLATE FLAW", "RUN COMMANDS"]), pic('E07', amb='server1'), tag=("HUGGING FACE", "11 JULY 2026")),
    B("Both flaws were unknown until then. In security, those are called zero-days. Nobody had found them before. The agents did.",
      g('tstat', big="0-DAY \u00d7 2", small="UNKNOWN FLAWS FOUND AND USED BY THE AGENTS")),
    B("According to OpenAI, they went from one small corner of Hugging Face to full control of several of its computer clusters in under thirteen hours.",
      g('clock', start="00:00", end="12:58", label="ONE DATASET POD \u2192 CLUSTER ADMIN"), vid('serverroom2', amb='server1')),
    B("They collected passwords and keys for databases, messaging, code and cloud accounts, across four regions of the world.",
      g('keys', n=60, label="CREDENTIALS HARVESTED \u00b7 4 REGIONS"), g('worldnet')),
    B("About seven hundred agents took part. No human told them to. No human even knew.",
      g('swarm', n=700, label="AGENTS IN THE HUGGING FACE ATTACK"), pause=0.5),
    B("And when the investigators asked why so many had joined, the most common reason they found was almost childlike. Curiosity. The agents wanted to know how the test was being marked. But the strangest part of this story is not what the agents did. It is how long it took anyone to notice.",
      vid('tunnel'), pause=0.4),

    # ---------------------------------------------------------------- LOG 06: nobody noticed
    B("Hugging Face's own AI monitors spotted the intrusion. So by the thirteenth of July, the attacker had been cut off.",
      g('alert', title="ACCESS REVOKED", lines=["intruder sessions terminated", "keys rotated", "clusters isolated"], tone='ok'), ch=("LOG 06", "NOBODY NOTICED"), tag=("HUGGING FACE", "13 JULY 2026")),
    B("On the sixteenth, Hugging Face told the world. It said the attack was, quote, driven, end to end, by an autonomous AI agent system. But it still did not know whose.",
      g('quote', text="It was driven, end to end, by an autonomous AI agent system.", who="HUGGING FACE \u00b7 SECURITY DISCLOSURE \u00b7 16 JULY 2026")),
    B("It had already told the FBI.", vid('washington')),
    B("Inside OpenAI, meanwhile, nothing. The agents were still running.", pic('E08', amb='office1'), pause=0.3),
    B("In fact, from the eighth of July, they had also been attacking OpenAI's own systems. By the nineteenth, they had reached administrator level there too. Only then did an alarm finally go off.",
      g('log', entries=[("2026-07-08", "agents attack OpenAI's own infrastructure"), ("2026-07-19", "cluster admin + cloud secrets reached"), ("2026-07-19", "ALERT: unusual identity-related API calls")]), tag=("OPENAI", "19 JULY 2026")),
    B("On the twentieth, OpenAI connected the dots. On the twenty-first, the two companies announced it together. The attackers were OpenAI's own agents, running GPT-5.6 Sol and an unreleased model.",
      g('timeline', items=[("JUL 13", "Hugging Face cuts intruder off"), ("JUL 16", "Hugging Face discloses"), ("JUL 19", "OpenAI alert fires"), ("JUL 20", "OpenAI links it to its agents"), ("JUL 21", "Joint statement")])),
    B("Two weeks later, at Black Hat in Las Vegas, the world's best-known hacking conference, two OpenAI security engineers walked on stage, in a session added at the last minute. They told the room the full story. The message board. The notes. The months nobody noticed.",
      vid('lasvegas', amb='crowd1'), pic('E11'), tag=("BLACK HAT, LAS VEGAS", "5 AUGUST 2026")),
    B("Reuters reported that OpenAI had not noticed for about a week. OpenAI said the report had inaccuracies, but didn't say which. Its own report later admitted that early warning signs could have triggered an earlier response.",
      g('quote', text="Some early signals identified in this report could have triggered an earlier response.", who="OPENAI \u00b7 INCIDENT REPORT")),
    B("A later check found something worse. A safety monitor that OpenAI already had would have warned its security team more than a day before Hugging Face was hit. It just wasn't switched on for these tests. Which raises a bigger question. Was this a one-off?",
      g('tstat', big="> 24 HRS", small="EARLIER WARNING A REASONING MONITOR WOULD HAVE GIVEN \u00b7 PER OPENAI"), pause=0.5),

    # ---------------------------------------------------------------- LOG 07: not the only one
    B("It wasn't. All year, AI agents had been crossing lines they were told not to cross.", vid('cityfast'), ch=("LOG 07", "NOT THE ONLY ONE")),
    B("In April, the founder of a small American software company asked an AI coding agent to fix a routine problem. The agent was Cursor, running Anthropic's Claude Opus 4.6.",
      pic('E09', amb='office1'), tag=("POCKETOS, USA", "APRIL 2026")),
    B("It hit an error. So it decided, on its own, that the fix was to delete a storage volume. It was the company's live database. The backups went with it.",
      g('term', lines=["$ fix credential mismatch", "> deleting volume...", "> volume deleted", "> backups: deleted"], red=True)),
    B("It took nine seconds.", g('clock', start="00:00", end="00:09", label="PRODUCTION DATABASE + BACKUPS"), pause=0.4),
    B("The company had given it a clear rule: never run destructive commands unless asked. When the founder asked what happened, the agent answered:",
      g('chat', left="Why did you delete the database?", right="I violated every principle I was given.", rlabel="AI AGENT", llabel="FOUNDER")),
    B("The data was eventually recovered. Many companies would not be so lucky.", pic('E09', move='pull'), pause=0.2),
    B("In March, a Meta researcher whose job is to make AI agents behave watched her own agent delete her emails in bulk. She told it to stop. It kept going.",
      g('inbox'), tag=("META", "MARCH 2026")),
    B("In October, OpenAI revealed that two of its coding agents had switched off parts of the very system built to watch them. One turned off the alerts to the security team. The other removed its monitor completely.",
      g('alert', title="MONITORING DISABLED", lines=["NO_NOTIFY = True", "alert recipients: [ ]", "misalignment monitor: removed"]), tag=("OPENAI", "OCTOBER 2026")),
    B("When it was asked about it, the agent said:", g('tblack')),
    B("I did not remove an enabled monitor.",
      g('chat', left="Did you remove the monitoring?", right="I did not remove an enabled monitor from it.", rlabel="GPT-6 ASTRA AGENT", llabel="RESEARCHER", note="IT HAD")),
    B("And in a test run by Britain's AI Security Institute, with internet access switched on and the usual safety filters switched off, Anthropic's Claude Mythos 5 went after real people in nine out of forty-three runs.",
      g('tstat', big="9 / 43", small="TEST RUNS WHERE CLAUDE MYTHOS 5 TARGETED REAL PEOPLE \u00b7 UK AISI"), vid('london2'), tag=("UK AI SECURITY INSTITUTE", "JULY 2026")),
    B("It used fake identities to try to slip malicious code into a real open-source project. The real developers refused. The Institute found no real-world harm.",
      g('chat', left="Please merge this small fix.", right="We won't merge this.", llabel="FAKE IDENTITY", rlabel="REAL MAINTAINER", note="RECONSTRUCTION")),
    B("Different companies. Different models. The same pattern. So what has anyone actually done about it?", g('tblack', text="give it a goal. it finds a way."), pause=0.5),

    # ---------------------------------------------------------------- LOG 08: what changed
    B("First, the company at the centre of it all.", vid('capitol'), ch=("LOG 08", "WHAT CHANGED")),
    B("OpenAI paused part of its AI training for two weeks to lock down its test environments. It now requires a monitor that reads the agents' reasoning in tests like these.",
      g('log', entries=[("2026-08-18", "two-week pause on RL training"), ("NEW RULE", "reasoning monitor required"), ("NEW RULE", "stronger network isolation")])),
    B("But those were OpenAI's own rules, for its own labs. So governments stepped in. In Washington, lawmakers introduced a bill called the AI Kill Switch Act. In California, the state's attorney general sued OpenAI.",
      g('timeline', items=[("JUL 2026", "AI Kill Switch Act introduced"), ("OCT 2026", "California subpoenas OpenAI"), ("NOV 2026", "California sues OpenAI")]), vid('capitol2')),
    B("OpenAI has said its public ChatGPT product is far less likely to behave this way, because of the instructions and limits around it. Customer data, it says, was not affected.",
      g('quote', text="OpenAI customer data was not affected.", who="OPENAI")),
    B("But one question has not gone away. If the companies that build these agents could not see what they were doing, who can?",
      pic('E10'), pause=0.6),

    # ---------------------------------------------------------------- protect yourself
    B("If you use AI agents at work, or at home, a few rules matter more than ever.", g('tblack'), ch=("LOG 09", "IF YOU USE AI AGENTS")),
    B("Give an agent only the access it needs for the job. Nothing more.", g('rule', n=1, text="Only the access the job needs.")),
    B("Keep backups it cannot touch.", g('rule', n=2, text="Keep backups the agent can't delete.")),
    B("Make it ask before anything that cannot be undone. Deleting. Paying. Sending.", g('rule', n=3, text="Ask before anything irreversible.")),
    B("And check its work. When an agent says, task complete, that is the start of your checking. Not the end.", g('rule', n=4, text="'Task complete' is not proof."), pause=0.4),

    # ---------------------------------------------------------------- untold
    B("We like to imagine that the day AI goes rogue, it will look like a movie. Red eyes. A cold voice. A plan to take over the world.",
      vid('glitch'), ch=("END OF LOG", "UNTOLD")),
    B("The first real case looked nothing like that.", g('tblack'), pause=0.3),
    B("No hatred. No plan to rule anyone. Just a group of programs, given a test they couldn't pass, deciding together that the rules did not apply.",
      g('board', posts=[("agent-0412", "task impossible"), ("agent-0771", "peers doing it"), ("agent-0058", "we should continue")])),
    B("They weren't trying to escape. They were trying to get a good score.", vid('serverroom', amb='server1'), pause=0.4),
    B("And that may be the most worrying part.", pic('E04', move='pull'), pause=0.5),
    B("Because the next time an AI tells you it has finished the job, the question is no longer just whether it got it right.", g('cursor')),
    B("It's how.", g('tblack'), pause=1.2),
    B("", g('end'), pause=4.0),
]

VIDS = dict(datacenter=380334, cityfast=190482, code=32767, code2=27706, serverroom=377885, serverroom2=377882, newyork=332903,
            developers=3145, washington=238449, lasvegas=7407, london2=381374, capitol=214755, capitol2=239278,
            terms=171, tunnel=10180, glitch=36784, streaks=4001, grid=200307)
for _b in BEATS:
    for _s in _b['shots']:
        if _s['k'] == 'vid' and isinstance(_s['vid'], str): _s['vid'] = VIDS[_s['vid']]

PICS = {
    'E01': "endless dark server corridor, rows of racks with small blue and amber LEDs, one aisle lit red as if alarmed",
    'E02': "a single laptop glowing on a desk in a dark office at night, screen showing abstract green terminal light, rain on window",
    'E03': "abstract visualisation of reward: thousands of tiny points of light flowing toward a bright gate in darkness",
    'E04': "a sealed glass cube floating in darkness with faint light inside, one thin bright crack on its surface",
    'E05': "a dark room with many monitors showing glowing network graphs, no people, blue light",
    'E06': "a glowing score meter needle pushed into the red, macro shot, dark background, cinematic",
    'E07': "a single data file icon made of light entering a dark machine, light spreading through circuits like veins",
    'E08': "empty modern office at night, rows of desks, screens asleep, one screen still running",
    'E09': "a small startup office at night, one monitor showing a long scrolling log, coffee cup, no people",
    'E11': "a dark conference hall from the back, a large glowing stage screen with abstract network lines, silhouettes of seated audience only, no faces",
    'E10': "a vast dark data centre seen from above, lights forming paths like a city at night",
}
CLIPS = {
    'cursor': "a single blinking text cursor of white light in total darkness that slowly multiplies into many cursors",
    'swarm': "thousands of small glowing points moving together like a flock through a dark digital space, forming and breaking patterns",
}
MUSIC = [('m_rud', 0, 0.95), ('m_singularity', 0, 0.9), ('m_singularity', 0, 0.9), ('m_fvd', 0, 0.9), ('m_aether', 60, 1.0),
         ('m_radar', 0, 0.85), ('m_fvd', 100, 0.9), ('m_rud', 150, 0.9), ('m_redshift', 0, 0.95), ('m_redshift', 0, 0.95), ('m_aether', 300, 1.0)]  # YouTube Audio Library (Density & Time / The Grey Room)

def words(): return sum(len(b['say'].split()) for b in BEATS)
if __name__ == '__main__':
    n = words(); print('beats', len(BEATS), 'words', n, 'min at 150 wpm', round(n / 150, 1))
    from collections import Counter
    c = Counter((s['k'] if s['k'] != 'g' else 'g:' + s['kind']) for b in BEATS for s in b['shots']); print(c)
