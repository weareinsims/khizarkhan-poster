"""Instagram captions for the queue, in posting order. Run it to write them into queue.json.

How they're built (what Instagram rewards right now):
- First line is the hook; it's all people see before "more", and Instagram search reads it as keywords.
- A question or "send this to..." at the end, because comments, shares and saves push a Reel more than likes.
- 5 hashtags max (Instagram's limit), specific ones over huge ones like #fyp or #viral.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

CAPTIONS = [  # (tiktok id, caption) in the order they go out
    ("7679955229491662101", "Looks get you noticed. Conversation keeps them around. 🗣️\n\n"
     "Being good-looking is a bonus, but if you can't talk or bring any value, it gets boring real quick.\n\n"
     "Looks or personality: which matters more? 👇\n\n#mindset #attraction #selfimprovement #glowup #dating"),
    ("7713019097318968596", "The scariest thing? Being in the same place as last year.\n\n"
     "Mental, physical, spiritual, money, career, mindset. Get 1% better every day.\n\n"
     "What's one thing you leveled up in this year? 👇\n\n#selfimprovement #mindset #growth #discipline #newyear"),
    ("7709234809507302663", "Getting lean is worth it… but nobody talks about the side effects 😭\n\n"
     "Peeing 3 times a night, hair shedding, drained all day. Still worth it.\n\n"
     "Tag your gym partner who's cutting right now 💀\n\n#leanislaw #fitness #cutting #gymhumor #gymmotivation"),
    ("7713664087749709077", "Social media taught us to break up over the smallest thing.\n\n"
     "Not every minor inconvenience is a red flag. Instagram isn't real life.\n\n"
     "Agree or disagree? 👇\n\n#relationships #redflags #relationshipadvice #dating #deepthoughts"),
    ("7676199628559191317", "Every promise you break to yourself teaches your brain you're a liar.\n\n"
     "If you don't believe your own word, how can you see yourself in a good light?\n\n"
     "Save this for the next time you want to skip. 📌\n\n#selfworth #selfrespect #healingjourney #mensmindset #discipline"),
    ("7713640362014706965", "Real friends respect your boundaries. They don't keep testing them.\n\n"
     "If your friends judge you for having boundaries, it's time to let them go.\n\n"
     "Send this to a friend who actually respects yours 🤝\n\n#boundaries #friendship #selfrespect #realfriends #deepthoughts"),
    ("7677782355234360597", "If this is the last video you see tonight, let it be this one. 🌙\n\n"
     "The path to greatness is lonely. Back against the wall, no money, no support. The one trait that saves you is self-belief.\n\n"
     "Comment \"believe\" if you needed this 👇\n\n#selfbelief #healingjourney #selflovejourney #mensmotivation #nightmotivation"),
    ("7713442361904205076", "A few likes and suddenly everyone thinks they're a superstar.\n\n"
     "Then life tests them and they act like they're above it. Don't be that person.\n\n"
     "Be honest: ever caught yourself with an inflated ego? 👇\n\n#selfawareness #humility #healingjourney #mensmindset #mindset"),
    ("7709994253790874898", "Why does your hair look PERFECT right before the haircut? 😭\n\n"
     "No Ctrl+Z at the barber, bro.\n\n"
     "Tag someone who's been betrayed by their barber 💀\n\n#barber #haircut #relatable #mensgrooming #relatablememes"),
    ("7713404537649909012", "Most people you meet are on autopilot. Don't take it personally.\n\n"
     "If they don't get your mindset, let them be. Changing them isn't your job.\n\n"
     "Does this make sense to you or nah? 👇\n\n#protectyourpeace #protectyourenergy #selfworth #mensmindset #deeptalk"),
    ("7678916197659806996", "Grown adults know exactly what they're doing.\n\n"
     "Disrespect, ignoring, ghosting: it's all intentional. Call it out or walk away. Stop suffering in silence.\n\n"
     "Send this to someone who needs to hear it.\n\n#relationshipadvice #boundaries #ghosting #selfworth #mensmindset"),
    ("7713400729079139590", "Moving out of your hometown might be the best thing you ever do.\n\n"
     "New city, no one knows you, you're forced to grow. Comfort doesn't build you, adversity does.\n\n"
     "Have you moved away? Was it worth it? 👇\n\n#selfgrowth #healingjourney #newchapter #mensmindset #comfortzone"),
    ("7706351869538438418", "Is it just me or have people forgotten how to talk to humans? 🤖\n\n"
     "Ask \"how are you?\" and get a 3-second blank stare.\n\n"
     "Has this happened to you? 😂👇\n\n#socialskills #relatable #relatablememes #conversation #npc"),
    ("7713022661911268629", "One conversation with a stranger can change your life.\n\n"
     "A compliment, a question, a hi. One chat leads to one opportunity, and one opportunity can change everything.\n\n"
     "Challenge: talk to one stranger today. Comment \"done\" when you do 👇\n\n#socialskills #confidence #datingadvice #mensadvice #selfimprovement"),
    ("7710026468629155080", "Hit rock bottom? Good. The only way left is up. 📈\n\n"
     "It's a win-win.\n\n"
     "Comment ⬆️ if you're on the way up\n\n#rockbottom #healingjourney #comeback #mensmentalhealth #selfbelief"),
    ("7713259321294900500", "Shoot your shot. Worst case, they say no.\n\n"
     "Asking someone out, asking for the raise, asking for the job. Then onto the next.\n\n"
     "What's the last shot you took? 👇\n\n#shootyourshot #datingadvice #confidence #mensadvice #relationshipadvice"),
    ("7713023618980056340", "Nobody is thinking about you as much as you think.\n\n"
     "Your hair, your weight, your looks: everyone's too busy with their own problems. Go live your life.\n\n"
     "Save this for when you're overthinking 📌\n\n#overthinking #selflovejourney #confidence #mensmentalhealth #selfworth"),
    ("7670278159140506900", "Stop waiting for people to do the things you want to do.\n\n"
     "Everyone said skydiving was too expensive or too risky. So I went alone, and it was worth it.\n\n"
     "What's something you'd do solo? 👇\n\n#solotravel #selflovejourney #datingyourself #mensmindset #liveyourlife"),
    ("7713321481899429141", "People can only see you through the side of you they know.\n\n"
     "If someone only sees you at the gym, that's all you'll ever be to them.\n\n"
     "Agree? 👇\n\n#perception #relationshipadvice #psychology #mensmindset #selfawareness"),
    ("7713053517253987604", "The way you see the world is a mirror of your own mind.\n\n"
     "See problems in everybody? Look inward. See good in people? That's in you too.\n\n"
     "Send this to someone with a good heart 🤍\n\n#perspective #protectyourpeace #healingjourney #mensmindset #positivity"),
    ("7710726155967417618", "Closed mouths don't get fed.\n\n"
     "Not the job, not the role, not the person you like. If you never ask, you'll never get it.\n\n"
     "What do you need to ask for this week? 👇\n\n#askforit #datingadvice #confidence #mensadvice #selfworth"),
    ("7710766458799688968", "You don't deserve it just because you're you.\n\n"
     "Life tests you to see if you're really worth it. Work for it.\n\n"
     "Agree? 👇\n\n#discipline #selfworth #hardwork #mensmindset #realtalk"),
]


if __name__ == "__main__":
    path = os.path.join(HERE, "queue.json")
    queue = json.load(open(path))     # keeps the posting order already in queue.json (vertical/horizontal mix)
    caps = dict(CAPTIONS)
    for q in queue:
        if q["id"] in caps:
            q["caption"] = caps[q["id"]]
        else:                         # the photo slideshows: only their audio downloaded, so they stay out
            q["skip"] = "slideshow: post by hand"
    json.dump(queue, open(path, "w"), indent=2, ensure_ascii=False)
    print(sum(q["id"] in caps for q in queue), "captioned,", sum("skip" in q for q in queue), "skipped")
