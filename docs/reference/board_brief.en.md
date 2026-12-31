# One report, three audiences

“Can you forward the same slide to the partners?” Marta Petrivna asked.

Solomiia reread the first line. “Please authorise up to 900 UAH.”

“They’ll think that’s how much we spent.”

## Before opening the spreadsheet

| Audience | Decision | What to show |
|---|---|---|
| Dispatch | Who still needs a call | In the restricted work system, the necessary contact details, agreed call time and current status |
| Board | Whether to authorise spending | Confirmed and pending counts, capacity, trip cost, deadline and decision owner |
| Partners | How funds were used | Reconciled financial summary for the period, actual expenditure and reasons for variances |

## Two slides side by side

“I’ve covered that cell,” Solomiia said.

Marta Petrivna laid two printouts from the same report side by side.

| What the partner sees | Confirmations at the mill |
|---|---:|
| Slide 1. Whole day | 4 |
| Slide 2. Morning | 4 |
| Slide 2. Afternoon | Hidden |

The mill has just two delivery windows. **What can someone who arranged the only three o’clock visit now tell about that household?**

All four confirmations were for the morning. The household had yet to confirm at the time of the report. We have no evidence that they declined.

Solomiia put both slides aside. To explain transport costs, she asked the accounts team how much the fund had actually spent over the period.

**Before presenting**, open the materials with the recipient’s permissions. Compare slides, change filters, open tooltips and download the CSV. If the chart shows a total but the file contains individual requests, rebuild the export from the reviewed summary table.

## One-minute rehearsal

1. **Decision.** “Please authorise … by …” Who can sign?
2. **Evidence.** “As of … we had confirmed … out of …” State the units and source.
3. **Uncertainty.** What could still change? At what value does the action change?
4. **Responsibility.** Who will update the figures, when and for whom?

## Before sharing

- Read field names, labels, tooltips and filenames. Open the export on its own. Did any unnecessary rows or notes slip through?
- Try recovering a hidden value by subtraction. Consider what recipients already know from earlier messages.
- Read the first sentence in isolation. Could anyone confuse authorisation, a hold, a booking and payment?

**Exercise.** The board authorised up to 900 UAH. The van was held at no charge and released on time. What line will the partner receive?

> The backup trip cost 0 UAH. After the requests were updated, the first van had enough space.

That amount covers only the backup van. These figures don’t tell us the total delivery cost.
## How to build a five-slide research talk { #research-talk }

Start with a sentence a listener could repeat to a colleague in the hallway. Fill in the blanks without specialist abbreviations.

> We asked ___. We compared ___ with ___. The difference was ___ measured in ___. We still don’t know ___. So we propose ___.

Now picture the audience. Tell dispatch how many people to keep on shift. Tell a researcher how you assigned families and what counted as a reply. Show the board the cost of a mistake. Keep the numbers and the limits of the claim consistent across all three conversations.

### A five-minute storyboard

Use the [fictional A/B test](../01k_ab_test.ipynb). Write five headlines on separate sheets and read them in sequence. Could a listener follow your reasoning if the projector went dark?

| Time | Slide headline | What to show and say |
|---|---|---|
| 0:00–0:30 | We need a call list by nine | Show the first line of the message on a locked phone. Ask if the request for a reply is visible. |
| 0:30–1:15 | A hundred families received one of two messages | Put the texts side by side and highlight the sentence that moved. Explain random assignment, 50 families per group. Count a family once if it accepted a time or suggested another by 09:00. |
| 1:15–2:30 | 70% of families replied in B and 60% in A | Give counts and denominators. Point out zero and the estimated difference on the chart. Give people time to look. |
| 2:30–3:30 | We still don’t know whether B will reduce calls | Revisit both ends of the interval. Explain how your conclusion would change if the true difference were near each end. |
| 3:30–5:00 | Keep the full shift and plan the next test | Explain the risk to families who might miss a call. Agree on a minimum useful effect and [sample size](../01l_power.ipynb) before the next test. Leave time for questions. |

### Build a slide around one piece of evidence

![The pilot difference was +10 percentage points. The approximate 95% confidence interval from −8.6 to +28.6 includes zero.](img/pilot.en.png)

1. **Headline.** Replace “Experiment results” with a sentence the audience can check against the chart. A word like “always” would require evidence beyond this pilot.
2. **Chart.** Use a line for change over time, dots or bars to compare groups, a map for spatial patterns. Here we care about the precision of a difference, so we use a dot and an interval. Label the direction of subtraction, units and zero. Check the chart in greyscale.
3. **Voice.** Guide the eye from zero to the dot and then to the ends of the line. Say “To the left, B gets fewer replies. To the right, it gets more.” Pause. Explain why the line crosses zero and what that means for tomorrow’s shift.
4. **Source.** Identify the sample, period and origin of the data. In your own work, link to the methods or give a DOI if available. Put formulas, assumption checks and supporting charts on backup slides after your conclusion. [Chapter 7 calculates the interval](../07b_research.ipynb).

### Taking a difficult question

“You’re up ten per cent. Why hesitate?”

“Ten **percentage points**, from 60% to 70%. We saw that difference in a hundred families. The interval includes zero, so I can’t promise fewer calls yet.”

When you don’t know, say what’s missing and how you’ll check. If someone asks “Does it work the same way in rural areas?”, try “I don’t have a separate estimate for rural families. I’ll first check how many were in each group.”

**Apply it to your own research.** Suppose you’re comparing two forecasts of flood peak timing. Replace “Model B is better” with “Across ___ independent floods, median absolute peak timing error was ___ hours for A and ___ hours for B.” Show errors for both models on the same events. Highlight an event where B did worse. If someone asks about peak height, explain why timing accuracy can’t tell you how well the model predicts water level.

**Final rehearsal.** Record the talk on your phone. Listen without slides, then view the slides on mute. Cut passages where you read the same thing twice. Open the exported PDF on another screen and check the smallest label from the back row.

## When the listener heard a promise { #retell }

“Forty seconds,” Solomiia said. “I finished in time.”

“Taras, what will you do differently tomorrow?” Anna asked.

“I’ll ask Oleh to come in later. I’ve got five fewer calls to make.”

Solomiia stopped the timer.

“I said ‘in our experiment’ twice. I even underlined it. When did I promise him five fewer calls?”

Anna covered the chart with a sheet of paper. The headline above it read “Five calls can come off the shift.”

“What if all you got was a screenshot?”

“I’d have told Oleh to come in later too. Give me another go.”

### What stays on the slide

**Keep tomorrow’s shift fully staffed.** Show two equal-sized groups under the headline. Label them “A — 30 of 50” and “B — 35 of 50”. Beside the difference, state the response deadline and what you counted. Keep the [interval plot](../07b_research.ipynb) ready for questions about precision.

### What to say aloud

> I recommend keeping both dispatchers on tomorrow. We tested two invitations. By nine in the morning, thirty of fifty families had replied to the first and thirty-five of fifty to the second. If we call everyone who has yet to reply, that leaves twenty families on the first list and fifteen on the second. Tomorrow we’ll be contacting different families. We still can’t rule out getting fewer replies to the second message. Before changing the rota, I suggest we work out how many calls we need to save per shift and use that figure to plan the next test.

“What goes on the rota now?”

“Both of us in the morning. And I’ll ask Oleh how much time we spent on repeat calls yesterday.”

“Now you’ve checked what he understood,” Anna said. “That’s **teach-back**.”

**Try a different audience.** A partner wants to write “The fund spent 900 UAH.” Read the [van booking terms](../07_briefing.ipynb). Give the partner one sentence that distinguishes the authorised amount from the actual payment. Hide the slide and ask them to state both figures or say which one they don’t know yet.

[Review the data to share](../06_ethics.ipynb) · [Present the decision at the meeting](../07_briefing.ipynb)
