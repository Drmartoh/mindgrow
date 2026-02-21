"""
Comprehensive seed: Pre-K through 5th Grade for all subjects with enough challenges.
Run: python manage.py seed_sample_data
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from curriculum.models import Subject, Curriculum, Skill, Question


# Grade levels: 0=Pre-K, 1=K, 2=1st, 3=2nd, 4=3rd, 5=4th, 6=5th (Curriculum.GRADE_*)
GRADES = [
    (Curriculum.GRADE_PREK, "Pre-K", "Colors, counting, comparing, grouping..."),
    (Curriculum.GRADE_K, "Kindergarten", "Addition, subtraction, measuring, place value..."),
    (Curriculum.GRADE_1, "1st Grade", "Counting, addition, subtraction, time..."),
    (Curriculum.GRADE_2, "2nd Grade", "Addition, subtraction, coins, measurement..."),
    (Curriculum.GRADE_3, "3rd Grade", "Subtraction, multiplication, division, geometry..."),
    (Curriculum.GRADE_4, "4th Grade", "Multiplication, division, factoring, fractions..."),
    (Curriculum.GRADE_5, "5th Grade", "Fractions, mixed numbers, decimals, algebra..."),
]


def add_math_question(skill, order, text, a, b, c, d, correct, expl, operation=None, op_a=None, op_b=None, visual="fruits"):
    opts = {
        "option_a": a, "option_b": b, "option_c": c or "", "option_d": d or "",
        "correct_answer": correct, "explanation": expl,
        "difficulty": Question.Difficulty.EASY,
        "order": order, "is_active": True,
    }
    if operation and op_a is not None and op_b is not None:
        opts["operation"] = operation
        opts["operand_a"] = op_a
        opts["operand_b"] = op_b
        opts["visual_type"] = visual
    Question.objects.update_or_create(skill=skill, text=text, defaults=opts)


def add_question(skill, order, text, a, b, c, d, correct, expl):
    """Generic question (no math visual). c,d can be empty string."""
    Question.objects.update_or_create(
        skill=skill,
        text=text,
        defaults={
            "option_a": a, "option_b": b, "option_c": c or "", "option_d": d or "",
            "correct_answer": correct, "explanation": expl,
            "difficulty": Question.Difficulty.EASY,
            "order": order, "is_active": True,
        },
    )


# Subject definitions: (slug, name, description, icon, order)
SUBJECTS = [
    ("mathematics", "Mathematics", "Number sense, operations, and problem solving.", "⏰", 1),
    ("english", "English", "Phonics, pronunciation, comprehension, and story creation.", "📖", 2),
    ("kiswahili", "Kiswahili", "Kusoma, kuandika na mazungumzo.", "🌍", 3),
    ("science", "Science", "Living things, materials, and the world around us.", "🔬", 4),
    ("social-studies", "Social Studies", "Community, citizenship, and our environment.", "🏘️", 5),
    ("cre", "CRE", "Christian Religious Education – values and Bible stories.", "♥️", 6),
    ("art-and-craft", "Art & Craft", "Colours, shapes, and creative expression.", "🕶️", 7),
    ("environmental", "Environmental Activities", "Hygiene, safety, and caring for our environment.", "🌱", 8),
]


class Command(BaseCommand):
    help = "Create all curriculum subjects with skills and questions."

    @transaction.atomic
    def handle(self, *args, **options):
        created_subjects = {}
        for slug, name, desc, icon, order in SUBJECTS:
            subj, _ = Subject.objects.get_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "description": desc,
                    "icon": icon,
                    "order": order,
                    "is_active": True,
                },
            )
            subj.name = name
            subj.description = desc
            subj.icon = icon
            subj.order = order
            subj.save(update_fields=["name", "description", "icon", "order"])
            created_subjects[slug] = subj
            self.stdout.write("Subject: %s" % name)

        # -------- MATHEMATICS: Pre-K through 5th Grade --------
        math_skill_resources = {
            "addition": [
                {"source": "youtube", "url": "https://www.youtube.com/watch?v=WT_wvvEvkw4", "title": "Addition for kids"},
                {"source": "youtube", "url": "https://www.youtube.com/watch?v=AuXGxnPqMx8", "title": "Adding with pictures"},
            ],
            "subtraction": [{"source": "youtube", "url": "https://www.youtube.com/watch?v=QYB3s8OefE8", "title": "Subtraction for kids"}],
            "multiplication": [{"source": "youtube", "url": "https://www.youtube.com/watch?v=4dRsB3mwQ7s", "title": "Multiplication intro"}],
            "division": [{"source": "youtube", "url": "https://www.youtube.com/watch?v=KGMf314LUc0", "title": "Division for kids"}],
        }
        for grade_level, grade_name, description in GRADES:
            math_curr, _ = Curriculum.objects.get_or_create(
                subject=created_subjects["mathematics"],
                grade_level=grade_level,
                defaults={
                    "name": f"{grade_name} Mathematics",
                    "kind": Curriculum.Kind.CBC,
                    "description": description,
                    "is_active": True,
                },
            )
            math_curr.name = f"{grade_name} Mathematics"
            math_curr.description = description
            math_curr.save(update_fields=["name", "description"])
            order = 0
            # Pre-K: counting and simple add/sub only
            if grade_level == Curriculum.GRADE_PREK:
                for skill_name, code_suffix, desc, q_list in [
                    ("Counting", "COUNT", "Count objects and say how many.", [
                        ("How many? 🍎🍎🍎", "2", "3", "4", "", "B", "There are 3 apples."),
                        ("How many? 🔵🔵", "1", "2", "3", "", "B", "There are 2 circles."),
                        ("How many? ⭐⭐⭐⭐", "3", "4", "5", "", "B", "There are 4 stars."),
                        ("Count: 1, 2, 3, ___", "3", "4", "5", "", "B", "After 3 comes 4."),
                        ("How many in 5?", "4", "5", "6", "", "B", "The number 5 means five."),
                    ] + [("How many? " + "🍎" * n, str(n-1), str(n), str(n+1), "", "B", f"There are {n}.") for n in range(2, 8)]),
                    ("Addition", "ADD", "Add two numbers.", [
                        ("What is 1 + 1?", "1", "2", "3", "", "B", "1 + 1 = 2.", "add", 1, 1, "fruits"),
                        ("What is 2 + 1?", "2", "3", "4", "", "B", "2 + 1 = 3.", "add", 2, 1, "fruits"),
                        ("What is 1 + 2?", "2", "3", "4", "", "B", "1 + 2 = 3.", "add", 1, 2, "fruits"),
                    ] + [("What is %d + %d?" % (a, b), str(r-1), str(r), str(r+1), "", "B", "%d + %d = %d." % (a, b, r), "add", a, b, "fruits") for a, b in [(2,2),(3,1),(1,3),(3,2),(2,3),(4,1),(1,4)] for r in [a+b]]),
                    ("Subtraction", "SUB", "Take away.", [
                        ("What is 2 - 1?", "0", "1", "2", "", "B", "2 take away 1 = 1.", "subtract", 2, 1, "fruits"),
                        ("What is 3 - 1?", "1", "2", "3", "", "B", "3 - 1 = 2.", "subtract", 3, 1, "fruits"),
                        ("What is 4 - 2?", "1", "2", "3", "", "B", "4 - 2 = 2.", "subtract", 4, 2, "fruits"),
                    ] + [("What is %d - %d?" % (a, b), str(r-1), str(r), str(r+1), "", "B", "%d - %d = %d." % (a, b, r), "subtract", a, b, "fruits") for (a, b) in [(5,2),(5,3),(4,1),(3,2),(5,1),(4,3)] for r in [a-b]]),
                ]:
                    order += 1
                    code = "MATH-G%d-%s" % (grade_level, code_suffix)
                    skill, _ = Skill.objects.get_or_create(curriculum=math_curr, code=code, defaults={"name": skill_name, "description": desc, "order": order})
                    skill.name = skill_name
                    skill.description = desc
                    skill.save(update_fields=["name", "description"])
                    for i, q in enumerate(q_list[:25], 1):
                        if len(q) == 11:
                            add_math_question(skill, i, q[0], q[1], q[2], q[3], q[4], q[5], q[6], q[7], q[8], q[9], q[10])
                        else:
                            add_question(skill, i, q[0], q[1], q[2], q[3] if len(q) > 3 else "", q[4] if len(q) > 4 else "", q[5], q[6])
                    self.stdout.write("  %s Math %s: %s (%d q)" % (grade_name, code_suffix, skill_name, skill.questions.count()))
            elif grade_level == Curriculum.GRADE_K:
                # Kindergarten: all 12 topics with enough questions (match image: Counting, Addition, Subtraction, Number sense, Geometry, Coins, Time, Measurement, Comparison, Place value, Colors and patterns, Left & right)
                from .seed_math_kindergarten import get_kindergarten_math_skills
                for idx, (code_suf, skill_name, desc, q_list) in enumerate(get_kindergarten_math_skills(), 1):
                    order = idx
                    code = "MATH-G%d-%s" % (grade_level, code_suf)
                    skill, _ = Skill.objects.get_or_create(curriculum=math_curr, code=code, defaults={"name": skill_name, "description": desc, "order": order})
                    skill.name = skill_name
                    skill.description = desc
                    skill.save(update_fields=["name", "description"])
                    for i, q in enumerate(q_list, 1):
                        if len(q) == 11:
                            add_math_question(skill, i, q[0], q[1], q[2], q[3], q[4], q[5], q[6], q[7], q[8], q[9], q[10])
                        else:
                            add_question(skill, i, q[0], q[1], q[2], q[3] if len(q) > 3 else "", q[4] if len(q) > 4 else "", q[5], q[6])
                    self.stdout.write("  %s Math %s: %s (%d q)" % (grade_name, code_suf, skill_name, skill.questions.count()))
            else:
                # 1st through 5th: Addition, Subtraction, Multiplication, Division
                base_add = [
                    ("What is 3 + 2?", "4", "5", "6", "", "B", "3 and 2 more make 5.", "add", 3, 2, "fruits"),
                    ("What is 1 + 4?", "4", "5", "6", "", "B", "1 + 4 = 5.", "add", 1, 4, "fruits"),
                    ("What is 4 + 3?", "6", "7", "8", "", "B", "4 + 3 = 7.", "add", 4, 3, "shapes"),
                ]
                for a in range(2, 10):
                    for b in range(1, 6):
                        if a + b <= 12:
                            r = a + b
                            base_add.append(("What is %d + %d?" % (a, b), str(r - 1), str(r), str(r + 1), "", "B", "%d + %d = %d." % (a, b, r), "add", a, b, "fruits"))
                base_add = base_add[:25]
                base_sub = [
                    ("What is 5 - 2?", "2", "3", "4", "", "B", "5 take away 2 = 3.", "subtract", 5, 2, "fruits"),
                    ("What is 7 - 3?", "3", "4", "5", "", "B", "7 - 3 = 4.", "subtract", 7, 3, "bananas"),
                    ("What is 10 - 4?", "5", "6", "7", "", "B", "10 - 4 = 6.", "subtract", 10, 4, "dots"),
                ]
                for a in range(5, 13):
                    for b in range(1, a):
                        r = a - b
                        base_sub.append(("What is %d - %d?" % (a, b), str(r - 1), str(r), str(r + 1), "", "B", "%d - %d = %d." % (a, b, r), "subtract", a, b, "dots"))
                base_sub = base_sub[:25]
                base_mul = [
                    ("What is 2 × 3?", "5", "6", "7", "", "B", "2 groups of 3 = 6.", "multiply", 2, 3, "fruits"),
                    ("What is 3 × 2?", "5", "6", "7", "", "B", "3 × 2 = 6.", "multiply", 3, 2, "bananas"),
                ]
                for a in range(2, 6):
                    for b in range(2, 6):
                        r = a * b
                        base_mul.append(("What is %d × %d?" % (a, b), str(r - 1), str(r), str(r + 1), "", "B", "%d × %d = %d." % (a, b, r), "multiply", a, b, "fruits"))
                base_mul = base_mul[:22]
                base_div = [
                    ("What is 6 ÷ 2?", "2", "3", "4", "", "B", "6 shared into 2 groups = 3 each.", "divide", 6, 2, "fruits"),
                    ("What is 4 ÷ 2?", "1", "2", "3", "", "B", "4 ÷ 2 = 2.", "divide", 4, 2, "dots"),
                ]
                for a in (2, 3, 4):
                    for b in range(2, 6):
                        base_div.append(("What is %d ÷ %d?" % (a * b, a), str(b - 1), str(b), str(b + 1), "", "B", "%d ÷ %d = %d." % (a * b, a, b), "divide", a * b, a, "fruits"))
                base_div = base_div[:22]
                for idx, (code_suf, skill_name, desc, questions, res_key) in enumerate([
                    ("ADD", "Addition", "Add numbers.", base_add, "addition"),
                    ("SUB", "Subtraction", "Take away and find what is left.", base_sub, "subtraction"),
                    ("MUL", "Multiplication", "Groups of the same amount.", base_mul, "multiplication"),
                    ("DIV", "Division", "Share equally into groups.", base_div, "division"),
                ], 1):
                    order += 1
                    code = "MATH-G%d-%s" % (grade_level, code_suf)
                    skill, _ = Skill.objects.get_or_create(curriculum=math_curr, code=code, defaults={"name": skill_name, "description": desc, "order": order, "learning_resources": math_skill_resources.get(res_key, [])})
                    skill.name = skill_name
                    skill.description = desc
                    if not skill.learning_resources:
                        skill.learning_resources = math_skill_resources.get(res_key, [])
                    skill.save(update_fields=["name", "description", "learning_resources"])
                    for i, q in enumerate(questions, 1):
                        if len(q) == 11:
                            add_math_question(skill, i, q[0], q[1], q[2], q[3], q[4], q[5], q[6], q[7], q[8], q[9], q[10])
                        else:
                            add_question(skill, i, q[0], q[1], q[2], q[3] if len(q) > 3 else "", q[4] if len(q) > 4 else "", q[5], q[6])
                    self.stdout.write("  %s Math: %s (%d q)" % (grade_name, skill_name, skill.questions.count()))

        # -------- ENGLISH: Phonics, Pronunciation, Comprehension, Story Creation (Pre-K through 5th) --------
        from .seed_english import get_english_skills_for_grade
        for grade_level, grade_name, description in GRADES:
            eng_curr, _ = Curriculum.objects.get_or_create(
                subject=created_subjects["english"],
                grade_level=grade_level,
                defaults={
                    "name": f"{grade_name} English",
                    "kind": Curriculum.Kind.CBC,
                    "description": "Phonics, pronunciation, comprehension, and story creation.",
                    "is_active": True,
                },
            )
            eng_curr.name = f"{grade_name} English"
            eng_curr.description = "Phonics, pronunciation, comprehension, and story creation."
            eng_curr.save(update_fields=["name", "description"])
            # Remove old English skills so only the 4 new ones (Phonics, Pronunciation, Comprehension, Story Creation) show
            Skill.objects.filter(curriculum=eng_curr).delete()
            for idx, (code_suf, skill_name, skill_description, questions) in enumerate(
                get_english_skills_for_grade(grade_level), 1
            ):
                code = "ENG-G%d-%s" % (grade_level, code_suf)
                skill, _ = Skill.objects.get_or_create(
                    curriculum=eng_curr,
                    code=code,
                    defaults={"name": skill_name, "description": skill_description, "order": idx},
                )
                skill.name = skill_name
                skill.description = skill_description
                skill.order = idx
                skill.save(update_fields=["name", "description", "order"])
                for i, (text, a, b, c, d, correct, expl) in enumerate(questions, 1):
                    add_question(skill, i, text, a, b, c, d, correct, expl)
                self.stdout.write("  %s English: %s (%d q)" % (grade_name, skill_name, len(questions)))

        # -------- KISWAHILI: Pre-K through 5th --------
        for grade_level, grade_name, _ in GRADES:
            kisw_curr, _ = Curriculum.objects.get_or_create(
                subject=created_subjects["kiswahili"],
                grade_level=grade_level,
                defaults={"name": f"{grade_name} Kiswahili", "kind": Curriculum.Kind.CBC, "description": "Kusoma na kuandika Kiswahili", "is_active": True},
            )
            kisw_curr.name = f"{grade_name} Kiswahili"
            kisw_curr.save(update_fields=["name"])
            for idx, (code_suf, skill_name, questions) in enumerate([
                ("VOCAB", "Maneno (Vocabulary)", [
                    ("'Jina' inamaanisha nini kwa Kiingereza?", "name", "water", "house", "", "A", "Jina = name."),
                    ("Which number is 'moja' in English?", "one", "two", "three", "", "A", "Moja = one."),
                    ("'Nyumba' in English is ___?", "school", "house", "tree", "", "B", "Nyumba = house."),
                    ("What is 'maji' in English?", "fire", "water", "food", "", "B", "Maji = water."),
                ]),
                ("GREET", "Salamu (Greetings)", [
                    ("What does 'Habari yako?' mean?", "How are you?", "Goodbye", "Thank you", "", "A", "Habari yako? = How are you?"),
                    ("Which response is for 'Habari?'", "Nzuri", "Kwaheri", "Karibu", "", "A", "Nzuri = Fine/good."),
                ]),
            ], 1):
                code = "KISW-G%d-%s" % (grade_level, code_suf)
                skill, _ = Skill.objects.get_or_create(curriculum=kisw_curr, code=code, defaults={"name": skill_name, "order": idx})
                skill.name = skill_name
                skill.save(update_fields=["name"])
                for i, (text, a, b, c, d, correct, expl) in enumerate(questions, 1):
                    add_question(skill, i, text, a, b, c, d, correct, expl)
            self.stdout.write("  %s Kiswahili" % grade_name)

        # -------- SCIENCE: Pre-K through 5th --------
        for grade_level, grade_name, _ in GRADES:
            sci_curr, _ = Curriculum.objects.get_or_create(
                subject=created_subjects["science"],
                grade_level=grade_level,
                defaults={"name": f"{grade_name} Science", "kind": Curriculum.Kind.CBC, "description": "Living things, materials, and environment", "is_active": True},
            )
            sci_curr.name = f"{grade_name} Science"
            sci_curr.save(update_fields=["name"])
            for idx, (code_suf, skill_name, questions) in enumerate([
                ("LIVING", "Living and non-living", [
                    ("Which one is a living thing?", "stone", "tree", "chair", "", "B", "A tree is living – it grows and needs water."),
                    ("Which one is NOT a living thing?", "dog", "car", "plant", "", "B", "A car does not grow or eat – it is non-living."),
                    ("What do living things need to stay alive?", "water", "sand", "plastic", "", "A", "Living things need water and food."),
                ]),
                ("PLANTS", "Plants", [
                    ("What do plants need to grow?", "water and light", "only sand", "only stones", "", "A", "Plants need water, light, and soil to grow."),
                    ("Which part of a plant is usually under the soil?", "leaf", "root", "flower", "", "B", "Roots grow under the soil."),
                    ("What do we get from plants?", "metal", "fruits and vegetables", "plastic", "", "B", "We get food like fruits and vegetables from plants."),
                ]),
                ("ANIMALS", "Animals", [
                    ("Where do fish live?", "in water", "in the sky", "underground", "", "A", "Fish live in water."),
                    ("Which animal has wings and can fly?", "cat", "bird", "fish", "", "B", "Birds have wings and fly."),
                    ("What do animals need to live?", "food and water", "only air", "only light", "", "A", "Animals need food and water like us."),
                ]),
                ("MATERIALS", "Materials", [
                    ("Which material is hard and we use to build?", "water", "wood", "air", "", "B", "Wood is hard and used for building."),
                    ("What do we use to drink?", "a cup", "a book", "a shoe", "", "A", "We use a cup or bottle to drink."),
                ]),
            ], 1):
                code = "SCI-G%d-%s" % (grade_level, code_suf)
                skill, _ = Skill.objects.get_or_create(curriculum=sci_curr, code=code, defaults={"name": skill_name, "order": idx})
                skill.name = skill_name
                skill.save(update_fields=["name"])
                for i, (text, a, b, c, d, correct, expl) in enumerate(questions, 1):
                    add_question(skill, i, text, a, b, c, d, correct, expl)
            self.stdout.write("  %s Science" % grade_name)

        # -------- SOCIAL STUDIES: Pre-K through 5th --------
        for grade_level, grade_name, _ in GRADES:
            ss_curr, _ = Curriculum.objects.get_or_create(
                subject=created_subjects["social-studies"],
                grade_level=grade_level,
                defaults={"name": f"{grade_name} Social Studies", "kind": Curriculum.Kind.CBC, "description": "Community, family, and citizenship", "is_active": True},
            )
            ss_curr.name = f"{grade_name} Social Studies"
            ss_curr.save(update_fields=["name"])
            for idx, (code_suf, skill_name, questions) in enumerate([
                ("FAMILY", "Family", [
                ("Who are the people we live with at home?", "neighbours", "family", "strangers", "", "B", "Family are the people we live with."),
                ("What do families do together?", "eat and play", "only sleep", "nothing", "", "A", "Families eat, play, and help each other."),
            ]),
                ("COMMUNITY", "Community", [
                    ("Where do we go to learn?", "hospital", "school", "market", "", "B", "We go to school to learn."),
                    ("Who helps us when we are sick?", "teacher", "doctor", "driver", "", "B", "Doctors and nurses help when we are sick."),
                    ("What is a community?", "one person", "a group of people living together", "only animals", "", "B", "A community is people living and working together."),
                ]),
                ("CITIZEN", "Good citizenship", [
                    ("What should we do with litter?", "throw on the ground", "put in a bin", "leave everywhere", "", "B", "We put litter in the bin to keep our place clean."),
                    ("How do we show respect?", "being kind and listening", "shouting only", "not sharing", "", "A", "We show respect by being kind and listening."),
                ]),
            ], 1):
                code = "SS-G%d-%s" % (grade_level, code_suf)
                skill, _ = Skill.objects.get_or_create(curriculum=ss_curr, code=code, defaults={"name": skill_name, "order": idx})
                skill.name = skill_name
                skill.save(update_fields=["name"])
                for i, (text, a, b, c, d, correct, expl) in enumerate(questions, 1):
                    add_question(skill, i, text, a, b, c, d, correct, expl)
            self.stdout.write("  %s Social Studies" % grade_name)

        # -------- CRE: Pre-K through 5th --------
        for grade_level, grade_name, _ in GRADES:
            cre_curr, _ = Curriculum.objects.get_or_create(
                subject=created_subjects["cre"],
                grade_level=grade_level,
                defaults={"name": f"{grade_name} CRE", "kind": Curriculum.Kind.CBC, "description": "Christian values and Bible stories", "is_active": True},
            )
            cre_curr.name = f"{grade_name} CRE"
            cre_curr.save(update_fields=["name"])
            for idx, (code_suf, skill_name, questions) in enumerate([
                ("VALUES", "Good values", [
                ("What should we do when we have two sweets and a friend has none?", "eat both", "share one", "throw one", "", "B", "Sharing is a good value."),
                ("How should we treat others?", "with kindness", "with meanness", "with anger", "", "A", "We should treat others with kindness."),
                ("What did Jesus teach us to do?", "to love one another", "to fight", "to be selfish", "", "A", "Jesus taught us to love one another."),
            ]),
                ("STORIES", "Bible stories", [
                    ("Who built the ark?", "Moses", "Noah", "David", "", "B", "Noah built the ark."),
                    ("Who was born in a manger?", "Moses", "Noah", "Jesus", "", "C", "Jesus was born in a manger in Bethlehem."),
                ]),
            ], 1):
                code = "CRE-G%d-%s" % (grade_level, code_suf)
                skill, _ = Skill.objects.get_or_create(curriculum=cre_curr, code=code, defaults={"name": skill_name, "order": idx})
                skill.name = skill_name
                skill.save(update_fields=["name"])
                for i, (text, a, b, c, d, correct, expl) in enumerate(questions, 1):
                    add_question(skill, i, text, a, b, c, d, correct, expl)
            self.stdout.write("  %s CRE" % grade_name)

        # -------- ART & CRAFT: Pre-K through 5th --------
        for grade_level, grade_name, _ in GRADES:
            art_curr, _ = Curriculum.objects.get_or_create(
                subject=created_subjects["art-and-craft"],
                grade_level=grade_level,
                defaults={"name": f"{grade_name} Art & Craft", "kind": Curriculum.Kind.CBC, "description": "Colours, shapes, and creativity", "is_active": True},
            )
            art_curr.name = f"{grade_name} Art & Craft"
            art_curr.save(update_fields=["name"])
            for idx, (code_suf, skill_name, questions) in enumerate([
                ("COLOURS", "Colours", [
                ("What colour is the sky on a clear day?", "green", "blue", "red", "", "B", "The sky is blue on a clear day."),
                ("What do we get when we mix red and yellow?", "blue", "orange", "green", "", "B", "Red + yellow = orange."),
                ("Which is a primary colour?", "orange", "red", "brown", "", "B", "Red is a primary colour (with blue and yellow)."),
            ]),
                ("SHAPES", "Shapes", [
                    ("How many sides does a triangle have?", "two", "three", "four", "", "B", "A triangle has 3 sides."),
                    ("Which shape is round with no corners?", "square", "circle", "triangle", "", "B", "A circle is round with no corners."),
                ]),
            ], 1):
                code = "ART-G%d-%s" % (grade_level, code_suf)
                skill, _ = Skill.objects.get_or_create(curriculum=art_curr, code=code, defaults={"name": skill_name, "order": idx})
                skill.name = skill_name
                skill.save(update_fields=["name"])
                for i, (text, a, b, c, d, correct, expl) in enumerate(questions, 1):
                    add_question(skill, i, text, a, b, c, d, correct, expl)
            self.stdout.write("  %s Art & Craft" % grade_name)

        # -------- ENVIRONMENTAL ACTIVITIES: Pre-K through 5th --------
        for grade_level, grade_name, _ in GRADES:
            env_curr, _ = Curriculum.objects.get_or_create(
                subject=created_subjects["environmental"],
                grade_level=grade_level,
                defaults={"name": f"{grade_name} Environmental Activities", "kind": Curriculum.Kind.CBC, "description": "Hygiene, safety, and caring for the environment", "is_active": True},
            )
            env_curr.name = f"{grade_name} Environmental Activities"
            env_curr.save(update_fields=["name"])
            for idx, (code_suf, skill_name, questions) in enumerate([
                ("HYGIENE", "Hygiene", [
                ("When should we wash our hands?", "before eating", "never", "only at night", "", "A", "We should wash hands before eating and after toilet."),
                ("What do we use to brush our teeth?", "a spoon", "a toothbrush", "a book", "", "B", "We use a toothbrush and toothpaste."),
            ]),
                ("SAFETY", "Safety", [
                    ("What should we do before crossing the road?", "run", "look both ways", "close eyes", "", "B", "We look left and right before crossing."),
                    ("Who should we go with when going out?", "strangers", "a trusted adult", "alone", "", "B", "We stay with a trusted adult for safety."),
                ]),
                ("CARE", "Caring for the environment", [
                    ("Where should we put rubbish?", "on the ground", "in a bin", "in the river", "", "B", "We put rubbish in the bin to keep our environment clean."),
                    ("Why do we plant trees?", "to cut them only", "for shade and clean air", "to throw under them", "", "B", "Trees give us shade and help clean the air."),
                ]),
            ], 1):
                code = "ENV-G%d-%s" % (grade_level, code_suf)
                skill, _ = Skill.objects.get_or_create(curriculum=env_curr, code=code, defaults={"name": skill_name, "order": idx})
                skill.name = skill_name
                skill.save(update_fields=["name"])
                for i, (text, a, b, c, d, correct, expl) in enumerate(questions, 1):
                    add_question(skill, i, text, a, b, c, d, correct, expl)
            self.stdout.write("  %s Environmental" % grade_name)

        self.stdout.write(self.style.SUCCESS(
            "Seed complete. Pre-K through 5th Grade for all subjects with enough challenges."
        ))
