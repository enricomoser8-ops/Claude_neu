# Story: ideas and script

Course: lessons 6, 7, 8 (prompts 06-10) and the Story Idea Library. The studio's `CLAUDE.md` and
`quality-rules.md` win over this file.

## What makes a video work, in this order
1. **The theme and its rule** ("In this town, …").
2. **A script that holds you**: funny, dynamic, a new picture every few seconds.
3. **Clear shots**: you understand each one in a glance, even without sound.
4. The scenery comes after. A beautiful town never saves a weak rule.

## Ideas
Offer **4 to 6 original ideas**, each in 3 lines: the rule (the first sentence, as it will be said), the place (a
new one: see `look.md` § A new place), the twist or ending. Say which one you'd pick and why. The user chooses.

What makes a strong rule:
- **True for the whole town**, and both **seen and heard in the first second** (the first shot shows it working).
- **The viewer places themselves**: "what would mine be?" (a number above your head, a price on your name, a
  colour you turn when you lie). That's what makes people comment.
- **An injustice that intrigues**: everyone has it, the hero doesn't (or has it wrong): "Except me."
- **Showable on screen**: a counter, a height chart, a number or a bubble above heads, a colour, a body that changes.

Formats that work (pick per idea, mix freely):
| Format | Recipe | Length |
|---|---|---|
| **Town rule + exception** | rule → concrete funny details of everyday life with the rule → "Except me" → the hero's goal → attempts that escalate → reveal → ending that flips the first line | 250-290 words |
| **Innuendo** | an absurd rule, clues the kid doesn't connect (the viewer does), an investigation, **a clean cut just before the reveal**. Always suggested, never explicit. The rule and the exception make the secret guessable ("every kid looks like his dad. Except me.") | 150-230 words |
| **Monster** | **no humour**: serious, intriguing, a little scary. One very detailed monster whose giant trait IS the rule (huge ears: it hears every sound), a town equipped against it (signs, sirens, markings). Opens in daylight like every video; the monster may come at dusk | 220-280 words |
| **Body change** | every time you do X, part of you grows ("every time you say no, your neck gets longer"). Changes in readable steps (pop + bounce), a measure on screen, funny consequences in town (doors too small, hats flying), escalation to the absurd | 220-280 words |
| **Trend sound** | intro said in one breath → the trending sound **alone** (≤ 10 s, cuts on the beats, punch-ins) → the story resumes. Only a sound the user has the right to use; never reuse the image of someone else's video | 150-250 words |

Writing rules for ideas: never recycle a detail already used by the studio (check `CLAUDE.md`); light jokes, not
total nonsense; no brands, no famous characters, no copy of another creator's story. A Part 2 only if the user plans
one.

## Script
**Shape**
- Starts with **"In this town, …"**. The rule and the exception are heard in the **first 3 seconds**.
- First person, short sentences made to be said out loud. **≈ 250-290 words → ≈ 65-75 s** after voice processing
  (over one minute matters for TikTok's creator rewards; under 80 s keeps people to the end). Implied stories:
  shorter.
- The hero says "I" and is **not named** (and doesn't introduce themselves), unless their name IS the story.

**Rhythm**
- A **beat every ≈ 3 seconds**: a situation + its punchline (one or two sentences).
- **Two gag-illustrations per idea** (one if it's enough, never three): "Mister Dale says he loves mowing his
  lawn. His shadow is asleep in a hammock."
- **Every sentence is an image and moves the story forward.** "I felt lonely" can't be shown; "I ate alone, next to
  a table of kids whose shadows were having a party" can. Cut sentences that add nothing ("I'm nine.").
- **The hero's goal is set early** (before ≈ 20 s): "So I decided to find out what I really want."
- Relaunch lines ("Then it got worse.", "That's when I figured it out.") **only at a change of stage**.
- "But me? / And me?" only when the hero really is the exception.

**Toolbox** (use what the story needs, not everything)
- "Except me." — the exception makes the viewer guess the secret.
- One funny detail per shot (the background tells a second joke).
- Something scary or intriguing shown early.
- An innuendo the kid doesn't get.
- The rule shown on screen (counter, height chart, number above heads).
- A body that changes (head bigger at each…, neck longer at each…).
- A gag from the beginning that becomes the solution at the end.
- A last line that flips the first one. Or an ending cut on suspense (only if a Part 2 is planned).

**Timeline of a 70-second story** (a guide, not a mould)
| Time | What happens |
|---|---|
| 0-3 s | the rule + "Except me." (or the hero's twist on it) |
| 3-18 s | 3-4 beats of the rule in everyday life, each with its punchline |
| 18-22 s | the injustice and the hero's goal |
| 22-45 s | attempts, each worse or stranger than the last; one relaunch line |
| 45-60 s | the turning point: "That's when I figured it out." |
| 60-75 s | the reveal and the last line (it flips the first one, or cuts on suspense) |

## The two files (in `videos/NN-name/`)
- `script.txt`: **exactly the words that will be said**, one sentence per line. Nothing else (no titles, no notes,
  no stage directions): the timing tool reads all of it.
- `elevenlabs.txt`: the same text with delivery tags at the start of sentences: `[excited]`, `[surprised]`,
  `[proudly]`, `[deadpan]`, `[nervous]`, `[confused]`, `[laughing]`, `[shouting]`. The first line in `[excited]` so that
  "In this town" **rises**. **Never `[whispers]` or `[mysterious]`** (they come out quiet and slow).
  A word that a sound will replace: write a short placeholder the voice can say (e.g. "Pop!") and note it; the
  voice chain swaps it (`production.md` § Sounds in the voice).
- Show the user: the script, its word count, the estimated length (words ÷ 3.9 per second), and in one line per
  part what we'll see. **Wait for their OK**: it's the main validation of the video. Change what they ask, precisely.
