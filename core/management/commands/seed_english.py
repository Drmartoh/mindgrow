"""
Grade-appropriate English skills: Phonics, Pronunciation, Comprehension, Story Creation.
Research-based scope: Pre-K/K (letter sounds, rhyming) → 1st (CVC, blends) → 2nd–5th (digraphs, comprehension, story elements).
"""
# Grade levels: 0=Pre-K, 1=K, 2=1st, 3=2nd, 4=3rd, 5=4th, 6=5th
GRADE_PREK, GRADE_K, GRADE_1, GRADE_2, GRADE_3, GRADE_4, GRADE_5 = 0, 1, 2, 3, 4, 5, 6


def get_english_skills_for_grade(grade_level):
    """
    Return list of (code_suffix, skill_name, description, questions) for the given grade.
    Each questions is (text, option_a, option_b, option_c, option_d, correct_letter, explanation).
    """
    all_skills = [
        _phonics_skill(grade_level),
        _pronunciation_skill(grade_level),
        _comprehension_skill(grade_level),
        _story_creation_skill(grade_level),
    ]
    return [s for s in all_skills if s[3]]  # drop if no questions


def _phonics_skill(grade_level):
    """Phonics: Learn to sound out words step-by-step. Letter sounds → CVC → blends → digraphs → long vowels."""
    code = "PHONICS"
    name = "Phonics"
    desc = "Learn to sound out words step-by-step."
    questions_by_grade = {
        GRADE_PREK: [
            ("Which letter makes the sound at the start of 'apple'?", "A", "B", "C", "", "A", "Apple starts with A. We say /a/."),
            ("Which letter makes the sound at the start of 'ball'?", "A", "B", "C", "", "B", "Ball starts with B. We say /b/."),
            ("What sound does the letter 'S' make?", "sss", "mmm", "rrr", "", "A", "S says /s/ like in sun and snake."),
            ("Which picture word starts with 'M'?", "moon", "sun", "cat", "", "A", "Moon starts with M."),
            ("What sound does 'T' make?", "ttt", "sss", "nnn", "", "A", "T says /t/ like in top and ten."),
        ],
        GRADE_K: [
            ("Which word has the same beginning sound as 'cat'?", "cup", "dog", "fish", "", "A", "Cat and cup both start with /k/."),
            ("What is the first sound in 'sun'?", "s", "u", "n", "", "A", "Sun starts with the /s/ sound."),
            ("Which word rhymes with 'hat'?", "mat", "run", "big", "", "A", "Hat and mat rhyme – they end the same."),
            ("Sound out: C-A-T. What word?", "cat", "bat", "rat", "", "A", "C says /k/, A says /a/, T says /t/. Together: cat."),
            ("Which letter says /b/?", "B", "D", "P", "", "A", "B says /b/ like in ball and bed."),
            ("Which word is 'dog' when you sound it out?", "dog", "bog", "log", "", "A", "D-o-g: dog."),
        ],
        GRADE_1: [
            ("Which word has a short 'a' sound?", "cat", "cake", "rain", "", "A", "Cat has the short /a/ sound in the middle."),
            ("Sound out: P-I-G. What word?", "pig", "dig", "big", "", "A", "P-i-g says pig."),
            ("Which two letters make the 'sh' sound in 'ship'?", "sh", "ch", "th", "", "A", "S and H together say /sh/."),
            ("Which word has the 'ch' sound?", "chin", "ship", "thin", "", "A", "Chin starts with /ch/."),
            ("What sound do we hear at the end of 'fish'?", "sh", "ch", "th", "", "A", "Fish ends with the /sh/ sound."),
            ("Which word rhymes with 'sit'?", "hit", "sat", "set", "", "A", "Sit and hit rhyme."),
        ],
        GRADE_2: [
            ("Which word has a long 'a' sound?", "cake", "cat", "cap", "", "A", "Cake has long A (say its name)."),
            ("What do we call two letters that make one sound, like 'th'?", "digraph", "blend", "vowel", "", "A", "Th, sh, ch are digraphs – two letters, one sound."),
            ("Which word has a blend at the start?", "stop", "ship", "chat", "", "A", "St in stop is a blend – two sounds together."),
            ("Sound out: B-L-O-C-K. What word?", "block", "black", "blot", "", "A", "Block has the blend bl- and short o."),
            ("Which word has the 'ng' sound?", "ring", "pin", "run", "", "A", "Ring ends with /ng/."),
            ("Which word has a silent 'e' that makes the vowel say its name?", "bike", "bit", "bill", "", "A", "Bike: the e at the end makes i say its name."),
        ],
        GRADE_3: [
            ("Which word has the vowel team 'ea' saying long E?", "read", "head", "bread", "", "A", "In 'read', ea says long E."),
            ("Which word has two syllables?", "rabbit", "cat", "run", "", "A", "Rab-bit has two syllables."),
            ("What sound does 'igh' make in 'night'?", "long i", "long e", "short i", "", "A", "Igh says long I: night, light."),
            ("Which word has the suffix '-ing'?", "running", "run", "runner", "", "A", "Running = run + -ing."),
            ("Which word has a long 'o' spelled oa?", "boat", "pot", "dot", "", "A", "Oa in boat says long O."),
        ],
        GRADE_4: [
            ("Which word has a prefix that means 'not'?", "unhappy", "redo", "preview", "", "A", "Un- means not: unhappy = not happy."),
            ("Which word has the suffix '-ful'?", "careful", "care", "caring", "", "A", "Careful = care + -ful (full of care)."),
            ("How many syllables in 'elephant'?", "3", "2", "4", "", "A", "El-e-phant has three syllables."),
            ("Which word has a silent letter?", "knight", "night", "light", "", "A", "Knight has a silent K."),
            ("Which two letters can say /f/?", "ph", "gh", "Both A and B", "", "C", "Ph as in phone, gh as in enough."),
        ],
        GRADE_5: [
            ("Which word uses the correct spelling of /shun/?", "action", "actian", "acteon", "", "A", "Action – -tion often spells /shun/."),
            ("Which word has a root that means 'write'?", "describe", "script", "Both A and B", "", "C", "Scrib/script means write: describe, script."),
            ("In 'recycle', what does the prefix 're-' mean?", "again", "before", "not", "", "A", "Re- means again: recycle = cycle again."),
            ("Which word is accented on the second syllable?", "today", "table", "water", "", "A", "To-DAY – stress on the second syllable."),
        ],
    }
    questions = questions_by_grade.get(grade_level, questions_by_grade[GRADE_1])
    return (code, name, desc, questions)


def _pronunciation_skill(grade_level):
    """Pronunciation: Speaking practice to build clear, confident English."""
    code = "PRONUN"
    name = "Pronunciation"
    desc = "Speaking practice to build clear, confident English."
    questions_by_grade = {
        GRADE_PREK: [
            ("Which word do we say with a loud, clear voice?", "All of them", "whisper", "mumble", "", "A", "We try to say every word clearly."),
            ("When we say 'hello', we use our ___?", "mouth and voice", "feet", "hands", "", "A", "We use our mouth and voice to speak."),
            ("Which animal says a sound we can copy?", "dog: woof", "tree", "ball", "", "A", "We can copy sounds to practice speaking."),
            ("What do we do when we want to be heard?", "speak clearly", "stay quiet", "hide", "", "A", "Speaking clearly helps others hear us."),
        ],
        GRADE_K: [
            ("Which word has the same ending sound as 'top'?", "hop", "tap", "both A and B", "", "C", "Top, hop, and tap all end with /p/."),
            ("How do we say 'please' so it sounds polite?", "clearly and kindly", "very fast", "very loud", "", "A", "Saying words clearly and kindly is polite."),
            ("Which word do we say with two parts? Clap: but-ter.", "butter", "cat", "run", "", "A", "But-ter has two parts (syllables)."),
            ("What helps us say words correctly?", "listening first", "closing our eyes", "running", "", "A", "Listening to the word helps us say it right."),
        ],
        GRADE_1: [
            ("Which pair of words sound the same at the end?", "cat, hat", "cat, dog", "hat, run", "", "A", "Cat and hat rhyme – same ending sound."),
            ("Say 'ship' and 'sheep'. Which sound is different?", "the vowel: i vs ee", "the sh", "nothing", "", "A", "Ship has short i; sheep has long ee."),
            ("Which word has three sounds? Stretch it: d-o-g.", "dog", "go", "doggy", "", "A", "D-o-g has three sounds."),
            ("When we read aloud, we should ___?", "say each word clearly", "skip words", "go very fast", "", "A", "Reading aloud clearly helps us learn."),
        ],
        GRADE_2: [
            ("Which word has a different middle sound: cap, cup, or cat?", "cup", "cap", "cat", "", "A", "Cap and cat have /a/; cup has /u/."),
            ("How do we make our voice go up when we ask a question?", "raise pitch at the end", "shout", "whisper", "", "A", "Our voice goes up at the end of a question."),
            ("Which word is stressed on the first part? PEN-cil.", "pencil", "belong", "today", "", "A", "We say PEN-cil, not pen-CIL."),
            ("Say 'thin' and 'fin'. What is different?", "th vs f", "the vowel", "nothing", "", "A", "Th and F are different sounds."),
        ],
        GRADE_3: [
            ("Which sentence should we say with a pause after the comma?", "I like apples, and I like oranges.", "I like apples and oranges.", "Apples are red.", "", "A", "We pause a little at a comma."),
            ("Which word has the stress on the second syllable?", "today", "apple", "happy", "", "A", "To-DAY – second syllable is louder."),
            ("When we want to sound confident, we ___?", "speak clearly and at a steady pace", "mumble", "rush", "", "A", "Clear, steady speech sounds confident."),
        ],
        GRADE_4: [
            ("Which word has a silent letter we do not say?", "lamb", "lamp", "lime", "", "A", "Lamb – we don't say the b."),
            ("How many syllables do we hear in 'beautiful'?", "3", "2", "4", "", "A", "Beau-ti-ful – three syllables."),
            ("Which pair has different vowel sounds?", "read (present) and read (past)", "see and sea", "too and two", "", "A", "Read (present) has long E; read (past) has short e."),
        ],
        GRADE_5: [
            ("In a sentence, which word is usually stressed more: nouns or 'the'?", "nouns", "the", "same", "", "A", "Content words like nouns are stressed; 'the' is usually weak."),
            ("Which tip helps with clear pronunciation?", "Open your mouth and slow down a little.", "Speak as fast as you can.", "Don't move your lips.", "", "A", "Opening your mouth and pacing yourself helps clarity."),
        ],
    }
    questions = questions_by_grade.get(grade_level, questions_by_grade[GRADE_1])
    return (code, name, desc, questions)


def _comprehension_skill(grade_level):
    """Comprehension: Interactive questions that build understanding."""
    code = "COMP"
    name = "Comprehension"
    desc = "Interactive questions that build understanding."
    questions_by_grade = {
        GRADE_PREK: [
            ("In the story, who was the main character?", "the one the story is about", "someone not in the story", "the last word", "", "A", "The main character is who the story is about."),
            ("What happened first in the story?", "the beginning", "the end", "the middle", "", "A", "First means the beginning."),
            ("Where did the story happen?", "the place in the story", "at home only", "nowhere", "", "A", "Stories happen in a place – that's the setting."),
        ],
        GRADE_K: [
            ("If the story says 'The dog ran', what did the dog do?", "ran", "sat", "slept", "", "A", "The story says the dog ran."),
            ("Who is the story mostly about?", "the main character", "the first word", "the title", "", "A", "The main character is who the story is mostly about."),
            ("What do we do when we don't understand a word?", "ask or look for clues", "skip the whole story", "guess randomly", "", "A", "Asking or using clues helps us understand."),
            ("What happened at the end?", "the last thing we read", "the first thing", "something not in the story", "", "A", "The end of the story is the last thing that happened."),
        ],
        GRADE_1: [
            ("The cat sat on the mat. Where was the cat?", "on the mat", "under the mat", "next to the mat", "", "A", "The sentence says 'on the mat'."),
            ("Why did the girl take an umbrella? (Story: It was raining.)", "because it was raining", "because she was cold", "because she was hungry", "", "A", "Raining is why she took an umbrella."),
            ("What is the main idea of a story?", "what the story is mostly about", "the longest sentence", "the first word", "", "A", "Main idea = what the story is mostly about."),
            ("Who did what? (Understanding the character's action.)", "the person and the action", "only the place", "only the time", "", "A", "We look for who did what in the story."),
        ],
        GRADE_2: [
            ("What happened first, next, and last? That is the ___?", "sequence", "title", "author", "", "A", "Order of events is the sequence."),
            ("How did the character feel when she won?", "probably happy or proud", "sad", "angry", "", "A", "Winning usually makes people feel good."),
            ("What was the problem in the story?", "what went wrong or what the character had to fix", "the title", "the last sentence", "", "A", "The problem is what the character has to fix."),
            ("Compare the two animals in the story. How are they the same?", "look at what both have in common", "only say one", "ignore the story", "", "A", "Comparing means finding what is the same or different."),
        ],
        GRADE_3: [
            ("What was the cause? The plant grew because we watered it.", "we watered it", "the plant grew", "because", "", "A", "The cause is why something happened – we watered it."),
            ("What is the main idea of the paragraph?", "the most important point", "a small detail", "the first word", "", "A", "Main idea is the most important point."),
            ("How do we know how the character felt?", "from what they did or said", "we can't know", "from the title only", "", "A", "Actions and words show how characters feel."),
        ],
        GRADE_4: [
            ("What can we infer? The ground was wet, the sky was gray.", "It probably rained.", "The sun was out.", "Nothing.", "", "A", "Wet ground and gray sky suggest rain."),
            ("What is the author's purpose: to teach, to entertain, or to persuade?", "it depends on the text", "always to entertain", "never to teach", "", "A", "Authors have different purposes – we figure it out from the text."),
            ("What is the theme of the story?", "the big idea or lesson", "the title", "the main character's name", "", "A", "Theme is the big idea or lesson."),
        ],
        GRADE_5: [
            ("Summarize the story in one or two sentences.", "Tell the most important parts in order.", "Copy every sentence.", "Only say the end.", "", "A", "A summary tells the most important parts briefly."),
            ("How do we tell fact from opinion in a text?", "Facts can be checked; opinions are beliefs.", "They are the same.", "Only opinions are in stories.", "", "A", "Facts are checkable; opinions are what someone believes."),
            ("What does the evidence in the text support?", "our answer or inference", "nothing", "only the title", "", "A", "We use evidence from the text to support our answers."),
        ],
    }
    questions = questions_by_grade.get(grade_level, questions_by_grade[GRADE_1])
    return (code, name, desc, questions)


def _story_creation_skill(grade_level):
    """Story Creation: Create your own stories for reading practice."""
    code = "STORY"
    name = "Story Creation"
    desc = "Create your own stories for reading practice."
    questions_by_grade = {
        GRADE_PREK: [
            ("What do we need to make a story?", "characters and something that happens", "only numbers", "only colors", "", "A", "Stories have characters and events."),
            ("Who can be in a story?", "people, animals, or made-up characters", "only real people", "only animals", "", "A", "Stories can have people, animals, or made-up characters."),
            ("What comes first in a story?", "the beginning", "the end", "the middle", "", "A", "Every story has a beginning first."),
        ],
        GRADE_K: [
            ("Which word could finish this sentence: 'The cat ___ on the mat.'?", "sat", "apple", "blue", "", "A", "Sat makes sense: The cat sat on the mat."),
            ("If we want to write a story about a dog, what do we need?", "a character (the dog) and something that happens", "only the word dog", "nothing else", "", "A", "A story needs a character and something that happens."),
            ("What makes a good beginning for a story?", "we meet the character or the place", "we say the end first", "we list numbers", "", "A", "A good beginning introduces the character or setting."),
        ],
        GRADE_1: [
            ("Choose the best next sentence: 'Sam had a pet. ___'", "His pet was a fish.", "The end.", "2 + 2 = 4.", "", "A", "His pet was a fish tells more about Sam's pet."),
            ("What is the beginning, middle, and end of a story called?", "the story structure", "the title", "the author", "", "A", "Beginning, middle, and end are the story structure."),
            ("Which sentence could be the start of a story?", "Once there was a little bear.", "The end.", "1, 2, 3.", "", "A", "'Once there was...' is a common story start."),
        ],
        GRADE_2: [
            ("What goes in the middle of a story?", "the main events and the problem", "only the title", "only the end", "", "A", "The middle has the main events and often a problem."),
            ("How do we end a story?", "with a solution or a closing", "with a new character only", "with a question mark only", "", "A", "Stories usually end with a solution or a closing."),
            ("If the character has a problem, what should happen by the end?", "the problem is solved or the character tries", "nothing", "a new problem only", "", "A", "By the end, the problem is often solved or we see the character try."),
        ],
        GRADE_3: [
            ("What is a setting in a story?", "where and when the story takes place", "only the main character", "only the title", "", "A", "Setting is where and when the story happens."),
            ("What makes a character interesting?", "they have feelings, goals, or a problem", "they have no name", "they do nothing", "", "A", "Interesting characters have feelings, goals, or problems."),
            ("Why is the order of events important in a story?", "so the reader can follow what happens", "it doesn't matter", "only the end matters", "", "A", "Order helps the reader follow the story."),
        ],
        GRADE_4: [
            ("What is a plot?", "the events that happen in the story", "only the title", "only the characters' names", "", "A", "Plot is the sequence of events in the story."),
            ("How can we show how a character feels without saying 'he was sad'?", "by what they do or say", "we can't", "only with the title", "", "A", "Actions and dialogue show feelings."),
            ("What is a good way to start a story and hook the reader?", "with action, dialogue, or a question", "with a list of names", "with the end", "", "A", "A strong start grabs the reader's attention."),
        ],
        GRADE_5: [
            ("What are story elements?", "characters, setting, plot, problem, solution", "only the title", "only the author", "", "A", "Story elements include character, setting, plot, problem, solution."),
            ("How do we create a satisfying ending?", "tie up the problem and show what changed", "add a new character", "stop in the middle", "", "A", "A good ending resolves the problem and shows change."),
            ("Why is it important to plan a story before writing?", "so we know the beginning, middle, and end", "it isn't important", "only the middle matters", "", "A", "Planning helps us organize beginning, middle, and end."),
        ],
    }
    questions = questions_by_grade.get(grade_level, questions_by_grade[GRADE_1])
    return (code, name, desc, questions)
