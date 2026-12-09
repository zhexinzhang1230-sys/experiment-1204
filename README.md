# Risk Bargaining Experiment

This is an oTree experiment with three stages. All text shown to participants is in English and uses simple words.

## Open and run the project

Open `C:\Users\JSDYZ\courses\experiment` in PyCharm. Use `C:\Users\JSDYZ\courses\experiment\.venv\Scripts\python.exe` as the Python interpreter. If PyCharm asks whether to trust the project, review the prompt and choose **Trust Project** if you trust its contents.

If `.venv` does not exist, create it with Python 3.13:

```powershell
py -3.13 -m venv .venv
```

Install the project packages:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Start the local server:

```powershell
.\.venv\Scripts\otree.exe devserver
```

Open `http://localhost:8000`, select **Demo**, and choose **risk_bargaining**. The demo creates eight participant links. Open all eight links in separate tabs or windows. Some pages wait until a partner or the whole session is ready.

## What participants do

1. **Welcome:** Read about the three stages and how pay is decided.
2. **Stage 1:** Each person has $10 and chooses a whole dollar amount from $0 to $10 to invest. The money not invested is kept. With a 50% chance of a positive return, the money invested comes back with an extra 1.5 times that amount. With a 50% chance of no return, all money invested is lost. If Stage 1 is picked for payment, the person gets half of this Stage 1 total.
3. **Stage 2:** The computer pairs a person who invested more in Stage 1 with a person who invested less. It assigns each pair to one of four groups. Groups 1 and 2 get their new Stage 2 money and go straight to Stage 3. Groups 3 and 4 type four lines of 24 letters. There is no time limit. A clock shows the time taken. The lines contain only letters and leave out letters that are easy to confuse with numbers or other letters.
4. **Stage 2 summary and private answer:** One page shows the group's Stage 2 task result and each person's money. A separate page asks each person to imagine choosing the investment for the whole group alone. That page uses the same slider and return display as Stage 1. The partner does not see this answer. It does not set the later group choice or change pay.
5. **Stage 3:** Partners stay with the same person as in Stage 2. They have 10 minutes to chat and confirm the same whole dollar investment amount from $0 to $10. Either partner can choose **Do not invest**, which ends Stage 3 without an investment. If they do not confirm the same amount within 10 minutes, there is no investment. In either case, each person keeps the amount they got in Stage 2. If they agree on an amount, the group invests it. The group keeps the money it does not invest. After a positive return or no return, the Stage 3 group final amount is split in the same proportion as the Stage 2 amounts: $8/$2 groups split it 8:2, and $5/$5 groups split it 5:5. For example, if an $8/$2 group ends with $25, the two Stage 3 personal final amounts are $20 and $5. A pair can see its result after both partners finish, without waiting for other pairs.
6. **Result:** The computer picks either Stage 1 or Stage 3 at random for payment. If it picks Stage 1, a person gets half of their Stage 1 final amount. If it picks Stage 3, the person gets their full Stage 3 personal final amount: their proportional share of the group's final amount after an investment, or the money they got in Stage 2 if the group did not invest. Payments are rounded to cents. The result page shows the amount paid to the person in dollars, and the oTree payoff field stores that same amount.

Stage 2 gives new money for Stage 3. It does not change the Stage 1 result. It is not added to the final payment on top of the selected stage's result.

### The four Stage 2 groups

| Group | What happens |
| --- | --- |
| 1 | Each person gets $5. There is no task. |
| 2 | One person gets $8 and the other gets $2. The computer picks who gets each amount. There is no task. |
| 3 | Each person gets $5 after both finish typing. |
| 4 | The faster typist gets $8 and the other gets $2. If they tie, the computer picks one of them. Each has a 50% chance of getting $8. |

The eight-person demo has four pairs and can show all four groups. Real sessions can have a different number of participants, but the number must be even. Set that number when creating the session in oTree. The `num_demo_participants=8` setting is for Demo only.

## Check the project

Run a Python syntax check:

```powershell
.\.venv\Scripts\python.exe -m compileall -q settings.py risk_bargaining
```

Then complete a fresh demo with eight participants. Check that each pair sees the right Stage 2 group, the typing task has four lines and a clock, Groups 1 and 2 go straight to Stage 3, the private answer does not set the later slider, partners get 10 minutes to agree, and the result shows the chosen payment stage and dollar amount. Check an agreement, a Do not invest choice, and a 10-minute disagreement. The Stage 3 personal final amounts should follow the Stage 2 split for an agreement and equal the Stage 2 amounts without one.

## If something goes wrong

- **`otree` is not recognized:** Install the packages in `.venv`, then use `.\.venv\Scripts\otree.exe devserver`.
- **Port 8000 is in use:** Stop the other local server using that port, then restart this project.
- **A participant remains on a wait page:** Complete the page for their partner, or for all participants if the page waits for everyone.
- **A group is missing:** Start a new eight-person demo. Four participants make only two pairs, so they cannot cover all four groups.

Participant pages use `_static/risk_bargaining/study.css` for layout. The HTML pages are in `risk_bargaining/templates/risk_bargaining`. Page order and group rules are in `risk_bargaining/__init__.py`.
