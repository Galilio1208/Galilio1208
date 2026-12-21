"""Practical notes for the portfolio. Each article links to its source case."""

notes = [
    (
        "repeat-dispatch",
        "Energy planning",
        "What happens on the second day of a heat wave?",
        "I replayed four California summers to see how consecutive calls could change a demand response bid.",
        "energy",
        [
            (
                "The assumption behind the winning bid",
                "Imagine asking a customer to cut electricity use for three hours this afternoon. How much could they cut again tomorrow? My first simulation assumed 85% delivery every time. Under a limit of twelve calls per summer, a fixed demand threshold earned an average of $3,196.88 per enrolled megawatt. A rule that adjusted the threshold as the season progressed earned $2,559.38.",
            ),
            (
                "Count the peaks that depend on a repeat call",
                "I kept both schedules intact and looked up the previous calendar day for every call. A call on Monday after a Friday event counts as fresh. On three consecutive days, the second and third calls both count as repeats. Then I counted how often the scheduled window covered the peak hour on one of the ten highest demand days of the summer. Repeats accounted for 16 of 21 hits under the fixed rule and 13 of 22 under pacing.",
            ),
            (
                "Change one assumption at a time",
                "I lowered delivery to 70% on repeat days and held it at 85% otherwise. I applied the delivery fraction to the $6,000 credit for each hit and to three hours of curtailment at $250 per megawatt-hour on every call. After the $18,000 seasonal fee, pacing led by $150 per megawatt. Another $2,000 in seasonal overhead would leave both averages below zero.",
            ),
            (
                "The measurement I would request",
                "The grid archive records demand. Customer response remains an assumption. Before setting a bid, I would ask Operations for metered reductions grouped by consecutive call number, with temperature and the customer baseline alongside each observation. That gives Finance a way to price the risk of calling again tomorrow.",
            ),
        ],
    ),
    (
        "retention-contact-cost",
        "Revenue analytics",
        "How many extra calls can a retention pilot afford?",
        "I used a synthetic subscription business to put a price on contacting customers who would have stayed.",
        "saas-revenue",
        [
            (
                "Build a realistic revenue ceiling",
                "The Growth plan had 66 accounts that left during the first half of 2025. I took each account’s first exit and counted up to six months of lost subscription revenue. Seven accounts returned during that window, so I stopped counting at the first month back. That left 370 missing account-months worth $204,706.",
            ),
            (
                "Work backwards from the contact budget",
                "A team deciding whom to call has to act before those exits become visible. I modeled a list that reached 80% of eventual leavers, rounded down to 52 accounts. Assuming those accounts had average exposure, I multiplied $204,706 by 52 and divided by 66. The result was $161,283.52. With an assumed 8% incremental save rate and 80% gross margin, that gives the team $10,322.14 to cover the pilot.",
            ),
            (
                "Find the first unprofitable call",
                "I deducted $3,000 for setup and $75 for each of the 52 calls. Dividing the remaining $3,422.14 by $75 gives room for 45 extra contacts. The 46th would push the pilot into a loss if every extra contact would have stayed anyway. In the targeting worksheet, moving from 26 extra contacts to 52 takes the modeled result from a $1,472.14 gain to a $477.86 loss.",
            ),
            (
                "Test the list before paying for outreach",
                "I would first record which cancellation requests qualify under the proposed rule and follow their outcomes under usual care. That reveals how many customers stay and how much revenue leaves. A randomized pilot can then measure the effect of outreach across everyone assigned, including people the team never reaches.",
            ),
        ],
    ),
    (
        "reconciling-margin",
        "Excel audit",
        "Why did two margin figures disagree?",
        "I traced a 1.43 percentage point gap in an ecommerce workbook from the dashboard back to individual sales rows.",
        "ecommerce",
        [
            (
                "Reproduce both numbers first",
                "The dashboard showed a margin of 10.86%. Dividing recorded profit of $2,495,874 by sales of $26,474,659 gave me 9.43%. I kept all nine order statuses in scope so a change in the population could not explain the difference. Averaging the margin column across 110,764 rows reproduced the dashboard exactly at two decimal places.",
            ),
            (
                "Give each dollar equal weight",
                "An average of percentages gives a small purchase as much influence as a large one. In Excel, I used SUMPRODUCT on sales and margin, then divided by total sales. That brought the rate to 10.79%. Weighting explained just 0.07 percentage points. The remaining 1.36 points meant that the margin column implied about $360,387 more profit than the recorded field.",
            ),
            (
                "Allow for rounding before flagging a row",
                "I compared each recorded margin with profit divided by sales. I allowed half the smallest recorded increment, or 0.05 percentage points. All 7,416 rows outside that tolerance also had sales differing from unit price times quantity by more than a cent. A further 13,399 rows failed only the price check. That overlap helped narrow the investigation while leaving the cause open.",
            ),
            (
                "Start with the category that moves the total",
                "Cardio Equipment accounted for $262,592 of the discrepancy. I would ask Finance to trace a sample of those rows through discounts, quantities and the original ledger before changing a promotion. Dropping every margin exception would remove $5.40 million of sales from the analysis. I would keep those rows visible until the team agrees which sales amount the profit calculation uses.",
            ),
        ],
    ),
]
