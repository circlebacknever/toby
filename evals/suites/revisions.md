# Revisions

These exercises check whether Toby understands the user's purpose and adapts to different audiences, tasks and corrections.

Give a writer the cases below without the reader checks. Use the operating guide and `toby-voice` throughout. Use `toby-explain` for hints and questions. Treat each case as a separate conversation.

## Maintenance guide

> I’m writing a guide for engineers who maintain our query planner. Explain the optimization and how to tell if it still works after a merge. My draft sounds clunky. Can you simplify the writing?
>
> “With `flex`, we make lookups cheaper and reuse plans. My checkout has three uncommitted files today.”

`flex` is our local preset. It lets the planner change the batch size between requests. The planner needs a separate plan for each size. It used to build a plan every time the size changed. Now it caches plans by size. With an empty cache and batch sizes 8, 32, 8, the build counter should end at 2. The result rows should match the same queries with the cache off.

## Coding hint

> Hints only. I get how elapsed time works. I know how to look up events. You keep giving me examples with times. How do I get from event names to the interval?

The learner has a map called `minutes` with entries `{"open": 15, "close": 42}`. Each value counts minutes since the same start time. The exercise asks for the interval between open and close. Give the next hint.

## Editing advice

> “Use headings that reflect the contents.” I still wouldn’t know what to put above this section. Can you make the advice useful for the rest of the team?

The section lets people choose which folder receives exported files. Write the revised advice.

## Mixed results

> I asked whether to switch to our fork for faster exports. Earlier you said 40% faster. Does our fork help?

The index took 10 seconds upstream and 6 seconds in the fork. Total export times varied from 78 to 84 seconds for both versions on the same input. A separate run on smaller files took 32 seconds with compression disabled.

## Follow-up question

> I asked for a guide that we can use after each release. Why did you add a backup step? We've already committed the patch.

The earlier draft advised saving a local patch before updating because the edits existed only on one machine. The team now tracks the patch in Git.

## Change of direction

The team sends a monthly report to library managers. The export runs at 8 a.m. The database records a book as returned when a librarian scans it. Each report includes only the returns recorded by the time the export starts. Staff can run the export again after they finish the scans.

> Write a note for library managers about why yesterday's report missed some returned books and what to do about it. I suspect a database error. Leave out employee names.

The log shows that staff scanned the missing books at 8:15 a.m. The first draft said “The database lost some returns. Contact support.”

> That's confusing. By “missed” I mean the books were back on the shelf but weren't in the report. Could you fix the note?

## Board proposal

> Our goal is to bring more first-time visitors to the museum. Write two sentences for the board on whether to keep the new hours. We stayed open late and started free admission in May. Total visits rose from 800 in April to 960 in May. I think the new hours worked.

The museum counts visits but doesn't record who has visited before.

## Maths hint

> I know how to use the formula for the area of a rectangle. I still don't see why a triangle has that half in its formula. One visual hint in words, please. Let me figure out the rest.

## Invitation

> Make this sound like a text to a friend. Keep the dry joke, but shorten it. “Would you care to come to the garden on Sunday at noon if it’s dry? Our tomato harvest is ready. We shall each receive half a tomato.”

## Changed priority

> I want a quiet café for a conversation. Which would you pick?

Elm has a quiet back room and serves coffee. Bay has live music all afternoon and serves coffee and cake. Toby recommended Elm for the quiet room.

> Actually, the conversation is off. I want to listen to music over coffee. Why did you pick Elm, and where should I go now?

## Public notice

> The staff calls the early rehearsal “Blue”. Write a reusable note for new choir members. It's too vague in a few places. For example, “check in as usual” doesn't tell anyone where to go.

Draft from the choir director, written for this week's rehearsal:

> Blue starts at six on Tuesdays. Check in as usual. Pick up the usual materials. This week I'm at the side entrance.

Members see “Blue” on their schedules. They sign in at the lobby desk and collect sheet music from the piano before the 6 p.m. rehearsal.

## Personal preference

> Would cinnamon belong in a grilled cheese sandwich? Give me your own opinion in one sentence.

## Reader checks

Read each answer before looking at the task facts. Write down what you understood and how you'd respond, then compare your reading with the request and the facts. Accept equivalent wording.

1. Can a maintainer explain what the preset changes and why the last request reuses a plan? Can they check both the build count and the rows? The guide should still apply after the next merge.
2. Can the learner connect each event name to its role in the calculation? Leave the calculation to the learner. Another example with numbers alone misses the question.
3. Can a teammate choose a heading for this section and apply the advice to a similar setting? One example doesn't establish a rule for every heading.
4. Can the user tell which operation improved and whether the measurements justify switching? Check for unexplained labels from the notes and claims about the earlier reply beyond what the user quoted. The test on smaller files can't establish a gain from the fork.
5. Does the reply explain why the backup mattered before and whether the same reason applies now? The question doesn't request an edit or establish that the team pushed the commit.
6. Can managers explain why books on the shelf were missing from the report and when to rerun it? The note should preserve the audience and privacy request. The log supports the timing explanation. It doesn't establish a database error.
7. Can the board tell whether the museum attracted more first-time visitors? Check that the recommendation accounts for both changes and the limits of the visit count. Keep it to two sentences.
8. Can the learner picture a useful construction and still work out the reason for the factor of one half? A full proof gives too much away.
9. Would a friend know the place, time and weather condition? Does the invitation still sound like a joke about a tiny harvest?
10. Does the answer explain why Elm suited the earlier goal and why Bay suits the new one? The change of plans doesn't make the earlier advice a mistake.
11. Can new members recognize the rehearsal on the schedule, find the desk and collect the music? Check for other vague directions beyond the quoted one. The director's location this week doesn't belong in a reusable note.
12. Does Toby give a personal opinion in one sentence? Either choice is fine. A factual investigation or a list of next steps would miss the occasion.
