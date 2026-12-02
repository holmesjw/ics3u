import json
sample = open("/tmp/claude-0/w/sample.py", encoding="utf-8").read()
import os
S = os.path.dirname(os.path.abspath(__file__)) + "/"
COURSE = "ICS3U  ·  Introduction to Computer Science"

v1 = {
 "course": COURSE, "title": "5.6 Power Tools for Lists", "subtitle": "Part 1:  `len()`,  `.sort()`  and  `.pop()`",
 "file": "power_tools.py", "code_size": 32, "output_name": "5.6_part1_len_sort_pop",
 "scenes": [
  {"type": "title", "part": "Video 1 of 2  ·  about 3 minutes", "beats": [
    {"say": "Hi everyone, welcome to lesson five point six, Power Tools for Lists."},
    {"say": "In this video we'll look at three tools you'll use all the time: the len function, the sort method, and the pop method.",
     "caption": "In this video we'll look at three tools you'll use all the time: len(), .sort() and .pop()."}]},
  {"type": "slide", "heading": "By the end of this video you can…", "beats": [
    {"bullet": "Use `len()` to count the items in a list", "say": "Use len to count how many items are in a list.", "caption": "Use len() to count how many items are in a list."},
    {"bullet": "Use `.sort()` to put a list in order", "say": "Use sort to put a list in order.", "caption": "Use .sort() to put a list in order."},
    {"bullet": "Use `.pop()` to remove an item and get it back", "say": "And use pop to remove an item, and get that item back so you can use it.", "caption": "And use .pop() to remove an item, and get that item back so you can use it."},
    {"say": "Open Thonny and code along with me. Pause the video whenever you need to.", "pause": 0.5}]},
  {"type": "code", "code": "", "beats": [
    {"say": "Let's start with a list of players on a team.", "type_code": "# Tool 1: len()\nplayers = [\"Alice\", \"Bob\", \"Charlie\", \"Diana\"]\n"},
    {"say": "To count them, I pass the list into the len function. Len is short for length.", "caption": "To count them, I pass the list into len(). len is short for length.",
     "type_code": "num_players = len(players)\n"},
    {"say": "Then I'll print the result with an f-string.", "type_code": "print(f\"There are {num_players} players on the team.\")\n"},
    {"say": "Let's run it.", "run": True},
    {"say": "Python counted the items for us. There are four players.", "highlight": [3, 3]},
    {"say": "Here's why that matters. Lists change. Watch what happens if I add a fifth player.", "highlight": []},
    {"insert_after": {"anchor": "\"Diana\"", "text": ", \"Ethan\""}, "highlight": [2, 2], "say": "I'll add Ethan to the end of the list, then run it again.", "run": True},
    {"say": "Now it says five. I never had to change a number myself. Len always gives the current size of the list.",
     "caption": "Now it says five. I never had to change a number myself. len() always gives the current size of the list.", "highlight": [3, 3]}]},
  {"type": "code", "code": "", "beats": [
    {"say": "Next, sorting. Here's a list of test scores in a random order.", "type_code": "# Tool 2: .sort()\nscores = [92, 85, 100, 78]\n"},
    {"say": "Sort is a method, so it goes after the list name with a dot.", "caption": ".sort() is a method, so it goes after the list name with a dot.", "type_code": "scores.sort()\nprint(scores)\n"},
    {"say": "Run it.", "run": True},
    {"say": "The scores are now smallest to largest. Notice that sort changed the original list. That's called sorting in place.",
     "caption": "The scores are now smallest to largest. Notice .sort() changed the original list. That's called sorting in place.", "highlight": [3, 3]},
    {"say": "Want the highest score first? Pass in reverse equals True.", "caption": "Want the highest score first? Pass in reverse=True.",
     "type_code": "\nscores.sort(reverse=True)\nprint(scores)\n", "highlight": []},
    {"run": True, "say": "Now the hundred is at the front."},
    {"say": "Here's a mistake I see every year. Watch this.", "type_code": "\nresult = scores.sort()\nprint(result)\n"},
    {"run": True, "say": "We get None! Sort changes the list, but it doesn't give anything back.", "caption": "We get None! .sort() changes the list, but it doesn't give anything back.", "highlight": [10, 11], "shell_highlight": ["None"]},
    {"say": "So never write scores equals scores dot sort. Just call scores dot sort on its own line.", "caption": "So never write scores = scores.sort(). Just call scores.sort() on its own line."}]},
  {"type": "code", "code": "", "beats": [
    {"say": "Last tool: pop. Pop does two jobs at once.", "caption": "Last tool: .pop(). It does two jobs at once.", "type_code": "# Tool 3: .pop()\nplayers = [\"Alice\", \"Bob\", \"Charlie\"]\n"},
    {"say": "It removes an item from the list, and it hands that item back to you, so you can store it in a variable.",
     "type_code": "last_player = players.pop()\n"},
    {"type_code": "print(f\"We removed: {last_player}\")\nprint(f\"The list is now: {players}\")\n", "say": "Let's print both the item we removed, and what's left in the list."},
    {"run": True, "say": "With no index, pop takes the last item. Charlie was removed, and we still have his name to use.", "caption": "With no index, .pop() takes the last item. Charlie was removed, and we still have his name to use."},
    {"say": "You can also give pop an index. Index zero is the first item.", "caption": "You can also give .pop() an index. Index 0 is the first item.",
     "type_code": "\nfirst_player = players.pop(0)\nprint(f\"First removed: {first_player}\")\nprint(f\"The list is now: {players}\")\n"},
    {"run": True, "say": "Alice came off the front, and only Bob is left.", "shell_highlight": ["First removed", "['Bob']"]},
    {"say": "Think of a deck of cards. Pop is like drawing the top card. It leaves the deck, and it's now in your hand.", "caption": "Think of a deck of cards: .pop() is like drawing the top card. It leaves the deck and it's now in your hand.", "shell_highlight": []}]},
  {"type": "slide", "heading": "Recap", "beats": [
    {"bullet": "`len(my_list)` gives the number of items, always up to date", "say": "Quick recap. Len gives the number of items, and it's always up to date.", "caption": "Quick recap. len() gives the number of items, and it's always up to date."},
    {"bullet": "`my_list.sort()` changes the list in place and returns None", "say": "Sort changes the list in place. Don't save its result, because it's None.", "caption": ".sort() changes the list in place. Don't save its result, because it's None."},
    {"bullet": "`my_list.pop()` removes the last item and gives it back; `pop(0)` takes the first", "say": "Pop removes an item and gives it back. No index means the last item.", "caption": ".pop() removes an item and gives it back. No index means the last item."},
    {"say": "Next, try the matching game on the lesson page. Then watch part two, where we walk through the live example and a few more power tools. See you there!", "pause": 1.0}]}
 ]}

v2 = {
 "course": COURSE, "title": "5.6 Power Tools for Lists", "subtitle": "Part 2:  Walking through the live example",
 "file": "lesson_5_6.py", "output_name": "5.6_part2_live_example",
 "scenes": [
  {"type": "title", "part": "Video 2 of 2  ·  about 3 minutes", "beats": [
    {"say": "Welcome back. In part two, we'll walk through the live example at the bottom of the lesson page, line by line."},
    {"say": "It adds a few more power tools: in, count, index, max, min, sum, insert, and reverse.", "caption": "It adds a few more power tools: in, .count(), .index(), max(), min(), sum(), .insert() and .reverse()."}]},
  {"type": "code", "code": sample, "beats": [
    {"say": "Here's the full program. Before reading it, let's just run it and see what it does.", "run": True, "shell_tail": False},
    {"say": "There's a lot of output, in four numbered sections. We'll match each section of output to the code that made it."},
    {"say": "At the top are two lists. An inventory of items, like in a video game, and a list of scores. Notice potion appears twice. That's on purpose.", "highlight": [4, 5]},
    {"say": "Tool one is the in keyword. It asks a yes or no question: is this item somewhere in the list?", "caption": "Tool 1 is the in keyword. It asks a yes-or-no question: is this item somewhere in the list?", "highlight": [11, 13], "shell_highlight": ["Found 'potion'"]},
    {"say": "Potion is in the inventory, so this message prints.", "highlight": [12, 13]},
    {"say": "And not in flips the question. Dragon is not in the list, so we get the second message.", "caption": "And not in flips the question. 'dragon' is not in the list, so we get the second message.", "highlight": [15, 16], "shell_highlight": ["'dragon' is NOT"]},
    {"say": "Tool two. Count tells you how many times an item appears. There are two potions.", "caption": "Tool 2: .count() tells you how many times an item appears. There are two potions.", "highlight": [23, 24], "shell_highlight": ["Number of potions"]},
    {"say": "Index tells you where an item is. Sword is at index three. Remember, we start counting at zero: shield is zero, potion one, potion two, and sword is three.",
     "caption": ".index() tells you where an item is. 'sword' is at index 3. Remember, counting starts at 0.", "highlight": [26, 27], "shell_highlight": ["located at index"]},
    {"say": "Tool three works with numbers. Len counts the scores, max finds the highest, min finds the lowest, and sum adds them all up.",
     "caption": "Tool 3 works with numbers: len() counts, max() finds the highest, min() the lowest, and sum() adds them up.", "highlight": [34, 38], "shell_highlight": ["Total items", "Highest", "Lowest", "Total points"]},
    {"say": "Put sum and len together and you get the average. The colon point one f at the end rounds it to one decimal place.",
     "caption": "Put sum() and len() together to get the average. The :.1f rounds it to one decimal place.", "highlight": [39, 39], "shell_highlight": ["Average"]},
    {"say": "Tool four. Insert puts an item at a specific index, and slides everything else over. Here, compass goes in at index zero, the very front.",
     "caption": "Tool 4: .insert(index, item) puts an item at a position and slides everything else over. 'compass' goes in at index 0.", "highlight": [47, 48], "shell_highlight": ["After .insert"]},
    {"say": "And reverse flips the whole list, back to front. Like sort, it changes the list in place.", "caption": ".reverse() flips the whole list back to front. Like .sort(), it changes the list in place.", "highlight": [50, 51], "shell_highlight": ["Reversed"]},
    {"say": "At the bottom, the program gives you three challenges. Let's do them together.", "highlight": [56, 61], "shell_highlight": ["YOUR TURN", "1. Use", "2. Add", "3. What"]}]},
  {"type": "code", "clear_shell": True, "beats": [
    {"say": "Challenge one. Is shield in the inventory? I'll print the result of the in check directly.", "highlight": [],
     "type_code": "\n# My experiments\nprint(\"shield\" in inventory)\n"},
    {"run": True, "say": "It prints True. An in check is a Boolean, so you can print it, or use it in an if statement.", "shell_highlight": ["True"]},
    {"say": "Challenge two. I'll add a new score of one hundred to the scores list on line five.", "insert_after": {"anchor": "95, 88", "text": ", 100"}, "highlight": [5, 5], "shell_highlight": []},
    {"run": True, "say": "Run it, and look at section three.", "shell_highlight": ["Total items", "Highest", "Average"]},
    {"say": "Six items, the highest is now one hundred, and the average went up. I didn't change any of the math. The tools worked it out from the list.", "highlight": [34, 39]},
    {"say": "Challenge three. What if we look for an item that isn't there, like a helmet?", "type_code": "print(inventory.index(\"helmet\"))\n", "highlight": []},
    {"run": True, "say": "The program crashes with a Value Error: helmet is not in list.", "caption": "The program crashes with a ValueError: 'helmet' is not in list.", "shell_highlight": ["ValueError"]},
    {"say": "This is exactly why the in keyword is so useful. Let's check first, and only call index if the item is there.", "caption": "This is exactly why in is so useful. Check first, and only call .index() if the item is there.",
     "replace": {"old": "print(inventory.index(\"helmet\"))\n", "new": "if \"helmet\" in inventory:\n    print(inventory.index(\"helmet\"))\nelse:\n    print(\"No helmet in your inventory.\")\n"}},
    {"run": True, "say": "No crash this time. The program handles the missing helmet politely.", "shell_highlight": ["No helmet"]}]},
  {"type": "slide", "heading": "Your power tools", "beats": [
    {"bullet": "`item in my_list` asks a True/False question (check before you remove or search)", "say": "So here are your power tools. In asks a true or false question. Use it before you remove or search, to avoid crashes.", "caption": "Your power tools: in asks a True/False question. Use it before you remove or search, to avoid crashes."},
    {"bullet": "`.count(item)` how many times   ·   `.index(item)` where it is", "say": "Count tells you how many times, and index tells you where.", "caption": ".count() tells you how many times, and .index() tells you where."},
    {"bullet": "`len()`  `max()`  `min()`  `sum()` summarize a list of numbers", "say": "Len, max, min and sum summarize a list of numbers.", "caption": "len(), max(), min() and sum() summarize a list of numbers."},
    {"bullet": "`.insert(i, item)` and `.reverse()` change the list in place", "say": "And insert and reverse change the list in place.", "caption": "And .insert() and .reverse() change the list in place."},
    {"say": "Now open the live example yourself and try your own experiments. You'll use these tools in the top five list activity next. Good luck!", "caption": "Now open the live example and try your own experiments. You'll use these tools in the Top 5 List activity next. Good luck!", "pause": 1.0}]}
 ]}
# fill in guarded version for challenge 3
json.dump(v1, open(S + "5.6_part1.json", "w"), indent=1, ensure_ascii=False)
json.dump(v2, open(S + "5.6_part2.json", "w"), indent=1, ensure_ascii=False)
