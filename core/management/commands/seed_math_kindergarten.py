"""
Kindergarten Mathematics: 12 skills with enough questions per topic.
Matches common K standards: Counting, Number sense, Addition, Subtraction, Place value,
Geometry 2D/3D, Coins, Time, Measurement, Comparison, Colors and patterns, Left & right.
Each question is (text, option_a, option_b, option_c, option_d, correct_letter, explanation).
Math operation questions use 11-tuple: (text, a, b, c, d, correct, expl, operation, op_a, op_b, visual).
"""


def get_kindergarten_math_skills():
    """Yield (code_suffix, skill_name, description, questions) for Kindergarten math."""
    # 1. Counting (~12)
    yield ("COUNT", "Counting", "Count objects and say how many.", [
        ("How many? 🍎🍎🍎", "2", "3", "4", "", "B", "There are 3 apples."),
        ("How many? ⭐⭐⭐⭐", "3", "4", "5", "", "B", "There are 4 stars."),
        ("Count: 1, 2, 3, ___", "3", "4", "5", "", "B", "After 3 comes 4."),
        ("How many? 🔵🔵🔵", "2", "3", "4", "", "B", "There are 3 circles."),
        ("How many in 5?", "4", "5", "6", "", "B", "The number 5 means five."),
        ("How many? 🍎🍎", "1", "2", "3", "", "B", "There are 2 apples."),
        ("How many? ♥️♥️♥️♥️♥️", "4", "5", "6", "", "B", "There are 5 hearts."),
        ("Count the birds: 🐦🐦🐦", "2", "3", "4", "", "B", "There are 3 birds."),
        ("How many stars? ⭐⭐⭐⭐⭐", "4", "5", "6", "", "B", "There are 5 stars."),
        ("Count: 4, 5, ___", "5", "6", "7", "", "B", "After 5 comes 6."),
        ("How many dots? ●●●●●●", "5", "6", "7", "", "B", "There are 6 dots."),
        ("How many in all? 🎈🎈🎈🎈", "3", "4", "5", "", "B", "There are 4 balloons."),
    ])

    # 2. Number sense (~25)
    number_sense = [
        ("What number comes after 2?", "2", "3", "4", "", "B", "After 2 comes 3."),
        ("What number comes before 5?", "3", "4", "5", "", "B", "Before 5 is 4."),
        ("Which number is bigger: 3 or 5?", "3", "5", "same", "", "B", "5 is bigger than 3."),
        ("Which number is smaller: 2 or 7?", "2", "7", "same", "", "A", "2 is smaller than 7."),
        ("How many is one more than 4?", "4", "5", "6", "", "B", "One more than 4 is 5."),
        ("How many is one less than 6?", "4", "5", "6", "", "B", "One less than 6 is 5."),
        ("Which group has 3?", "2 items", "3 items", "4 items", "", "B", "The group with 3 items."),
        ("What number is between 4 and 6?", "4", "5", "6", "", "B", "5 is between 4 and 6."),
        ("Count forward from 7: 7, 8, ___", "8", "9", "10", "", "B", "After 8 comes 9."),
        ("Which is the same as 5?", "3 + 1", "2 + 3", "1 + 2", "", "B", "2 + 3 = 5."),
        ("How many fingers on one hand?", "4", "5", "6", "", "B", "We have 5 fingers on one hand."),
        ("What number means none?", "0", "1", "2", "", "A", "Zero means none."),
        ("Which number is 1 more than 8?", "8", "9", "10", "", "B", "9 is one more than 8."),
        ("Which number is 1 less than 10?", "8", "9", "10", "", "B", "9 is one less than 10."),
        ("Put these in order: 2, 4, 3. Which comes first?", "2", "3", "4", "", "A", "2 comes first."),
        ("How many tens in the number 10?", "0", "1", "2", "", "B", "10 has one ten."),
        ("Which number is greater: 6 or 9?", "6", "9", "same", "", "B", "9 is greater than 6."),
        ("What comes next: 1, 2, 3, ___?", "3", "4", "5", "", "B", "Next is 4."),
        ("How many days in one week?", "5", "6", "7", "", "C", "There are 7 days in a week."),
        ("Which number is less: 1 or 4?", "1", "4", "same", "", "A", "1 is less than 4."),
        ("What number is 5 and 5?", "9", "10", "11", "", "B", "5 + 5 = 10."),
        ("Which set has more: 3 or 6?", "3", "6", "same", "", "B", "6 is more than 3."),
        ("What number comes after 9?", "9", "10", "11", "", "B", "After 9 comes 10."),
        ("How many is 2 and 2?", "3", "4", "5", "", "B", "2 + 2 = 4."),
        ("Which is fewer: 2 or 5?", "2", "5", "same", "", "A", "2 is fewer than 5."),
    ]
    yield ("NUMSENSE", "Number sense", "Understand numbers: more, less, before, after.", number_sense)

    # 3. Addition (~26)
    add_q = [
        ("What is 1 + 1?", "1", "2", "3", "", "B", "1 + 1 = 2.", "add", 1, 1, "fruits"),
        ("What is 2 + 1?", "2", "3", "4", "", "B", "2 + 1 = 3.", "add", 2, 1, "fruits"),
        ("What is 1 + 2?", "2", "3", "4", "", "B", "1 + 2 = 3.", "add", 1, 2, "fruits"),
        ("What is 3 + 1?", "3", "4", "5", "", "B", "3 + 1 = 4.", "add", 3, 1, "fruits"),
        ("What is 2 + 2?", "3", "4", "5", "", "B", "2 + 2 = 4.", "add", 2, 2, "fruits"),
        ("What is 4 + 1?", "4", "5", "6", "", "B", "4 + 1 = 5.", "add", 4, 1, "fruits"),
        ("What is 1 + 4?", "4", "5", "6", "", "B", "1 + 4 = 5.", "add", 1, 4, "fruits"),
        ("What is 3 + 2?", "4", "5", "6", "", "B", "3 + 2 = 5.", "add", 3, 2, "fruits"),
        ("What is 2 + 3?", "4", "5", "6", "", "B", "2 + 3 = 5.", "add", 2, 3, "fruits"),
        ("What is 5 + 1?", "5", "6", "7", "", "B", "5 + 1 = 6.", "add", 5, 1, "fruits"),
        ("What is 1 + 5?", "5", "6", "7", "", "B", "1 + 5 = 6.", "add", 1, 5, "fruits"),
        ("What is 4 + 2?", "5", "6", "7", "", "B", "4 + 2 = 6.", "add", 4, 2, "fruits"),
        ("What is 2 + 4?", "5", "6", "7", "", "B", "2 + 4 = 6.", "add", 2, 4, "fruits"),
        ("What is 3 + 3?", "5", "6", "7", "", "B", "3 + 3 = 6.", "add", 3, 3, "fruits"),
        ("What is 6 + 1?", "6", "7", "8", "", "B", "6 + 1 = 7.", "add", 6, 1, "fruits"),
        ("What is 5 + 2?", "6", "7", "8", "", "B", "5 + 2 = 7.", "add", 5, 2, "fruits"),
        ("What is 4 + 3?", "6", "7", "8", "", "B", "4 + 3 = 7.", "add", 4, 3, "fruits"),
        ("What is 2 + 5?", "6", "7", "8", "", "B", "2 + 5 = 7.", "add", 2, 5, "fruits"),
        ("What is 7 + 1?", "7", "8", "9", "", "B", "7 + 1 = 8.", "add", 7, 1, "fruits"),
        ("What is 5 + 3?", "7", "8", "9", "", "B", "5 + 3 = 8.", "add", 5, 3, "fruits"),
        ("What is 4 + 4?", "7", "8", "9", "", "B", "4 + 4 = 8.", "add", 4, 4, "fruits"),
        ("What is 8 + 1?", "8", "9", "10", "", "B", "8 + 1 = 9.", "add", 8, 1, "fruits"),
        ("What is 5 + 4?", "8", "9", "10", "", "B", "5 + 4 = 9.", "add", 5, 4, "fruits"),
        ("What is 6 + 3?", "8", "9", "10", "", "B", "6 + 3 = 9.", "add", 6, 3, "fruits"),
        ("What is 9 + 1?", "9", "10", "11", "", "B", "9 + 1 = 10.", "add", 9, 1, "fruits"),
        ("What is 5 + 5?", "9", "10", "11", "", "B", "5 + 5 = 10.", "add", 5, 5, "fruits"),
    ]
    yield ("ADD", "Addition", "Add two numbers together.", add_q)

    # 4. Subtraction (~25)
    sub_q = [
        ("What is 2 - 1?", "0", "1", "2", "", "B", "2 take away 1 = 1.", "subtract", 2, 1, "fruits"),
        ("What is 3 - 1?", "1", "2", "3", "", "B", "3 - 1 = 2.", "subtract", 3, 1, "fruits"),
        ("What is 4 - 2?", "1", "2", "3", "", "B", "4 - 2 = 2.", "subtract", 4, 2, "fruits"),
        ("What is 3 - 2?", "0", "1", "2", "", "B", "3 - 2 = 1.", "subtract", 3, 2, "fruits"),
        ("What is 5 - 1?", "3", "4", "5", "", "B", "5 - 1 = 4.", "subtract", 5, 1, "fruits"),
        ("What is 5 - 2?", "2", "3", "4", "", "B", "5 - 2 = 3.", "subtract", 5, 2, "fruits"),
        ("What is 5 - 3?", "1", "2", "3", "", "B", "5 - 3 = 2.", "subtract", 5, 3, "fruits"),
        ("What is 4 - 1?", "2", "3", "4", "", "B", "4 - 1 = 3.", "subtract", 4, 1, "fruits"),
        ("What is 6 - 1?", "4", "5", "6", "", "B", "6 - 1 = 5.", "subtract", 6, 1, "fruits"),
        ("What is 6 - 2?", "3", "4", "5", "", "B", "6 - 2 = 4.", "subtract", 6, 2, "fruits"),
        ("What is 7 - 2?", "4", "5", "6", "", "B", "7 - 2 = 5.", "subtract", 7, 2, "fruits"),
        ("What is 7 - 3?", "3", "4", "5", "", "B", "7 - 3 = 4.", "subtract", 7, 3, "fruits"),
        ("What is 8 - 2?", "5", "6", "7", "", "B", "8 - 2 = 6.", "subtract", 8, 2, "fruits"),
        ("What is 8 - 3?", "4", "5", "6", "", "B", "8 - 3 = 5.", "subtract", 8, 3, "fruits"),
        ("What is 9 - 1?", "7", "8", "9", "", "B", "9 - 1 = 8.", "subtract", 9, 1, "fruits"),
        ("What is 9 - 2?", "6", "7", "8", "", "B", "9 - 2 = 7.", "subtract", 9, 2, "fruits"),
        ("What is 10 - 1?", "8", "9", "10", "", "B", "10 - 1 = 9.", "subtract", 10, 1, "fruits"),
        ("What is 10 - 2?", "7", "8", "9", "", "B", "10 - 2 = 8.", "subtract", 10, 2, "fruits"),
        ("What is 10 - 5?", "4", "5", "6", "", "B", "10 - 5 = 5.", "subtract", 10, 5, "fruits"),
        ("What is 4 - 3?", "0", "1", "2", "", "B", "4 - 3 = 1.", "subtract", 4, 3, "fruits"),
        ("What is 6 - 3?", "2", "3", "4", "", "B", "6 - 3 = 3.", "subtract", 6, 3, "fruits"),
        ("What is 7 - 4?", "2", "3", "4", "", "B", "7 - 4 = 3.", "subtract", 7, 4, "fruits"),
        ("What is 5 - 4?", "0", "1", "2", "", "B", "5 - 4 = 1.", "subtract", 5, 4, "fruits"),
        ("What is 6 - 4?", "1", "2", "3", "", "B", "6 - 4 = 2.", "subtract", 6, 4, "fruits"),
        ("What is 8 - 4?", "3", "4", "5", "", "B", "8 - 4 = 4.", "subtract", 8, 4, "fruits"),
    ]
    yield ("SUB", "Subtraction", "Take away and find what is left.", sub_q)

    # 5. Place value (~10)
    yield ("PLACEVAL", "Place value", "Tens and ones.", [
        ("How many tens in 10?", "0", "1", "2", "", "B", "10 has 1 ten."),
        ("How many ones in 5?", "4", "5", "6", "", "B", "5 has 5 ones."),
        ("What number has 1 ten and 0 ones?", "1", "10", "11", "", "B", "1 ten and 0 ones = 10."),
        ("What number has 1 ten and 1 one?", "10", "11", "12", "", "B", "1 ten and 1 one = 11."),
        ("How many tens in 20?", "1", "2", "3", "", "B", "20 has 2 tens."),
        ("Which number has 2 tens?", "12", "20", "21", "", "B", "20 has 2 tens."),
        ("10 + 3 = ___", "12", "13", "14", "", "B", "10 + 3 = 13."),
        ("How many ones in 10?", "0", "1", "10", "", "A", "In 10 we have 0 ones in the ones place (1 ten)."),
        ("What is 1 ten and 5 ones?", "15", "51", "5", "", "A", "1 ten and 5 ones = 15."),
        ("Which is the same as 10 + 4?", "14", "40", "104", "", "A", "10 + 4 = 14."),
    ])

    # 6. Geometry 2D and 3D shapes — use emoji shapes so they show on all devices
    # 🔺 triangle  ⬜ square  ⭕ circle  🟫 rectangle (brown)  📦 box
    yield ("GEOMETRY", "Geometry 2D and 3D shapes", "Shapes and their names.", [
        ("This shape 🔺 has how many sides?", "2", "3", "4", "", "B", "A triangle 🔺 has 3 sides."),
        ("This shape ⬜ has how many sides?", "3", "4", "5", "", "B", "A square ⬜ has 4 sides."),
        ("Which shape has 3 corners? 🔺  ⬜  ⭕", "⬜ square", "🔺 triangle", "⭕ circle", "", "B", "🔺 triangle has 3 corners."),
        ("Which shape is round with no corners? 🔺  ⬜  ⭕", "🔺", "⬜", "⭕", "", "C", "⭕ circle is round with no corners."),
        ("A ball looks like which shape? 🔺  ⬜  ⭕", "⭕ circle", "⬜ square", "🔺 triangle", "", "A", "A ball is round like ⭕ circle (or a sphere)."),
        ("A rectangle has 4 sides. Which one is a rectangle? 🔺  ⬜  🟫", "🔺", "⬜", "🟫", "", "C", "🟫 is like a rectangle (longer shape)."),
        ("Which shape has 4 equal sides? ⬜  🟫  🔺", "🟫 rectangle", "⬜ square", "🔺 triangle", "", "B", "⬜ square has 4 equal sides."),
        ("What do we call a box shape? 📦", "sphere", "cube", "circle", "", "B", "A box 📦 is like a cube."),
        ("Which is a flat (2D) shape? 🔺  ⬜  ⭕", "🔺 triangle", "ball", "can", "", "A", "🔺 triangle is a flat 2D shape."),
        ("Which is a 3D shape?", "🔺 triangle", "⬜ square", "cylinder", "", "C", "A cylinder is 3D, like a can."),
        ("How many corners does ⬜ have?", "3", "4", "5", "", "B", "⬜ square has 4 corners."),
        ("Which shape has no straight sides? 🔺  ⬜  ⭕", "🔺 triangle", "⭕ circle", "⬜ square", "", "B", "⭕ circle has no straight sides."),
        ("How many triangles? 🔺  🔺  ⬜  🔺", "2", "3", "4", "", "B", "There are 3 triangles 🔺 🔺 🔺."),
        ("Which shape is round? 🔺  ⬜  ⭕", "🔺", "⬜", "⭕", "", "C", "⭕ circle is round."),
    ])

    # 7. Coins (~12)
    yield ("COINS", "Coins", "Know pennies, nickels, dimes.", [
        ("What coin is worth 1 cent?", "nickel", "penny", "dime", "", "B", "A penny is 1 cent."),
        ("What coin is worth 5 cents?", "penny", "nickel", "dime", "", "B", "A nickel is 5 cents."),
        ("What coin is worth 10 cents?", "penny", "nickel", "dime", "", "C", "A dime is 10 cents."),
        ("How many pennies make 5 cents?", "3", "5", "10", "", "B", "5 pennies = 5 cents."),
        ("How many pennies make 10 cents?", "5", "10", "2", "", "B", "10 pennies = 10 cents."),
        ("Which is worth more: 1 penny or 1 nickel?", "penny", "nickel", "same", "", "B", "A nickel is worth more than a penny."),
        ("2 nickels = how many cents?", "5", "10", "15", "", "B", "2 nickels = 10 cents."),
        ("1 dime = how many pennies?", "5", "10", "15", "", "B", "1 dime = 10 pennies."),
        ("Which coin is the smallest?", "penny", "nickel", "dime", "", "C", "A dime is the smallest."),
        ("We use money to ___?", "play", "buy things", "run", "", "B", "We use money to buy things."),
        ("How many cents is 1 nickel?", "1", "5", "10", "", "B", "A nickel is 5 cents."),
        ("5 pennies and 1 nickel = ___ cents?", "5", "10", "15", "", "B", "5 + 5 = 10 cents."),
    ])

    # 8. Time (~15)
    yield ("TIME", "Time", "Tell time and daily order.", [
        ("When do we usually wake up?", "night", "morning", "afternoon", "", "B", "We wake up in the morning."),
        ("When do we usually go to bed?", "morning", "afternoon", "night", "", "C", "We go to bed at night."),
        ("How many hours in one day?", "12", "24", "10", "", "B", "There are 24 hours in a day."),
        ("What comes after morning?", "night", "afternoon", "evening", "", "B", "After morning comes afternoon."),
        ("When do we eat lunch?", "morning", "afternoon", "night", "", "B", "We eat lunch in the afternoon."),
        ("How many days in one week?", "5", "6", "7", "", "C", "There are 7 days in a week."),
        ("What day comes after Monday?", "Sunday", "Tuesday", "Wednesday", "", "B", "After Monday comes Tuesday."),
        ("How many months in one year?", "10", "11", "12", "", "C", "There are 12 months in a year."),
        ("What do we use to tell the time?", "ruler", "clock", "scale", "", "B", "We use a clock to tell time."),
        ("When is it dark outside?", "morning", "afternoon", "night", "", "C", "It is dark at night."),
        ("How many minutes in one hour?", "30", "60", "100", "", "B", "There are 60 minutes in an hour."),
        ("What comes first: breakfast or lunch?", "lunch", "breakfast", "same", "", "B", "Breakfast comes first."),
        ("Is noon in the morning or afternoon?", "morning", "afternoon", "night", "", "B", "Noon is in the middle of the day – we say afternoon."),
        ("How many hands does a clock have?", "1", "2", "3", "", "B", "A clock has 2 hands (hour and minute)."),
        ("What day is the first day of the week on many calendars?", "Monday", "Saturday", "Sunday", "", "C", "Many calendars start with Sunday."),
    ])

    # 9. Measurement (~13)
    yield ("MEASURE", "Measurement", "Compare length, weight, and size.", [
        ("Which is longer: a pencil or a crayon?", "crayon", "pencil", "same", "", "B", "A pencil is usually longer."),
        ("Which is heavier: a book or a feather?", "feather", "book", "same", "", "B", "A book is heavier than a feather."),
        ("Which is taller: a chair or a table?", "chair", "table", "same", "", "B", "A table is usually taller."),
        ("What do we use to measure length?", "scale", "ruler", "clock", "", "B", "We use a ruler to measure length."),
        ("Which holds more: a cup or a bucket?", "cup", "bucket", "same", "", "B", "A bucket holds more."),
        ("Which is shorter: a dog or a giraffe?", "giraffe", "dog", "same", "", "B", "A dog is shorter than a giraffe."),
        ("What do we use to measure how heavy something is?", "ruler", "scale", "clock", "", "B", "We use a scale to measure weight."),
        ("Which is bigger: an apple or a watermelon?", "apple", "watermelon", "same", "", "B", "A watermelon is bigger."),
        ("Which is smaller: a ball or a marble?", "ball", "marble", "same", "", "B", "A marble is smaller."),
        ("How many blocks long is your pencil? We ___ it.", "guess", "measure", "draw", "", "B", "We measure to find out."),
        ("Which container holds more water?", "spoon", "cup", "same", "", "B", "A cup holds more than a spoon."),
        ("Which is lighter: a balloon or a rock?", "rock", "balloon", "same", "", "B", "A balloon is lighter."),
        ("We measure length in ___?", "pounds", "inches or centimeters", "hours", "", "B", "We measure length in inches or centimeters."),
    ])

    # 10. Comparison (~10)
    yield ("COMPARE", "Comparison", "More, less, longer, shorter.", [
        ("Which group has more: 4 or 2?", "2", "4", "same", "", "B", "4 is more than 2."),
        ("Which group has fewer: 1 or 5?", "1", "5", "same", "", "A", "1 is fewer than 5."),
        ("Which is longer: a snake or a worm?", "worm", "snake", "same", "", "B", "A snake is usually longer."),
        ("Which number is less: 3 or 7?", "3", "7", "same", "", "A", "3 is less than 7."),
        ("Which number is greater: 6 or 4?", "4", "6", "same", "", "B", "6 is greater than 4."),
        ("Which box has more blocks?", "3 blocks", "5 blocks", "same", "", "B", "5 blocks is more than 3."),
        ("Which is shorter: a tree or a flower?", "tree", "flower", "same", "", "B", "A flower is usually shorter."),
        ("Which is the same as 4?", "2 + 1", "2 + 2", "1 + 1", "", "B", "2 + 2 = 4."),
        ("Which is the same as 3?", "1 + 1", "2 + 1", "4 - 2", "", "B", "2 + 1 = 3."),
        ("Which has fewer: 0 or 2?", "0", "2", "same", "", "A", "0 is fewer than 2."),
    ])

    # 11. Colors and patterns (~10)
    yield ("COLORPAT", "Colors and patterns", "Colors and simple patterns.", [
        ("What color is the sky on a sunny day?", "gray", "blue", "green", "", "B", "The sky is blue on a sunny day."),
        ("What color is grass?", "red", "green", "yellow", "", "B", "Grass is green."),
        ("What comes next: red, blue, red, blue, ___?", "red", "blue", "green", "", "A", "The pattern repeats: red, blue, red, blue, red."),
        ("What color is the sun?", "white", "yellow", "blue", "", "B", "The sun looks yellow."),
        ("What comes next? ⭕  ⬜  ⭕  ⬜  ___", "⭕ circle", "⬜ square", "🔺 triangle", "", "A", "The pattern repeats: ⭕ ⬜ ⭕ ⬜ ⭕."),
        ("Red and yellow mix to make ___?", "green", "orange", "purple", "", "B", "Red and yellow make orange."),
        ("What comes next: 1, 2, 1, 2, ___?", "1", "2", "3", "", "A", "The pattern is 1, 2, 1, 2, 1."),
        ("Which is a primary color?", "orange", "red", "green", "", "B", "Red is a primary color."),
        ("What pattern is this: 🟢🔴🟢🔴?", "same", "ABAB", "random", "", "B", "It repeats green, red – that's an ABAB pattern."),
        ("What color do we get mixing blue and yellow?", "red", "green", "orange", "", "B", "Blue and yellow make green."),
    ])

    # 12. Left & right (~8)
    yield ("LEFTRIGHT", "Left & right", "Left and right directions.", [
        ("Which hand do we use to wave hello?", "left", "right", "both", "", "C", "We can use either hand to wave."),
        ("Put your hand on your left shoulder. Is it on the same side as your heart for most people?", "no", "yes", "depends", "", "B", "For most people the heart is on the left; left shoulder is on the same side."),
        ("Which way is left?", "same as right", "the other side from right", "up", "", "B", "Left is the other side from right."),
        ("Show me your right hand. Is it the hand you write with for most people?", "no", "yes", "same for everyone", "", "B", "Most people write with their right hand."),
        ("If you turn around, does your left side stay on the same side of the room?", "yes", "no", "only sometimes", "", "B", "When you turn, your left side moves to a new side of the room."),
        ("Which foot is your left foot?", "the one on the same side as your left hand", "the one on the right side", "the bigger one", "", "A", "Left foot is on the same side as your left hand."),
        ("Point to your right. Now point to your left. Are they the same direction?", "yes", "no", "only in a circle", "", "B", "Right and left are different directions."),
        ("When we say 'turn left', we turn toward our ___ side.", "right", "left", "back", "", "B", "We turn toward our left side."),
    ])
