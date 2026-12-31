"""Tanka options. Each line is one pattern with three four-option columns."""
import json
import re
from scenario import check, sha

GROUPS = [
"""Want/Just a little/How much/Fuji|my/want a ring/want a gun/hawk|fist?/as a gift?/to pet it?/eggplant
I/I can't get/How can I/I rue|can't/any dates/fight to/my|lose!/any women?/win?/birth!
Same/Turn a full/One more/Too|old/360 degrees/do-over/much?|result!/back again!/another flop!/Too bad.
See/I really want/I've fulfilled/Follow|a real/the true/my life's/the main|fight!/form!/dream!/plot!
Cheap/Expensive/Quick/Tasty|shot?/explosions are/challenges are/orders are|No./forbidden./a good idea./easy to fill.
No/If only/Maybe/More ways of|turning/reversing/backing away/going back|back!/allowed./could work./are possible.
Brace/Neither/Both of us/We also|for/here nor there/are awake/decided|impact!/will do./for nothing./earlier, right?
You/You dunno/You cut up/You forgot|stand/how to eat/stringy food/how to train|firm./beef tendon./for dinner./your arms.
Talk/Even if/If you/When I|less./you talk/say it/call it|Fight!/backwards!/write it!/call it in!
I'm/I'm home/I'm hiding/I'm running|here/to eat/to sleep/to earn|to win!/a meal!/all day!/a living!
We/Until now/Tomorrow/In two days|trade/it's a test of/it's a shake of/we'll trade|blows!/brains!/hands!/kicks!
It's/Behind you/Your old/Your right|you vs./your helper/handshake/hand|me!/in that state!/like this!/as is!
Let's/Let's shape/Let's sharpen/Let's avenge|end/a dumpling/a sword/a grudge|this!/for fun!/right now!/today!
Let/Let's pass/Let's take/Let's head|me/by/the main road/back|pass!/nonstop./out of town./home.
Time/It's now/It's the middle/It's the center|to/for flowers/of a festival/of town|fight!/in a field!/in full swing!/on the map!
Ready/Are you trying/Are the results/Is the express|to/to test/of the exam/train|fight?/yet?/in?/a dud?
Let/Let's/Better/We can|fists/talk in secret/check our feet/use our voices|talk!/backstage!/for clues!/to invite them!
Prove/If you watch/If you see/If you skip|it!/the draw/the clip/the stakeout|Fight!/it's a raid!/you'll cry!/you can't join!
No guts?/If you seem/If you believe/If you have|Give/absent/in someone/a minute|up./I'll beat you!/give it a try./let's do it.
Fight/Let's get/I'm honestly/Lovely|fair,/the answer/bored and/old|now!/easily!/sleepy!/capital!""",
"""Fight/Let's study/Let's vote/Birds|me/for the test/for a candidate/sing|for real!/together!/today!/in Kyoto
I/At home I/You have/Punk,|must/left something/a guardian/cut|protect!/I think!/with you!/it out!
Fight/Let's play/You stand/Bad|till/until we both/until you/luck|we fall!/get tired!/cry!/turns OK
Face/Look!/Go on,/Heh,|my/my raised hand/get married/run for office|fist!/in the air!/right now!/to the end!
My/Here is/Behold/It must be|true/in fact my/honestly my/probably my|fist!/palm!/thumb!/right hand!
I'll/I'll buy/Should I buy/Should I sell|face/that crowd/Chinese food/these shoots|you!/with nothing?/with spirit?/all at once?
I stop/I'll jump/I'll stand/I'll put|you/over it/here/my hopes|here!/on the spot!/and choke!/out for good!
Fair/If it's a race/If we duel/If we race|fight?/I'm giving it/I'm attacking/I'm defending|I'm in!/to you!/straight on!/my title!
For/For my/On that shelf/On this road|them,/own sake/over there/even the pros|I win!/I'm beat!/it's there!/keep losing!
I'll/I'll miss/I'll check/You'll check|take/my class/what's in front/my stomach|you on!/this morning!/and behind!/for me!
Sorry,/Excuse me,/Pardon me,/Act tough|I/let me write/let me wait/let me carry|win!/that down?/here?/that!
Leave/Let me meet/Let me match/Let's start|this/warlord/outfit/club|to me./for sure./to yours./tomorrow.
No one/No grass/I can't tell/I've got|gets/one blade/one story/nothing much|hurt!/will grow!/at all!/even once!
I'll win/First place/First prize/Gold medal|as/as a judge/I saw/I'm watching|boss!/I'm proud!/the mayor!/numbers!
I'm/I'm getting/I'm often/I'm moody|all/a little sick/in bed/so let's|in!/from fear!/with a fever!/let you try!
Beat/Bet you/Think you're/Maybe you|me?/can see me/popular/can wait|Try!/I'm testing!/try it!/I'm driving!
I pick/I can't/I'm good at/Winning takes|fights/stand stars/winning fights/luck|I win./at all./like this./and money!
Big/If you told me/If you ask/If you talk|guy?/that before/over there/seriously|Try me!/we'd click./nice palms./you're bold.
I lose/After this/To the side/Mom|to/I'll win/I won't go/won't|no one!/for sure!/I think!/know you
I/I'll accept/I've got/Even he|can/that defense/that magic/the champ|take it!/as valid!/right here!/passed!""",
"""Blink./Take a breath/Fake a tear/W =|It's/before you go/after you cry/V x|over./it's over./you'll cry./A
Regret/You can join/Can I pay/Two|it/the fan club/the bill/noses?|in hell./in heaven./in prison?/One!
Is/Is that what/Are you asking/I think,|that/you wanted/for a spell/so|all?/a pole?/a mushroom?/I am.
Pay/Wait/Eat/Shake|in/for dawn/the fruit/my hand|blood./and eat./and drink./how cute.
Out/Get the orange/Get behind/Get off|of my/out of here/my head/my back|sight!/extinguisher./eraser./passively.
Go/Be here/Assume/Maybe|home/at nine/you'll get back/you'll return|in bits./I heard./somehow./in disguise.
You're/You'll turn into/You'll become/Looks like|fish/city salt/moss balls/river moss|food!/right now!/for once!/to me!
Fear/The original/The wooden/The leather|starts/ghost/monster/demon|now./is this one./isn't here./ends here.
Go/Oh,/My rice cake/My tofu|to/to the ground/was quietly/was buried|hell./lost property./slapped./all along.
I'll/Count/Look at/Fix|snap/your hairs/your skin/your posture|bones!/I've lost count./up close./you can't.
I'll/I'll show/I'll grab/I'll rip|crush/my strengths/her bag/his shirt|it./to you./by the handle./in half.
You're/A princess/The prince/The king|no/is a friend/is a pal/is a senior|match./of mine./of horses./of yours?
You/No way/It's useless/I can't win|lose./you mean/that's/plus|Period./that?/what it is./that too.
Want/Do you even/I want/I'd love|a/want to go/a bear/to leap|beating?/outside?/to pet me./on stage.
You/I'm going/Make me/Get me|can't/putting you/feel good/feel sick|escape./to sleep./now./today.
Life/I'll see/I saw/Did I see|flashes/a racer/the runner/too much|by./from the start./later./too soon?
You're/This is/The play/Time|done/my first time/about to/is finally|now./eating candy./start./up.
Die/Lose it/Play/Fool around|a/and meet/and look/and know|weakling./both rivals./at her face./your feelings.
I'll/I'll take you/Let's go/No|drag/to heaven/to a maid cafe/lair,|you down./probably./again./no cub.
Come./It's strong./Love./Carp.|Die/It never ends/It's sudden/They leap|fast./ever./and awkward./in an instant.""",
"""You're/You've got/You brought/Speed =|no/no partner/no umbrella/d over|match./for me either./for two./t
Know/Did you see/Tell me/Board|my/my records/a pal's test/that|name?/just now?/right now./boat!
Gutsy/Chinese food/Evolution/Three|move,/cheaply/doing errands/heads|kid./tastes great./looks good./win.
You/Nothing/Can I/What for|waste/the hero can't/the enemy can/the kid to do|time./do./do?/for you?
Fight/It's time/Sometimes/From now on|to/for a kick/bravely/if you're dying,|live!/right now./I try./park outside.
I'll/If you wake me/If I rub it/You'd like|drop/up,/a little,/to carry it,|you./I can't write./it itches./wouldn't you?
Don't/We got/I put it/Is this the time|get/for family/on a hat/to fall for|cocky./not really./just now./a prince?
You/How do you/Can you/Why would you|dare/eat that cake/bend your arm/run away|say it?/and say it?/and leave?/like that?
Don't/Can I/Maybe I'll/I love to|anger/please my boss/upset a kid/amuse aliens|me./today?/later?/all day.
Weak/Wait/Tell me/Look at the|stance,/I'm tangled/caramel/candy|kid./I'm stuck./it's black./looks tasty.
You'll/You must be/Even if I get/If I get|get/who won't get/roly-poly/warm and soft|hurt./torn up./it's fine./it's okay.
Run/If you jog/If you nap/If you eat|while/it isn't/stay inside/a lunchbox|you can/the time./okay?/sounds good.
You/Does marzipan/Can magic/Can a magician|want/give you/bring you/offer you|a fight?/courage?/energy?/strength?
See/I'll show you/I'll check/It's on|my/my muscles/my speed/my student ID|power./as proof./on my license./that I'm tall.
You'll/Peaches/Challengers/I'm fleeing|regret/are on display/give lectures/on a voyage|this./skip them./you know./dried squid.
Win/You look/You saw/You want|like/like a star/a broom/dried fruit|that?/don't you?/and flared up./that fierce?
Know/Where does/What gets/Why are you|who/a soft breeze/freckles/going so far|I am?/blow?/on it?/with this?
Quit/I can't/I hate/Look|your/hear the music/honesty/then|whining/at all./it's dull./cross!
You're/I'm impressed/I'm thrilled/I felt|so/by how strong/by how scary/by how kind|weak./you look./he is./he was.
Can/This much/Childish/Fleeting|you/rice cake/motto/forests|last?/makes me sad./makes me glad./make me mad.""",
"""Back/Save now/Study now/sin|off/before play/before you sit/cos|or bleed./again./in the bath./tan
Fight/Don't take/Just watch/Two|all/a long vacation/wildflowers/noses?|out!/this year!/for now./One!
I'll/I'll skip/I'll plate/Hate|face/this exam/that seafood/sin,|you!/and sleep!/and eat!/love all.
See/I'll wear/I'll sing/I'll tell you|the gap/our uniform/a lullaby/my hairstyle|now?/today./at home./right now.
I'll/I'll get/I'll make/I'll eat|beat/a newborn/a tofu/fresh|it out!/fawn to stand./cake for you./eggs today.
You're/I'm/I need/You don't|too/totally/a sword/need any|weak./impossible./to survive./inner strength.
Why/It's wasteful/It's speedy/It's cute|even/to waste/to run/to be|try?/so much./so fast./a loser.
Show/I forgot/It's closed/Change|your/how fun/how narrow/how far|might./it was./it is./it seems.
Any/Jump from/Shine from/Run in|angle/from this/any/the tropics|works./spot./place./someday.
Learn/Yesterday I/Next year I'll/This year I'll|to/fold my/offer my/count my|behave!/dress clothes./thanks./cash.
I'm/One hour/Their/Your dog's|all/is enough/partner/surgery|it takes./for advice./is clueless./is intestinal.
Calm/Can you/I'm tired of/I want|down/reflecting/halfhearted/being|a bit./on that?/reactions./cold tofu.
Get/It's built/It's fine/It's a|down/with weakness/if the hit/terrible|lower./in mind./is small./composition.
Show/I wanted/Let's compare/Let's pick|your/to see/the results/ready-made|skill./the result./together./food.
Come/I'm going/I saw/I chased|at/out late/it far away/it nearby|me!/today./please./but missed it.
Try/If it withers/If it's seen/If it's taken|it/it's worth/it's a/you're|then!/trying./hermit crab./homeless.
No/Everyone has/Any stance/That much|guts?/a bad back/is fine/back pain|Try me!/and no guts./by me./is out of line.
Rush/It's a scary/It's a good/It's expensive|in and/story but/book but/and|lose./not funny./not really./won't sell.
Fight/That makes/Goodbye/If you'd like|all/a whole set/everyone/the money|out!/of volumes./is leaving./take it all.
Slip up/Oil and water/The decision/Stop|or/will/was/crying.|bleed./fight./rather cheap./Go!""",
"""Who/Watching/Knowing/Power|are/a lovers' spat/that change/given|you?!/is funny!/helps!/back!
I'll/I'll have you/I won't let/Mom|shut/paint/you go home/has|you up!/on a screen!/on time!/an outie!
Fight/Come back/Come over/Dog|to/sane/and have/walks,|live!/again!/fun!/gets hit
Hide/That's my first/I once/First thing|that/look at/seen an/in the morning|face!/a wig!/icicle!/I'll see a horn.
Get/Hurry/Grab/Enjoy|here./and get/some/the fun|Fight!/soy flour!/pieces!/already!
Shut/That line/The rest/That road|up/is quick/will annoy/is slow|now!/and sweet!/you!/but we'll go!
Save/Choose your/The cat/Even asleep|it/bedding/is cute/and awake|for bed!/after a nap!/when sleeping./I'm hyper.
You'll/I'm sure/It's about/Finally I'm|regret/it'll come/the right/a sailor|this./again./time!/at last!
Don't/Don't touch/Freshly picked/My mouth|talk/that hand/grab bags/is finally|down!/it's filthy!/are here!/closing!
Cut/Don't copy/Why not/Try|that/the monkey/the open shirt/that wild|crap./like that./look?/dance?
Grit/Get a brush/Ha! I'm/Mom's|your/and towel/frozen/fishing pond|teeth!/I'm done for!/in place!/is here!
Quit/That's/Maybe/It's|talking/an excuse/you know/a loss|shit!/again./nothing?/of zero.
You'll/I'll pet/I'll tie/I'll house|drop/my parents/the teacher/my friend|fast./suddenly./in a flash./downstairs.
Quit/Is that/Living/Maybe you're|the/a bird/as a gigolo/using a can|staring!/singing?/is rough./to water.
Know/The lady/The young lord/The old soul|who/gets along/wants to know/can tell|I am?/with anyone!/someone!/anyone!
Don't/Don't add/If you run/If you dance|try/a little/that fast/in a mask|me!/more!/I'll sleep!/that's fine!
One/I'll pin/I'll win/I'll stop|hit./it with/her with/him with|Done./a sweet bun./a curry bun./white bread.
Look/Let's gently/Let your/Just stop|like/wrap our/heart/the car|a fool?/arms around./run free./and go.
I'll/I'd sell/I've got/Will that|go/my troubles/my health/door|all out./without effort./by muscle./fall open?
I'll/I'll skim/I'll pour/We|crush/your words/cement/wait|you!/in a second!/in the trash!/for love.""",
"""I/I heard/We rode/To be,|dreamt/about him/together/live,|of you./in school./this morning./stay.
What's/Order/Explain/Fool,|this/takeout/friendship/just|I feel?/for me./to me./shoot!
I/I dressed up/I tremble/Send|came/to see/thinking/kids|for you./you today./of love./away!
My/At least/Somehow/Nothing|heart's/my breath/my core/the sore spot|warm./is still here./warmed up./feels cold.
I love/After all that/I thought/If you found|our/talking/you'd agree/the answer|talks./was it fun?/did you smile?/be glad!
Hate/Don't you/Did you/Can you|me/like my face/feel grumpy/mean last night|so much?/really?/about that?/as revenge?
It/Slapping/Folding/Cutting|hurts/hands/it up/that thing|to fight./wins the game./brings luck./brings a curse!
Is this/Am I/Did I/Hello?|a/be ignored/mistake it/who is|crush?!/again?!/for nerves?!/calling?!
Hear/I'm trying to/I'd love to/I ought to|my/find/master/ask for|feelings./the booth./the basics./more sincerity.
Your/When foxes/When birds/When smokers|glare/trick me/bite me/rub me|hurts./it's awful./it's painful./it's strange.
It/My mom's/My favorite/This isn't|can't/height/body type/about|end here!/won't break!/won't chase!/a leaf!
I/I won't/I finally/I feel|want/get hurt/made it/a pain|you closer!/there!/come here!/up close!
I fight/I'll take/I'll sing/I'll laugh|with/with a weight/about the past/after the joke|heart!/attached!/to you!/is over!
Know/I idly/Crestfallen/When we elope|how/eat mints/hide in/wear a cape|I feel?/for fun./my tent./right?
I'm/It's a skit/After talking/We wrote|dead/and only/it seems/and published|serious./he's missing./it's a joke./a book.
You're/Now I'm/I used to be/I was|my/my teacher/your student/your parent|love./today!/long ago!/before!
This/I need/At last/It's always|is/more luck/this guy/this place|destiny./to win./is a driver./a playground.
Take/See my/Show me/Cash|my/spirit/mom's resolve/buys|heart!/today!/right now!/justice.
I'm/The rest/For example/The monk|into/are busy/it's midnight/you're the|you!/right now./for you./center!
Let's/Hey!/Well!/No way!|get/Your fist/Your kick/Keep your|closer!/is shallow./is high./head low!""",
"""It'll/No problem/It's all right/Love|barely/the hardship/the worry/my|hurt./lasts a month./lasts a lifetime./ship!
Here/Come over/Maybe I'll/Spare|to/to draw/swim here/the|look bad?/a picture./doggy style./face!
Wash/Cut/Tap/A hole?|up./your hair/your feet/I'll|Retry./looking sharp./and dance./hide.
Go/If you're sleepy/If your mood/If your drive|hard/and weak,/won't change,/won't kick in,|or bleed./you'll be late./you'll get sad./you'll forget.
Weak/The stronger/The softer/The sicker|dogs/the stomach,/the howl,/the act,|bark!/he eats more./I look more./he sleeps more.
Save/Forget your/Keep your/Cancel your|your/gloomy protest/shocking news/fancy order|taunts./for yourself./to yourself./now.
Quit/Run away/As I ran/If we elope|hiding!/and a crowd/I bought it/the buyer|Fight!/came after me./easily./showed up.
Hide/I know/I wanna show/I watched|that/the pain/the tree/that fishing|mug./too well./I erased./trip.
Grovel/Hug/Whisper/Climb|at my/by the bird's/in the cat's/on the dog's|feet./neck./ear./paw.
Beat/You picked/You asked/You stop|me?/us?/him?/at home?|Hah!/You're serious./So casual./No idea.
Cry./What if/Only if/Just because|I won't/you fly,/you listen,/you call,|stop./I won't quit./I won't show./I won't answer.
Help me/You're a/I can/It's like|kill/useless bum/poke your eyes/rice with eel|time./I'm hooked./out for you./in a bowl.
Punks,/Sleepers/Baskets/Monkeys|move/should leave/should raise/should shout|it!/a gap./prices./over there.
See/That gap in/This error/That gift|the/height is/is historic/is natural|gap?/natural./maybe./or not.
Die/Play/Run/Stay over|and/and sell it!/and buy it!/and eat sushi!|atone!/Today!/Tonight!/Tomorrow!
Got/Doesn't/Isn't/Wasn't|shaky/your skin/the distance/your dancing|knees?/smooth?/growing?/good?
Scared?/If you told/If you fake it/If you take|Give/on me,/to skip class,/control,|up!/I want to quit./time to quit?/I'll stop.
Be/You'll have to/Can you/You'll never|my toy/turn into/become/make|now!/my present./your gift?/a tribute.
Lose/Don't eat/I won't look/That's nice|with/the snacks/if my wife/if you can|style./you bought./wins./roll it.
Try/Teacher,/If needed/Gods?|to/show me/I'll submit/River?|resist./a winning plan./a draft./No.""",
"""Hey,/Hey!/Haha!/To be|you/Lend me/Is the test/or not|scared?/some money./tomorrow?/to be
Can/How far/Will you/Want|you/could you/help me/to be|stay up?/run?/to the end?/wax?
Say/If I buy it/This time/Loose|sorry./now, will you/I won't/lips|I'll stop/cut the price?/go easy./sink boats
A/It's extra/It's pretty/It's oddly|century/quick to lose/early to run/late to blush|early./that way./like that./now.
Hurry/Chew/Carry it/Run|up!/slowly/carefully/quickly|Fight!/it won't come./before you go./and trip.
Amuse/A little/A teaspoon/A bit of|me/music/is easy/fun|now!/would help./thanks./every day.
You/Okay./Got it!/No way!|backing/The maid/I can't see/My legs|off?/is pushing./my feet./are standing.
Cry/If you laugh/If you sleep/If you talk|later./soon,/eyes open,/that suddenly,|Too bad/I won't see it./you'll sleep./I can't hear.
One/Start it/I'll walk/I'll go up|hit/using/in/to|ends it./one line./one step./the first floor.
Fine,/I don't need it,/I won't look,/So fancy,|I'll/we're even/so I'll lower it/so I'll help|fight./and step over./for now./you out.
You've/Huh?/Oh,/Ah,|got/a brother/my hometown/heartless|nerve./is that so?/at last!/that's why!
Learn/Bet you/I know you/Looks like you|or/won't see/won't come/won't do it|die./unless I look./unless you fall./unless here.
No/Don't do/Don't wave/Don't bring|stupid/a great/a stylish/a beautiful|stunts./impression./gesture./anemone.
Doubt/When you/Once you/Unless you|me?/taste it,/chew it,/drink it,|Bleed./it's a double./it's good./it's bad.
I'll/You should/I should/You want|beat/that line/that name/that wish|it out!/shouted./called out./granted?
Time/I guess/It seems/Apparently|for/eyelashes are/being pushy/eyebrows are|a lesson./unnecessary./possible./impossible.
Ready/There are/There's/I'm not|for/complications/a demand/going to|this?/though./apparently./work today.
One/Care to/Feel like/Ready to|last/look at some/ignore the/submit your|stand?/scribbles?/afterword?/notes?
Slip up/Blush/Relax/Own up|or/if nervous/then/and|die!/you'll live./you survive./you can live.
Joke/At square one/Softly/Heaven|to my/your hands/at your feet/or|face?/get wet./it comes./hell?"""
]


def translate(raw):
    source = json.loads(re.sub(r"//[^\r\n]*","",raw))
    groups = source["list"]
    check(len(groups)==len(GROUPS)==9, 'Missing taunt group')
    entries = []
    all_options = []
    for g,group in enumerate(groups):
        patterns = GROUPS[g].splitlines() if g<len(GROUPS) else []
        check(len(patterns)==len(group),f"Group {g} changed")
        for p,pattern in enumerate(group):
            columns = patterns[p].split("|") if patterns else []
            if columns:
                check(len(columns)==3,f"Pattern {g}.{p}")
            for col,options in enumerate(pattern):
                values = columns[col].split("/") if columns else []
                if values:
                    check(len(values)==len(set(values))==4,f"Column {g}.{p}.{col}")
                for slot,option in enumerate(options):
                    jp,flag=option
                    if values:
                        en = values[slot].strip() + (" " if col < 2 else "")
                        entries.append(dict(id=f"tanka:{g}:{p}:{col}:{slot}",jp=jp,en=en,stage="draft",source_sha256=sha(jp.encode())))
                        option[0]=en
                    all_options.append((jp,flag,option[0]))
    iterator = iter(all_options)
    def replace(match):
        jp,flag,en=next(iterator)
        check(json.loads(match.group(0))==[jp,flag],"Taunt order changed")
        return match.group(0).replace(match.group(1),json.dumps(en),1)
    output = re.sub(r'\[\s*("(?:[^"\\]|\\.)*")\s*,\s*[012]\s*\]',replace,raw)
    check(next(iterator,None) is None and json.loads(re.sub(r"//[^\r\n]*","",output))==source,"Taunt readback")
    check(len(entries)==2160, 'Incomplete option table')
    return output,entries
