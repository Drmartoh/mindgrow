"""
Curriculum models: Subject, Curriculum (CBC/Elementary), Skills, Questions, Progress, Attempts.
"""
from django.db import models
from django.conf import settings


class Subject(models.Model):
    """Subject area students choose (e.g. Mathematics, English)."""

    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, max_length=50)
    description = models.TextField(blank=True)
    icon = models.CharField(
        max_length=10,
        blank=True,
        default="📚",
        help_text="Emoji or icon code for the subject.",
    )
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class Curriculum(models.Model):
    """Curriculum under a subject (e.g. Grade 1 Math, CBC). Grade levels 0-6 = Pre-K through 5th."""

    # Grade levels: 0=Pre-K, 1=Kindergarten, 2=1st, 3=2nd, 4=3rd, 5=4th, 6=5th
    GRADE_PREK = 0
    GRADE_K = 1
    GRADE_1 = 2
    GRADE_2 = 3
    GRADE_3 = 4
    GRADE_4 = 5
    GRADE_5 = 6
    GRADE_LEVEL_CHOICES = [
        (GRADE_PREK, "Pre-K"),
        (GRADE_K, "Kindergarten"),
        (GRADE_1, "1st Grade"),
        (GRADE_2, "2nd Grade"),
        (GRADE_3, "3rd Grade"),
        (GRADE_4, "4th Grade"),
        (GRADE_5, "5th Grade"),
    ]

    class Kind(models.TextChoices):
        CBC = "cbc", "CBC (Competency-Based Curriculum)"
        ELEMENTARY = "elementary", "Elementary"

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="curricula",
        null=True,
        blank=True,
        help_text="Subject this curriculum belongs to.",
    )
    name = models.CharField(max_length=100)
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.CBC)
    description = models.TextField(blank=True)
    grade_level = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text="0=Pre-K, 1=K, 2=1st, 3=2nd, 4=3rd, 5=4th, 6=5th.",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["subject", "grade_level", "name"]

    def __str__(self):
        return f"{self.name} ({self.get_kind_display()})"

    def get_grade_display_short(self):
        """Return display name for grade (Pre-K, Kindergarten, 1st Grade, ...)."""
        if self.grade_level is None:
            return self.name
        for value, label in self.GRADE_LEVEL_CHOICES:
            if value == self.grade_level:
                return label
        return f"Grade {self.grade_level}"


class Skill(models.Model):
    """Skill within a curriculum (e.g. Addition, Reading Comprehension)."""

    curriculum = models.ForeignKey(
        Curriculum,
        on_delete=models.CASCADE,
        related_name="skills",
    )
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=50, blank=True, help_text="e.g. MATH-G1-ADD")
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    # Optional learning resources: videos/animations from multiple sources (YouTube, Vimeo, etc.)
    learning_resources = models.JSONField(
        default=list,
        blank=True,
        help_text='List of {"source": "youtube"|"vimeo"|"url", "url": "...", "title": "..."}',
    )
    # Pre-generated TTS (ElevenLabs): relative path under media, e.g. audio/skills/skill_<id>_intro.mp3
    audio_intro_path = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["curriculum", "order", "name"]

    def __str__(self):
        return f"{self.name} ({self.curriculum.name})"

    def get_audio_intro_url(self):
        """Return full URL for lesson intro audio, or empty string if none."""
        if not self.audio_intro_path:
            return ""
        from django.conf import settings
        return (settings.MEDIA_URL + self.audio_intro_path).replace("//", "/")

    def _get_default_learning_resources(self):
        """Return default video links for common topics when none are set (so videos always show)."""
        defaults = {
            "addition": [
                {"source": "youtube", "url": "https://www.youtube.com/watch?v=WT_wvvEvkw4", "title": "Addition for kids"},
                {"source": "youtube", "url": "https://www.youtube.com/watch?v=AuXGxnPqMx8", "title": "Adding with pictures"},
            ],
            "subtraction": [
                {"source": "youtube", "url": "https://www.youtube.com/watch?v=QYB3s8OefE8", "title": "Subtraction for kids"},
            ],
            "multiplication": [
                {"source": "youtube", "url": "https://www.youtube.com/watch?v=4dRsB3mwQ7s", "title": "Multiplication intro"},
            ],
            "division": [
                {"source": "youtube", "url": "https://www.youtube.com/watch?v=KGMf314LUc0", "title": "Division for kids"},
            ],
        }
        key = (self.name or "").strip().lower()
        return defaults.get(key, [])

    def get_learning_resources_with_embeds(self):
        """Return learning_resources with embed_url added for YouTube/Vimeo for use in iframes. Uses defaults when empty."""
        import re
        resources = self.learning_resources if self.learning_resources else self._get_default_learning_resources()
        result = []
        for r in resources or []:
            if not isinstance(r, dict):
                continue
            url = (r.get("url") or "").strip()
            source = (r.get("source") or "").lower()
            title = r.get("title") or "Watch"
            embed_url = None
            if source == "youtube" or "youtube.com" in url or "youtu.be" in url:
                m = re.search(
                    r"(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/)([a-zA-Z0-9_-]{11})",
                    url,
                )
                if m:
                    embed_url = "https://www.youtube.com/embed/" + m.group(1)
            elif source == "vimeo" or "vimeo.com" in url:
                m = re.search(r"vimeo\.com/(?:video/)?(\d+)", url)
                if m:
                    embed_url = "https://player.vimeo.com/video/" + m.group(1)
            result.append({"title": title, "url": url, "embed_url": embed_url, "source": source or "url"})
        return result


class Question(models.Model):
    """A single question tied to a skill."""

    class Difficulty(models.TextChoices):
        EASY = "easy", "Easy"
        MEDIUM = "medium", "Medium"
        HARD = "hard", "Hard"

    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name="questions",
    )
    text = models.TextField(help_text="Question text or prompt")
    option_a = models.CharField(max_length=500)
    option_b = models.CharField(max_length=500)
    option_c = models.CharField(max_length=500, blank=True)
    option_d = models.CharField(max_length=500, blank=True)
    correct_answer = models.CharField(
        max_length=1,
        choices=[("A", "A"), ("B", "B"), ("C", "C"), ("D", "D")],
    )
    difficulty = models.CharField(
        max_length=10,
        choices=Difficulty.choices,
        default=Difficulty.MEDIUM,
    )
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    explanation = models.TextField(
        blank=True,
        help_text="Shown when student gets the question wrong (AdaptedMind-style help).",
    )
    # Visual solution (icons: fruits, shapes, etc.)
    class Operation(models.TextChoices):
        ADD = "add", "Addition"
        SUBTRACT = "subtract", "Subtraction"
        MULTIPLY = "multiply", "Multiplication"
        DIVIDE = "divide", "Division"
    class VisualType(models.TextChoices):
        NONE = "", "None"
        FRUITS = "fruits", "Fruits (apples)"
        BANANAS = "bananas", "Bananas"
        BIRDS = "birds", "Birds"
        ANIMALS = "animals", "Animals"
        STARS = "stars", "Stars"
        HEARTS = "hearts", "Hearts"
        SHAPES = "shapes", "Shapes"
        DOTS = "dots", "Dots"
        FOOTBALL = "football", "Football"
        BASKETBALL = "basketball", "Basketball"
        SOCCER = "soccer", "Soccer ball"
        BASEBALL = "baseball", "Baseball"
        SOFTBALL = "softball", "Softball"
        VOLLEYBALL = "volleyball", "Volleyball"
        RUGBY = "rugby", "Rugby"
        POOL = "pool", "Pool ball"
        BIKE = "bike", "Bike"
        CAR = "car", "Car"
        ROCKET = "rocket", "Rocket"
        GIFT = "gift", "Gift"
        HOTDOG = "hotdog", "Hot dog"
        FRIES = "fries", "Fries"
        BURGER = "burger", "Burger"
        PIZZA = "pizza", "Pizza"
        PEACH = "peach", "Peach"
        PEAR = "pear", "Pear"
        AVOCADO = "avocado", "Avocado"
        OLIVE = "olive", "Olive"
        CLOCK = "clock", "Clock"
    operation = models.CharField(
        max_length=20,
        choices=Operation.choices,
        blank=True,
        help_text="For visual solution: add, subtract, multiply, divide.",
    )
    operand_a = models.PositiveSmallIntegerField(null=True, blank=True)
    operand_b = models.PositiveSmallIntegerField(null=True, blank=True)
    visual_type = models.CharField(
        max_length=20,
        choices=VisualType.choices,
        default=VisualType.NONE,
        blank=True,
        help_text="Leave blank to use a random icon (footballs, bikes, etc.) per question.",
    )
    # Pre-generated TTS (ElevenLabs): relative paths under media
    audio_question_path = models.CharField(max_length=255, blank=True)
    audio_explanation_path = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["skill", "order", "id"]

    def __str__(self):
        return f"{self.skill.name}: {self.text[:50]}..."

    def get_audio_question_url(self):
        """Full URL for question read-aloud, or empty string."""
        if not self.audio_question_path:
            return ""
        from django.conf import settings
        return (settings.MEDIA_URL + self.audio_question_path).replace("//", "/")

    def get_audio_explanation_url(self):
        """Full URL for explanation/solution audio, or empty string."""
        if not self.audio_explanation_path:
            return ""
        from django.conf import settings
        return (settings.MEDIA_URL + self.audio_explanation_path).replace("//", "/")

    def get_verbal_question_text(self):
        """
        Natural question text for TTS: avoids repeating "Red apple, red apple, red apple".
        For visual math: returns e.g. "How many apples are there?". For repeated phrases
        in question.text, collapses to "How many X are there?". Used for question
        read-aloud and full guide so the voice says one clear sentence.
        """
        import re
        raw = (self.text or "").strip()
        # If this question has a visual (operands + icon), say a single natural "how many" sentence.
        thing = self._get_thing_name()
        icon = self.get_visual_icon()
        a, b = self.operand_a, self.operand_b
        op = self._normalized_operation()
        if icon and a is not None and b is not None and op:
            return f"How many {thing} are there?"
        # Strip emojis and other symbols that TTS reads awkwardly (e.g. 🍎🍎🍎 → nothing).
        emoji_pattern = re.compile(
            "["
            "\U0001F300-\U0001F9FF"  # misc symbols & pictographs, emoji
            "\U00002702-\U000027B0"
            "\U0001F600-\U0001F64F"
            "\U0001F680-\U0001F6FF"
            "\U0001F1E0-\U0001F1FF"
            "]+",
            flags=re.UNICODE,
        )
        cleaned = emoji_pattern.sub("", raw).strip()
        # Collapse repeated phrase: "red apple, red apple, red apple" → "How many red apples are there?"
        comma_parts = [p.strip() for p in re.split(r"[,،、]", cleaned) if p.strip()]
        if len(comma_parts) >= 2:
            first = comma_parts[0].lower()
            if all(p.lower() == first for p in comma_parts):
                n = len(comma_parts)
                word = comma_parts[0] if comma_parts else "items"
                plural = word + "s" if n != 1 and not word.endswith("s") else word
                return f"How many {plural} are there?"
        # Same for space-separated repeated words: "apple apple apple" → "How many apples are there?"
        space_parts = [p.strip() for p in cleaned.split() if p.strip()]
        if len(space_parts) >= 2:
            first = space_parts[0].lower()
            if all(p.lower() == first for p in space_parts):
                n = len(space_parts)
                word = space_parts[0] if space_parts else "items"
                plural = word + "s" if n != 1 and not word.endswith("s") else word
                return f"How many {plural} are there?"
        if cleaned:
            return cleaned
        return raw or ""

    # Random object icons for variety (sports, food, fruit, objects)
    RANDOM_ICONS = [
        "🍎", "🍌", "🐦", "⭐", "♥️", "⚽", "🏀", "⚾", "🥎", "🏐", "🏈", "🏉", "🎱",
        "🚴", "🚗", "🚀", "🎁", "🎈", "🎾", "🛴",
        "🌭", "🍟", "🍔", "🍕", "⏱️", "⏰", "🍑", "🍐", "🥑", "🫒",
    ]
    RANDOM_ICON_NAMES = [
        "apples", "bananas", "birds", "stars", "hearts", "soccer balls", "basketballs", "baseballs", "softballs", "volleyballs", "footballs", "rugby balls", "pool balls",
        "bikes", "cars", "rockets", "gifts", "balloons", "tennis balls", "scooters",
        "hot dogs", "fries", "burgers", "pizzas", "timers", "clocks", "peaches", "pears", "avocados", "olives",
    ]

    def get_visual_icon(self):
        """Return single emoji: from visual_type or a random object icon by question id."""
        icons = {
            "fruits": "🍎", "bananas": "🍌", "birds": "🐦", "animals": "🐱", "stars": "⭐",
            "hearts": "♥️", "shapes": "🔺", "dots": "●",
            "football": "🏈", "basketball": "🏀", "soccer": "⚽", "baseball": "⚾", "softball": "🥎",
            "volleyball": "🏐", "rugby": "🏉", "pool": "🎱",
            "bike": "🚴", "car": "🚗", "rocket": "🚀", "gift": "🎁",
            "hotdog": "🌭", "fries": "🍟", "burger": "🍔", "pizza": "🍕",
            "peach": "🍑", "pear": "🍐", "avocado": "🥑", "olive": "🫒", "clock": "⏰",
        }
        vt = (self.visual_type or "").strip().lower()
        if vt in icons:
            return icons[vt]
        if self.operand_a is not None and self.operand_b is not None:
            idx = (self.id or 0) % len(self.RANDOM_ICONS)
            return self.RANDOM_ICONS[idx]
        return ""

    def _get_thing_name(self):
        """Name of the thing for steps (e.g. footballs, bikes)."""
        vt = (self.visual_type or "").strip().lower()
        thing_map = {
            "fruits": "apples", "bananas": "bananas", "birds": "birds", "animals": "pets",
            "stars": "stars", "hearts": "hearts", "shapes": "shapes", "dots": "dots",
            "football": "footballs", "basketball": "basketballs", "soccer": "soccer balls",
            "baseball": "baseballs", "softball": "softballs", "volleyball": "volleyballs", "rugby": "rugby balls", "pool": "pool balls",
            "bike": "bikes", "car": "cars", "rocket": "rockets", "gift": "gifts",
            "hotdog": "hot dogs", "fries": "fries", "burger": "burgers", "pizza": "pizzas",
            "peach": "peaches", "pear": "pears", "avocado": "avocados", "olive": "olives", "clock": "clocks",
        }
        if vt in thing_map:
            return thing_map[vt]
        if self.operand_a is not None and self.operand_b is not None and (self.id is not None or self.pk):
            idx = (self.pk or self.id or 0) % len(self.RANDOM_ICON_NAMES)
            return self.RANDOM_ICON_NAMES[idx]
        return "items"

    def _normalized_operation(self):
        """Return one of add/subtract/multiply/divide for solution steps and visual result."""
        raw = (self.operation or "").strip().lower()
        if not raw:
            return None
        if raw in (self.Operation.ADD, "addition"):
            return self.Operation.ADD
        if raw in (self.Operation.SUBTRACT, "subtraction"):
            return self.Operation.SUBTRACT
        if raw in (self.Operation.MULTIPLY, "multiplication"):
            return self.Operation.MULTIPLY
        if raw in (self.Operation.DIVIDE, "division"):
            return self.Operation.DIVIDE
        return raw if raw in (self.Operation.ADD, self.Operation.SUBTRACT, self.Operation.MULTIPLY, self.Operation.DIVIDE) else None

    def get_visual_result(self):
        """Numeric result for the operation (for display)."""
        a, b = self.operand_a, self.operand_b
        if a is None or b is None:
            return None
        op = self._normalized_operation()
        if op == self.Operation.ADD:
            return a + b
        if op == self.Operation.SUBTRACT:
            return max(0, a - b)
        if op == self.Operation.MULTIPLY:
            return a * b
        if op == self.Operation.DIVIDE:
            return a // b if b else None
        return None

    def get_visual_parts(self, show_result=True):
        """
        Return list of parts for visual solution: each is dict with
        type ('operand'|'operator'|'result'), number, icon_str (repeated icon), label.
        """
        icon = self.get_visual_icon()
        a, b = self.operand_a, self.operand_b
        op = self._normalized_operation()
        if not icon or a is None or b is None or not op:
            return []
        result = self.get_visual_result()
        parts = []
        if op == self.Operation.ADD:
            total = (a + b) if result is not None else 0
            parts = [{
                "type": "grouped_add",
                "group_a_str": icon * a,
                "group_b_str": icon * b,
                "a": a,
                "b": b,
                "result": result,
                "show_result": show_result,
                "result_str": icon * total if show_result and total else "",
                "label": f"Group 1: {a} + Group 2: {b}",
            }]
        elif op == self.Operation.SUBTRACT:
            # Remaining dots after take-away (so "=" shows what's left)
            left_count = result if (show_result and result is not None) else 0
            parts = [{
                "type": "grouped_sub",
                "start_str": icon * a,
                "take_str": icon * b,
                "a": a,
                "b": b,
                "result": result,
                "show_result": show_result,
                "result_str": icon * left_count if left_count else "",
                "label": f"We have {a}, we take away {b}",
            }]
        elif op == self.Operation.MULTIPLY:
            # Show multiplication as grouping: e.g. 4 groups of 3 — each group in a box with number badge, + between
            group_str = icon * b  # one group of b icons
            rows = [group_str for _ in range(a)]  # a groups
            repeated_add = " + ".join([str(b) for _ in range(a)])  # "3 + 3 + 3 + 3"
            total = result if (show_result and result is not None) else 0
            parts = [
                {
                    "type": "grouped_mul",
                    "num_groups": a,
                    "group_size": b,
                    "icon": icon,
                    "result": result,
                    "show_result": show_result,
                    "result_str": icon * total if total else "",
                    "label": f"{a} groups of {b}",
                    "rows": rows,
                    "repeated_add_str": repeated_add,  # e.g. "3 + 3 + 3 + 3"
                }
            ]
        elif op == self.Operation.DIVIDE and result and b and show_result:
            # Division as grouping (only when showing result): a ÷ b = split a into b groups of (result) each
            group_size = result
            num_groups = b
            group_str = icon * group_size
            rows = [group_str for _ in range(num_groups)]
            # result_group_str = one group's icons (what each group looks like after sharing)
            result_group_str = icon * group_size
            parts = [
                {
                    "type": "grouped_div",
                    "total": a,
                    "num_groups": num_groups,
                    "group_size": group_size,
                    "icon": icon,
                    "result": result,
                    "show_result": True,
                    "result_str": result_group_str,
                    "rows": rows,
                    "label": f"{a} shared into {num_groups} groups = {group_size} in each",
                }
            ]
        elif op == self.Operation.DIVIDE:
            parts = [
                {"type": "operand", "number": a, "icon_str": icon * a, "label": str(a)},
                {"type": "operator", "label": "÷"},
                {"type": "operand", "number": b, "icon_str": icon * b, "label": str(b)},
                {"type": "operator", "label": "="},
                {"type": "result", "number": result, "icon_str": icon * result if result else "", "label": str(result) if result is not None else "?"},
            ]
        if not show_result:
            for p in parts:
                if p.get("type") == "result":
                    p["icon_str"] = "?"
                    p["label"] = "?"
                    p["number"] = None
                    break
                if p.get("type") in ("grouped_add", "grouped_sub") and "result" in p:
                    p["show_result"] = False
        return parts

    def get_visual_parts_question(self):
        """Visual for the question (result hidden as ?)."""
        return self.get_visual_parts(show_result=False)

    def get_solution_steps_before_answer(self):
        """Steps explaining how to get the answer, with final result hidden (for showing before the student answers)."""
        return self.get_solution_steps(hide_result=True)

    def get_solution_steps(self, hide_result=False):
        """
        Return a list of step strings explaining how to arrive at the answer.
        If hide_result=True, final answer is shown as "?" (for before the student answers).
        """
        steps = []
        a, b = self.operand_a, self.operand_b
        result = self.get_visual_result()
        thing = self._get_thing_name()
        op = self._normalized_operation()
        res_str = "?" if hide_result and result is not None else (str(result) if result is not None else "?")
        if op and a is not None and b is not None and (result is not None or hide_result):
            if op == self.Operation.ADD:
                # Research-based: concrete (we have a), put together / add to, then count on or "in all" (CRA, counting on).
                steps.append(f"Step 1: We have {a} {thing}{'s' if a != 1 else ''}.")
                steps.append(f"Step 2: We put {b} more {thing}{'s' if b != 1 else ''} with them.")
                if hide_result:
                    steps.append(f"Step 3: When we count on {b} more, we get the answer. So {a} + {b} = {res_str}.")
                elif b == 1:
                    steps.append(f"Step 3: When we add 1 more, we get {res_str}. So {a} + 1 = {res_str}. The answer is {res_str}.")
                elif b == 2:
                    steps.append(f"Step 3: We count on 2 more: {a + 1}, {res_str}. So {a} + 2 = {res_str}. The answer is {res_str}.")
                elif b <= 5:
                    count_on = ", ".join(str(a + i) for i in range(1, b + 1))
                    steps.append(f"Step 3: We count on {b} more: {count_on}. So {a} + {b} = {res_str}. The answer is {res_str}.")
                else:
                    steps.append(f"Step 3: When we put them together and count, we have {res_str} in all. So {a} + {b} = {res_str}. The answer is {res_str}.")
            elif op == self.Operation.SUBTRACT:
                # Research-based: start with a, take from, then how many are left / count back (CRA, taking from).
                steps.append(f"Step 1: We start with {a} {thing}{'s' if a != 1 else ''}.")
                steps.append(f"Step 2: We take away {b}.")
                if hide_result:
                    steps.append(f"Step 3: How many are left? Count back {b} to find the answer. So {a} − {b} = {res_str}.")
                elif b == 1:
                    steps.append(f"Step 3: 1 less than {a} is {res_str}. So {a} − 1 = {res_str}. The answer is {res_str}.")
                elif b == 2:
                    steps.append(f"Step 3: We count back 2: {a - 1}, {res_str}. So {a} − 2 = {res_str}. The answer is {res_str}.")
                elif b <= 5:
                    count_back = ", ".join(str(a - i) for i in range(b + 1))
                    steps.append(f"Step 3: We count back {b}: {count_back}. So {a} − {b} = {res_str}. The answer is {res_str}.")
                else:
                    steps.append(f"Step 3: How many are left? {res_str} are left. So {a} − {b} = {res_str}. The answer is {res_str}.")
            elif op == self.Operation.MULTIPLY:
                steps.append(f"Step 1: We have {a} groups of {b} {thing}{'s' if b != 1 else ''}.")
                steps.append(f"Step 2: We count: {a} × {b} = {res_str}. The answer is {res_str}.")
            elif op == self.Operation.DIVIDE:
                steps.append(f"Step 1: We have {a} {thing}{'s' if a != 1 else ''} to share.")
                steps.append(f"Step 2: We put them into {b} equal groups.")
                steps.append(f"Step 3: How many in each group? {a} ÷ {b} = {res_str}. The answer is {res_str}.")
        if not steps and a is not None and b is not None:
            steps.append(f"We have {a} and {b}. The answer is {res_str}.")
        if not steps and self.explanation:
            steps.append(self.explanation)
        elif self.explanation and steps:
            steps.append(self.explanation)
        # Fallback: use correct option value (only when showing result, not before answer)
        if not steps and not hide_result:
            correct_option = getattr(self, f"option_{self.correct_answer.lower()}", None)
            if correct_option:
                steps.append(f"The correct answer is {correct_option}.")
        return steps

    def get_solution_speech_text(self):
        """
        Full script for text-to-speech: clearly explains how to arrive at the answer.
        Used by the Listen button so the audio explicitly states it's the solution.
        """
        steps = self.get_solution_steps()
        intro = "Here is how we get the answer. "
        if steps:
            return intro + " ".join(steps)
        if self.explanation:
            return intro + self.explanation
        # Fallback so audio is always available: state the correct option
        correct_option = getattr(self, f"option_{self.correct_answer.lower()}", None)
        if correct_option:
            return intro + f"The correct answer is {correct_option}."
        return ""

    def get_visual_explanation_sentence(self):
        """One short sentence describing the visual (research-based: put together / in all; take from / left)."""
        a, b = self.operand_a, self.operand_b
        result = self.get_visual_result()
        op = self._normalized_operation()
        thing = self._get_thing_name()
        if a is None or b is None or result is None or not op:
            return self.explanation or ""
        if op == self.Operation.ADD:
            return f"We have {a} {thing}. We put {b} more with them. We have {result} in all."
        if op == self.Operation.SUBTRACT:
            return f"We start with {a} {thing}. We take away {b}. {result} are left."
        if op == self.Operation.MULTIPLY:
            return f"{a} groups of {b} make {result}."
        if op == self.Operation.DIVIDE:
            return f"{a} shared into {b} groups gives {result} in each group."
        return self.explanation or ""


class AudioAsset(models.Model):
    """
    Pre-generated TTS clips (ElevenLabs): welcome, encouragement, etc.
    Stored as MP3 in media; path saved here. Not generated during student sessions.
    """
    class Category(models.TextChoices):
        WELCOME = "welcome", "Welcome"
        ENCOURAGEMENT = "encouragement", "Encouragement"
        OTHER = "other", "Other"

    slug = models.SlugField(max_length=100, unique=True)
    file_path = models.CharField(max_length=255, help_text="Relative path under media, e.g. audio/assets/welcome.mp3")
    text_used = models.TextField(blank=True, help_text="Text that was spoken for this clip")
    category = models.CharField(max_length=30, choices=Category.choices, default=Category.OTHER)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["category", "slug"]

    def __str__(self):
        return f"{self.get_category_display()}: {self.slug}"

    def get_audio_url(self):
        if not self.file_path:
            return ""
        from django.conf import settings
        return (settings.MEDIA_URL + self.file_path).replace("//", "/")


class StudentSkillProgress(models.Model):
    """Tracks mastery level per student per skill (adaptive engine uses this)."""

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="skill_progress",
        limit_choices_to={"role": "student"},
    )
    skill = models.ForeignKey(
        Skill,
        on_delete=models.CASCADE,
        related_name="student_progress",
    )
    mastery_level = models.FloatField(
        default=0.0,
        help_text="0.0 to 1.0; adaptive engine updates this",
    )
    questions_attempted = models.PositiveIntegerField(default=0)
    questions_correct = models.PositiveIntegerField(default=0)
    last_attempted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [["student", "skill"]]
        ordering = ["student", "skill"]

    def __str__(self):
        return f"{self.student} – {self.skill}: {self.mastery_level:.0%}"


class QuestionAttempt(models.Model):
    """One student attempt on one question (for history and adaptive logic)."""

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="question_attempts",
        limit_choices_to={"role": "student"},
    )
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="attempts",
    )
    selected_answer = models.CharField(max_length=1)
    is_correct = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.student} – Q{self.question_id} – {'✓' if self.is_correct else '✗'}"
