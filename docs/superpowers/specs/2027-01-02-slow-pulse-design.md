# A slow pulse in a new atrial fibrillation

Status: **approved** by the maintainer on 2027-01-02 ("I approve of the steps 1 to 4") and built the same day; the last
section has what was measured and what is to be judged. Issue 20. It builds finding B of
`2027-01-01-atrial-fibrillation-hospital-design.md` ("As built: F2"), which has the published figures, and is part of
the same pull request.

## Intent

A patient on metoprolol for a new atrial fibrillation (AF) has a pulse of 37, and the note says "rate controlled,
continue metoprolol". No GP would write that. Most such pulses should not be there at all, and to the few that remain
the GP responds.

## Ruled by the maintainer (2027-01-02)

1. "Pulse persistently below 50 would usually trigger clinical review and most likely reduction or cessation of rate
   limiting medication. Below 40, investigations would certainly start regarding causes beyond rate reducing
   medication - ?AV block. As a one off (first pulse below 50), at the very least the medication woudl be reviewed".
2. Steps 1 to 4 below are approved.
3. A medicine at its starting dose is stopped, not reduced: "yes, most of us would stop it at that stage".
4. A beta blocker that also treats heart failure is reduced, with the cardiologist's advice: "yes, absolutely. We often
   would just pick up the phone and briefly discuss options with the cardiologist there and then".

## What is built

1. **The pulses first.** A usual rate below 75 is brought halfway to 75 before the variation between visits is added.
   One above it stays, so a treated pulse can still be over 110 (ruled the same day). The rate on leaving hospital comes
   from the part of its curve from 50 up.
2. **A first pulse of 40 to 49**: the note reviews the medicine for the rate, and the GP takes the pulse again within
   one to two weeks.
3. **Still below 50 at the next visit**: a medicine at its starting dose is stopped. One at a higher dose is reduced by
   one strength. With heart failure the beta blocker is reduced after a call to the cardiologist.
4. **Below 40, at the first ECG too**: the medicines for the rate are stopped that day. The GP asks for an ECG,
   electrolytes, thyroid function and a cardiology review, "?AV block".

After a change the pulse is taken again one to two weeks later, and that note says what came of it.

## Non-goals

- A patient whose AF began before the history. Their pulse is drawn about 72 as ever, and no note answers a slow one.
- An AV block found, a Holter monitor, a pacemaker, a letter from the cardiologist (F3).
- Symptoms of a slow pulse: nobody faints.

## Approaches

**A. Answer the notes, then play the course again (picked).** The notes draw the pulse, in five modules, each from its
own stream. So the documents are written, the first slow pulse without an answer gets one, and the course is played
again with it, until none is left. A patient with no slow pulse is played once, as now.

**B. Draw the pulse in the course.** It would have to know the day of every note of every module beforehand, among them
the yearly review and the notes of a new diabetes or kidney disease.

**C. Only correct the pulses.** Much less work, but rulings 1 and 4 would not be built.

## The session's calls, for the maintainer to correct

1. **75 and a half**: the mean of both published series, and the fraction at which as many pulses are below 60 as in
   ORBIT-AF.
2. **A visit that is due anyway within 14 days is the second look.** Only without one does the patient come for the
   pulse alone, 7 to 14 days later (up to 18 where those days are not free). Where tests were asked for they always do,
   with the results.
3. **Once the medicine is stopped the pulse rises by the 15 that it had taken off**, from the next day. A lower dose, or
   one of two medicines stopped, gives back half of what is left of it.
4. **Higher dose** means a higher PBS strength, or a whole tablet of metoprolol tartrate or atenolol where half is the
   starting dose. Of two medicines the one started for the AF goes first.
5. **At the lowest strength with heart failure** the beta blocker is stopped, on the cardiologist's advice by phone.
   Below 40 the GP makes the same call before stopping it.
6. **Still below 50 with no medicine that slows it**: a cardiology review is asked for, "?AV block". While the pulse
   stays slow the later notes only say that it is awaited.
7. **A pulse of 50 or more ends it.** A slow one after that is a new one, with the same four steps and no "still"; the
   note then says "requested again". Nothing else comes of the first request, as no letter from a cardiologist is built
   (F3).
8. **Below 40 the GP does the ECG in the practice that day**, as at the diagnosis, and the note gives it in a few words.
9. **Below 40 nothing is asked for twice**: not the ECG where that visit has one, not electrolytes tested in the week
   before or due in the week after, and not thyroid function of the last 90 days. At the diagnosis itself only the
   cardiology review is added.
10. **Once a medicine is stopped for a slow pulse the record starts no other for the rate**, unless a hospital does.
    Otherwise a beta blocker for blood pressure could start weeks after "?AV block".
11. **An eGFR under 30 in the tests of a slow pulse brings no nephrology letter.** The next routine one does.
12. **The yearly review lists a medicine it stops**, with "(stopped today)".
13. **An ECG of 40 to 49 at the diagnosis** counts as the first slow pulse.
14. **The words of the notes** (`fibrillation_slow.py`), which the drawn examples show.

## Acceptance

- Below 60 about 7.4% of later pulses, and some at 110 or more.
- No note with a pulse below 50 passes over it, and none below 40 goes on with a medicine for the rate.
- No patient without AF changes. `FORMAT` stays 11. The same seed gives the same cohort.

## As built (2027-01-02)

- **How it works**: `simulate.course` plays the patient, `fibrillation_slow.next_answer` finds the first slow pulse in
  the notes that has no answer, and the patient is played again with it (`with_answers`), until none is left. `in_notes`
  adds the line to the note, `pulse_note` writes the visit for the pulse alone. `Course.answers` keeps the answers, each
  with its day.
- **The pulses**, in the 3,047 later notes of 1,048 new AF among 100,000 adults (seeds 4 to 8): 7.2% below 60 (17%
  before; 7.4% in ORBIT-AF), 1.0% below 50 (7%), 0.2% below 40 (2%), and 2.1% at 110 or more. The slowest is 34.
- **What the GP does**: 48 of the 1,048 patients have a slow pulse, at the first ECG (29) or later, and 10 of them take
  a medicine for the rate. In 9 of those the medicine is reviewed, and the next pulse is no longer slow. One is at 36 on
  diltiazem that a hospital had started: it is stopped that day.
- **Step 3 is very rare.** In those 100,000 adults no pulse stayed below 50 on a medicine. In 150,000 others (seed 11;
  1,767 with a new AF) two did: bisoprolol at its lowest strength was stopped after a call to the cardiologist, and
  atenolol was halved. It follows from step 1: a pulse is slow once by chance, and hardly ever twice.
- **Nobody without AF changed**: of 6,000 patients (seeds 4 and 7) 39 differ, all with AF. `FORMAT` stays 11.
- **The review by a fresh reader** found ten faults, all fixed: among them an answer that was lost when a new letter
  moved the yearly review, "still slow" years after a normal pulse and without tests, and a pulse that rose by half of
  what it should. 2,130 patients with pulses forced down were then drawn again: no answer was lost, and no note before
  an answer changed.
- **Known limit**: the second look is at the next visit within two weeks, whenever that is. It can be a day or two
  later, and the medicine is then stopped or reduced on two readings so close together.

The drawn examples are in `out/review/adult_slow_pulse_examples.md`: nine as drawn, and three with the pulse set by
hand.
