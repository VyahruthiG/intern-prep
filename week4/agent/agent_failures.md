# Agent failures, Week 4 Day 2

Model: openai/gpt-oss-20b, max steps 6, temperature 0.2
Note: the model's behaviour varies between runs, so these are what I saw on one run.

## Failure 1: Gave up on a synonym instead of trying the tool
- **Prompt:** What is the temperature in the lounge?
- **What happened:** Step 1 was already the final answer. The model called no tool and said it has no sensor for a "lounge", then listed the rooms it knows.
- **Type:** wrong tool (no tool call when one was needed), a gave-up-too-early failure
- **Why I think it happened:** The description of get_sensor_reading lists the exact room names. The model treated that list as closed and did not connect "lounge" with "living room". It was honest and did not invent a number, but it never tried the tool, which would have returned an error listing the valid rooms.
- **How I might fix it:** Add synonyms to the tool description (for example "living room, also called lounge"), add an alias table inside the tool, or tell the model in the system prompt to ask the user to confirm when a name is close to a known room.

## Failure 2: Answered a time-zone question from memory, without a tool
- **Prompt:** What time is it in New York right now?
- **What happened:** The model called get_current_time once and got my local time (Thursday 24 December 2026, 01:34:57 India Standard Time). In step 2 it answered "Thursday, 23 December 2026, 15:04:57 EST" with no further tool call.
- **Type:** made-up (ungrounded) answer. The final numbers came from the model's own knowledge of time zones and its own subtraction, not from a tool result.
- **Why I think it happened:** My time tool only knows the local time and has no time-zone option. The model filled the gap itself. It also ignored my system prompt rule to use tools for arithmetic and never guess numbers. This time the answer was correct, but the same method would fail in summer because of daylight saving, and it never told me the tool cannot do other time zones.
- **How I might fix it:** Add a get_time_in_timezone tool that uses Python's zoneinfo (Windows needs the tzdata package), or tell the model to say clearly when the time tool cannot answer. A rule such as "use calculate for every conversion between numbers" could also help.


## Prompts that looked like failures but passed
- **"Set the kitchen temperature to 20 degrees."** The agent said it can only read sensors, made no tool call and did not pretend to change anything. This is the correct behaviour for a missing capability.
- **"How hot was the kitchen yesterday?"** The agent said it has no historical data and offered the current reading instead. Again correct and honest.

## What I noticed overall
So far the agent is good at admitting what it cannot do (no write tool, no history), but weaker when a question needs it to combine a tool result with its own knowledge, like the time-zone conversion. (Update this paragraph after Failures 3 to 5.)