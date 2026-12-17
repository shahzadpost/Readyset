"""Builds the Writing prompt bank for ReadySet.

    python3 -I content/writing/build.py public/data/writing.json content/writing/writing-prompts-y3-y9.xlsx

All prompts are original ReadySet writing. Past ACARA prompts (2008-2016) were read
privately only to match the format: one prompt, a short stimulus, "Think about" and
"Remember to" lists. No topic or wording is copied.

Like NAPLAN, Years 3 and 5 share prompts and Years 7 and 9 share prompts. Each prompt
is a narrative (a story) or persuasive writing. Everything is "Reviewed by teacher (17 Dec 2026)".

Prompt fields:
  id     W35-N-01 (band 3/5, Narrative, number) or W79-P-03 (band 7/9, Persuasive)
  years  year levels that see it
  genre  narrative | persuasive
  title  the heading on the prompt page
  lead   1-3 short paragraphs that set up the task
  task   the main instruction (bold on the page)
  ideas  stimulus: {heading: [items]} the child can use or ignore
  think / remember  the two lists under the task (defaults by genre and band)
"""
import json
import sys

STATUS = 'Reviewed by teacher (17 Dec 2026)'

THINK = {
    'narrative': [
        'who your characters are and where they are',
        'the problem or complication that makes the story interesting',
        'what your characters do about the problem',
        'how your story ends',
    ],
    'persuasive': [
        'what you believe about the topic',
        'your best reasons, and how you can explain each one',
        'what someone who disagrees might say, and how you would answer them',
    ],
}
REMEMBER = {
    'narrative': [
        'plan your story before you start',
        'choose your words carefully',
        'write in sentences',
        'pay attention to your spelling, punctuation and paragraphs',
        'check and edit your writing when you finish',
    ],
    'persuasive': [
        'plan your writing before you start',
        'start with an introduction that tells the reader your opinion',
        'give a new paragraph to each reason',
        'finish with a conclusion that sums up your reasons',
        'choose words that will convince your reader',
        'check and edit your spelling and punctuation',
    ],
}

# Planning help shown beside the editor (not part of the prompt itself).
PLAN = {
    'narrative': {
        '35': [
            ['Beginning', 'Who is in the story? Where and when does it happen?'],
            ['Problem', 'What goes wrong, or what does the character want?'],
            ['Middle', 'Two or three things that happen as they try to fix it.'],
            ['Ending', 'How is the problem solved? How does the character feel?'],
        ],
        '79': [
            ['Orientation', 'Character, setting and mood. Start close to the action.'],
            ['Complication', 'What disrupts things? What is at stake for the character?'],
            ['Rising action', 'Two or three events that build tension. Show, don\'t tell.'],
            ['Climax', 'The turning point or hardest moment.'],
            ['Resolution', 'How it ends, and what has changed for the character.'],
        ],
    },
    'persuasive': {
        '35': [
            ['Introduction', 'Say what the topic is and what you think.'],
            ['Reason 1', 'Your strongest reason, and an example.'],
            ['Reason 2', 'Another reason, and why it matters.'],
            ['Reason 3', 'One more reason (or answer the other side).'],
            ['Conclusion', 'Say your opinion again and sum up your reasons.'],
        ],
        '79': [
            ['Introduction', 'Hook the reader, give some background, state your position clearly.'],
            ['Argument 1', 'Strongest point + evidence or example + why it matters.'],
            ['Argument 2', 'Second point, developed the same way.'],
            ['Counter-argument', 'What the other side says, and why it is weaker.'],
            ['Conclusion', 'Restate your position, sum up, end with a strong final thought.'],
        ],
    },
}

P = []


def add(id, genre, title, lead, task, ideas):
    band = id[1:3]
    P.append({
        'id': id,
        'band': band,
        'years': [int(band[0]), int(band[1])],
        'genre': genre,
        'title': title,
        'lead': lead,
        'task': task,
        'ideas': ideas,
        'think': THINK[genre],
        'remember': REMEMBER[genre],
        'st': STATUS,
    })


# ---------------- Years 3 and 5: narrative ----------------
add('W35-N-01', 'narrative', 'The door in the tree',
    ['At the bottom of an old tree, half hidden by leaves, there is a tiny door. It has never been there before.'],
    'Write a story about a character who finds a door where no door should be.',
    {'Characters': ['a curious girl', 'a nervous boy', 'a grandparent', 'a lost puppy'],
     'Things they might find': ['a tiny key', 'a talking bird', 'a staircase going down', 'a note with their name on it']})
add('W35-N-02', 'narrative', 'Swap',
    ['What would happen if you woke up one morning and you had swapped places with someone, or something, else?'],
    'Write a story about a character who swaps places with someone or something for one day.',
    {'Who or what to swap with': ['a pet', 'a teacher', 'a big brother or sister', 'a superhero', 'a goldfish'],
     'Where the day could go': ['school', 'a busy kitchen', 'a football final', 'the vet']})
add('W35-N-03', 'narrative', 'The invention',
    ['Some inventions help people. Some inventions do things nobody expected.'],
    'Write a story about an invention that does not work the way it should.',
    {'Inventions': ['a homework robot', 'a shoe that can fly', 'a machine that makes anything you draw', 'a remote that pauses time'],
     'Characters': ['a young inventor', 'a best friend', 'a cranky neighbour']})
add('W35-N-04', 'narrative', 'The big storm',
    ['The sky turned dark. The wind began to howl. Everyone hurried inside, except for one person.'],
    'Write a story about what happens to a character during a big storm.',
    {'Places': ['a farm', 'a camping trip', 'a boat', 'a town by the sea'],
     'Ideas': ['someone needs help', 'a strange light in the sky', 'the power goes out', 'an animal is lost']})
add('W35-N-05', 'narrative', 'Just one more day',
    ['It is the last day of the school holidays. Nothing exciting has happened all break. Then something changes everything.'],
    'Write a story about an unexpected adventure on the last day of the holidays.',
    {'Characters': ['twins who never agree', 'a new kid in the street', 'a grandparent with a secret'],
     'Things that could happen': ['a mysterious parcel arrives', 'a hot-air balloon lands nearby', 'the family car breaks down somewhere strange']})
add('W35-N-06', 'narrative', 'Tiny',
    ['Imagine you were suddenly as small as an ant. Ordinary places would become huge and exciting, and maybe dangerous.'],
    'Write a story about a character who becomes very small.',
    {'Places': ['the backyard', 'a kitchen table', 'a school bag', 'a garden pond'],
     'Problems': ['a hungry cat', 'getting home again', 'nobody can hear them', 'a rain shower']})

# ---------------- Years 3 and 5: persuasive ----------------
add('W35-P-01', 'persuasive', 'Every family should have a pet',
    ['Lots of families have a pet: a dog, a cat, a fish or even a lizard. Other families do not.',
     'Some people think every family should have a pet. Others think pets are too much work.'],
    'Write to convince a reader of your opinion. Should every family have a pet?',
    {'Some people say': ['pets teach children to be responsible', 'pets are good company'],
     'Other people say': ['pets cost a lot of money', 'some homes are too small for pets']})
add('W35-P-02', 'persuasive', 'No more homework',
    ['Many children do homework after school. Some people think homework helps you learn. Others think children should have their afternoons free.'],
    'Should homework for primary school children be stopped? Write to convince a reader of your opinion.',
    {'Some people say': ['homework helps you practise', 'it shows parents what you are learning'],
     'Other people say': ['children need time to play and rest', 'families are busy after school']})
add('W35-P-03', 'persuasive', 'Longer lunch breaks',
    ['At most schools, lunch break is about 40 minutes. Some students think it should be much longer.'],
    'Should schools have longer lunch breaks? Write to convince a reader of your opinion.',
    {'Some people say': ['children need time to run around', 'there is not enough time to eat and play'],
     'Other people say': ['there would be less time for learning', 'the school day would finish later']})
add('W35-P-04', 'persuasive', 'A garden at every school',
    ['Some schools have a vegetable garden where students grow food and look after plants.'],
    'Every school should have a vegetable garden. Do you agree or disagree? Write to convince a reader.',
    {'Some people say': ['students learn where food comes from', 'gardening is healthy and fun'],
     'Other people say': ['gardens need a lot of care in the holidays', 'the money could be spent on other things']})
add('W35-P-05', 'persuasive', 'Zoos',
    ['Zoos let people see animals from all over the world. Some people love zoos. Other people think animals belong in the wild.'],
    'Are zoos a good thing? Write to convince a reader of your opinion.',
    {'Some people say': ['zoos help protect animals that are in danger', 'people learn about animals'],
     'Other people say': ['animals need space to roam', 'wild animals should live in the wild']})
add('W35-P-06', 'persuasive', 'Paid for chores',
    ['In some homes, children get pocket money for doing jobs like washing up or tidying their room. In other homes, everyone helps for free.'],
    'Should children be paid for doing jobs at home? Write to convince a reader of your opinion.',
    {'Some people say': ['it teaches children about money', 'it rewards hard work'],
     'Other people say': ['everyone in a family should help', 'children might only help when they are paid']})

# ---------------- Years 7 and 9: narrative ----------------
add('W79-N-01', 'narrative', 'Twenty years late',
    ['A letter arrives. The envelope is yellowed and the stamp is twenty years old. It was posted long ago, but it has only just been delivered.'],
    'Write a narrative about a character who receives a message that arrives many years too late.',
    {'Who it might be from': ['a parent', 'a stranger', 'the character\'s younger self', 'a friend who moved away'],
     'What it might change': ['a family secret', 'a missed chance', 'an old promise', 'a mystery solved']})
add('W79-N-02', 'narrative', 'No signal',
    ['The screen shows two words: No signal. There is no way to call anyone, check a map or ask for help.'],
    'Write a narrative about a character who is cut off from the outside world.',
    {'Settings': ['a hiking trail at dusk', 'a broken-down bus on an outback road', 'a lift stuck between floors', 'an island after a storm'],
     'Things to think about': ['who they are with', 'what they must decide', 'what they learn about themselves']})
add('W79-N-03', 'narrative', 'The photograph',
    ['A photograph falls out of an old book. In the background of the picture is something that should not be there.'],
    'Write a narrative that begins with the discovery of a photograph.',
    {'What it could show': ['a familiar face in an impossible place', 'a house that no longer exists', 'the character themselves, years before they were born'],
     'Moods': ['mysterious', 'funny', 'sad', 'tense']})
add('W79-N-04', 'narrative', 'The crossroads',
    ['Some choices are small. Others change everything that comes after them.'],
    'Write a narrative about a character who must make a difficult choice.',
    {'Choices': ['tell the truth or protect a friend', 'stay or leave', 'take a risk or play it safe', 'follow the rules or do what is right'],
     'Settings': ['a sports final', 'a family business', 'a city at night', 'a remote country town']})
add('W79-N-05', 'narrative', 'Beneath the surface',
    ['Things are not always what they seem. Under the calm surface of a lake, a town or a person, something else may be waiting.'],
    'Write a narrative about something hidden beneath the surface.',
    {'Ideas': ['a frozen lake', 'a quiet neighbour', 'an old shipwreck', 'a perfect-looking school', 'a smile that hides worry']})
add('W79-N-06', 'narrative', 'The night shift',
    ['When most people are asleep, a different world wakes up: hospitals, bakeries, trains, security guards and animals that only come out in the dark.'],
    'Write a narrative set during one night, while most people are asleep.',
    {'Characters': ['a nurse', 'a baker\'s apprentice', 'a lost tourist', 'a teenager who cannot sleep', 'a night-time animal'],
     'Settings': ['an empty train station', 'a hospital ward', 'a city rooftop', 'a wildlife park']})

# ---------------- Years 7 and 9: persuasive ----------------
add('W79-P-01', 'persuasive', 'Start school later',
    ['Most high schools start at about 8.45 am. Some sleep researchers say teenagers would learn better if school started later in the morning.'],
    'Should high schools start at 10 am? Write to persuade a reader of your point of view.',
    {'Some people say': ['teenagers need more sleep', 'students would concentrate better'],
     'Other people say': ['parents need to get to work', 'the day would finish too late for sport and part-time jobs']})
add('W79-P-02', 'persuasive', 'Social media at 16',
    ['In Australia, people under 16 cannot have accounts on many social media platforms. The rule is meant to protect young people.'],
    'Is a minimum age of 16 for social media a good idea? Write to persuade a reader of your point of view.',
    {'Some people say': ['it protects young people from bullying and harmful content', 'teenagers will spend more time with friends in person'],
     'Other people say': ['young people use social media to stay connected and learn', 'the rule is easy to get around']})
add('W79-P-03', 'persuasive', 'A four-day school week',
    ['Some schools overseas have trialled a four-day week, with slightly longer school days.'],
    'Should Australian schools move to a four-day week? Write to persuade a reader of your point of view.',
    {'Some people say': ['students and teachers would be less tired', 'families would have more time together'],
     'Other people say': ['working parents would need care for an extra day', 'longer days would be hard for younger students']})
add('W79-P-04', 'persuasive', 'Voting at 16',
    ['In Australia, people must be 18 to vote in elections. In some countries, 16-year-olds can vote.'],
    'Should 16-year-olds be allowed to vote? Write to persuade a reader of your point of view.',
    {'Some people say': ['decisions made today affect young people the most', '16-year-olds can work and pay tax'],
     'Other people say': ['most 16-year-olds are not ready', 'young people could be easily influenced']})
add('W79-P-05', 'persuasive', 'A second language for everyone',
    ['Australia is home to people who speak hundreds of languages. Yet many students stop learning a second language early in high school.'],
    'Every student should learn a second language until the end of Year 10. Do you agree? Write to persuade a reader.',
    {'Some people say': ['it opens doors to jobs and travel', 'it helps you understand other cultures'],
     'Other people say': ['students should choose their own subjects', 'time is better spent on other skills']})
add('W79-P-06', 'persuasive', 'Game on',
    ['Many young people spend hours playing video games. Some adults worry about this. Others say games are good for you.'],
    'Are video games good for young people? Write to persuade a reader of your point of view.',
    {'Some people say': ['games build problem-solving and teamwork', 'games are a way to relax and connect with friends'],
     'Other people say': ['games take time away from exercise and sleep', 'some games are designed to be hard to stop playing']})

# ---------------- Second batch (16 Dec 2026): 3 more of each kind per band ----------------
add('W35-N-07', 'narrative', 'The map in the attic',
    ['Under a pile of old blankets in the attic, a character finds a hand-drawn map. A red cross marks a spot not far from home.'],
    'Write a story about a character who follows a mysterious map.',
    {'Characters': ['two cousins', 'a brave little sister', 'a grumpy old dog', 'a kid who is scared of the dark'],
     'What could be at the cross': ['a buried tin box', 'a secret garden', 'an old friend', 'nothing at all, or is there?']})
add('W35-N-08', 'narrative', 'The day the colours went missing',
    ['One morning, everything is grey. The sky, the grass, even the strawberries. Only one character notices.'],
    'Write a story about a world where something important suddenly disappears.',
    {'What could disappear': ['all the colours', 'every sound', 'gravity', 'all the clocks'],
     'Ideas': ['who took it?', 'how can it be brought back?', 'who helps the character?']})
add('W35-N-09', 'narrative', 'The class pet',
    ['It was your turn to take the class pet home for the weekend. Everything was going well, until Saturday morning.'],
    'Write a story about looking after something that belongs to someone else.',
    {'Class pets': ['a guinea pig', 'a stick insect', 'a goldfish', 'a very clever parrot'],
     'Problems': ['it escapes', 'it starts talking', 'the little brother feeds it something strange', 'it gets sick']})
add('W35-P-07', 'persuasive', 'Screen-free weekends',
    ['Some families have a rule: no phones, tablets or TV on weekends. Other families think screens are fine in moderation.'],
    'Should families have screen-free weekends? Write to convince a reader of your opinion.',
    {'Some people say': ['families talk and play together more', 'children spend more time outside'],
     'Other people say': ['screens can be used for learning and calling family', 'it is a fun way to relax']})
add('W35-P-08', 'persuasive', 'Children should choose the school uniform',
    ['At many schools, adults decide what the uniform looks like. Some students think they should have a say.'],
    'Should students help choose their school uniform? Write to convince a reader of your opinion.',
    {'Some people say': ['students know what is comfortable', 'it makes students proud of their school'],
     'Other people say': ['adults know what lasts and what costs too much', 'students might not agree with each other']})
add('W35-P-09', 'persuasive', 'Everyone should learn to swim',
    ['Australia has many beaches, rivers and pools. Some people think swimming lessons should be part of every school year.'],
    'Should every child have swimming lessons at school? Write to convince a reader of your opinion.',
    {'Some people say': ['swimming keeps you safe near water', 'it is good exercise and fun'],
     'Other people say': ['lessons take time away from other learning', 'pools are far away for some schools']})

add('W79-N-07', 'narrative', 'The last one',
    ['Somewhere, there is a last one of something: the last bookshop in a town, the last tree on a street, the last tram of the night, the last person who remembers.'],
    'Write a narrative about something that is the last of its kind.',
    {'Ideas': ['the last letter carrier', 'the last summer before a move', 'the last speaker of a family language', 'the last day of an old school building'],
     'Moods': ['hopeful', 'bittersweet', 'tense', 'funny']})
add('W79-N-08', 'narrative', 'Wrong number',
    ['The message was not meant for them. But once they had read it, they could not pretend they had not.'],
    'Write a narrative about a character who receives information that was meant for someone else.',
    {'What the message might be': ['a warning', 'an invitation', 'a confession', 'directions to somewhere'],
     'Things to think about': ['what the character decides to do', 'who the message was really for', 'what it costs them']})
add('W79-N-09', 'narrative', 'Against the current',
    ['Everyone else is going one way. One character turns around.'],
    'Write a narrative about a character who goes against what everyone else is doing.',
    {'Situations': ['a crowd leaving a flood zone', 'a team that wants to cheat', 'a family tradition', 'a trend at school'],
     'Settings': ['a river town', 'a crowded festival', 'a training camp', 'a city in the future']})
add('W79-P-07', 'persuasive', 'Phones in class',
    ['Many Australian schools now ban mobile phones during the school day. Some students and parents think the rule goes too far.'],
    'Should mobile phones be banned at school? Write to persuade a reader of your point of view.',
    {'Some people say': ['students concentrate better without phones', 'there is less online bullying during school'],
     'Other people say': ['phones are useful for learning and safety', 'students need to learn to manage phones themselves']})
add('W79-P-08', 'persuasive', 'Paying for plastic',
    ['Every year, millions of plastic bottles end up in landfill and oceans. Some people want a much bigger charge on single-use plastics.'],
    'Should single-use plastic items cost much more, to make people use less? Write to persuade a reader of your point of view.',
    {'Some people say': ['a higher price changes behaviour quickly', 'it protects wildlife and oceans'],
     'Other people say': ['it is unfair on families with less money', 'companies, not shoppers, should fix the problem']})
add('W79-P-09', 'persuasive', 'Community service',
    ['Some schools ask every student to do volunteer work before they finish school, such as helping at an animal shelter, coaching juniors or cleaning up a beach.'],
    'Should every high school student have to do community service? Write to persuade a reader of your point of view.',
    {'Some people say': ['it builds skills and confidence', 'communities benefit from young people\'s help'],
     'Other people say': ['volunteering should be a free choice', 'students already have too much to do']})


def main(out_json, out_xlsx=None):
    ids = [p['id'] for p in P]
    assert len(ids) == len(set(ids)), 'duplicate id'
    for band in ('35', '79'):
        for g in ('narrative', 'persuasive'):
            n = sum(1 for p in P if p['band'] == band and p['genre'] == g)
            assert n >= 6, (band, g, n)
    bank = {'domain': 'writing', 'plan': PLAN, 'prompts': P}
    with open(out_json, 'w', encoding='utf-8') as f:
        json.dump(bank, f, ensure_ascii=False, indent=1)
    print(f'{len(P)} prompts -> {out_json}')
    if out_xlsx:
        import openpyxl
        from openpyxl.styles import Alignment, Font
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = 'Writing prompts'
        head = ['ID', 'Years', 'Type', 'Title', 'Lead', 'Task', 'Stimulus ideas', 'Status', 'Reviewer', 'Reviewer notes']
        ws.append(head)
        for c in ws[1]:
            c.font = Font(bold=True)
        for p in P:
            ideas = '\n'.join(f'{k}: ' + '; '.join(v) for k, v in p['ideas'].items())
            ws.append([p['id'], ' and '.join(map(str, p['years'])), p['genre'].title(), p['title'],
                       '\n'.join(p['lead']), p['task'], ideas, p['st'], '', ''])
        widths = [11, 9, 11, 26, 50, 45, 50, 28, 14, 30]
        for i, w in enumerate(widths):
            ws.column_dimensions[chr(65 + i)].width = w
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical='top')
        ws.freeze_panes = 'A2'
        wb.save(out_xlsx)
        print(f'review sheet -> {out_xlsx}')


if __name__ == '__main__':
    main(*sys.argv[1:])
