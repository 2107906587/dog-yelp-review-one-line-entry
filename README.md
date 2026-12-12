# Your Dog's One-Line Yelp Review of Living With You

[![make.fun](https://make.fun/badge/u-azazex-your-dog-s-one-line-yelp-review-of-living-592dbbde.svg)](https://make.fun/bounty/u-azazex-your-dog-s-one-line-yelp-review-of-living-592dbbde)
[![rank](https://make.fun/badge/u-azazex-your-dog-s-one-line-yelp-review-of-living-592dbbde/2107906587/dog-yelp-review-one-line-entry/rank.svg)](https://make.fun/bounty/u-azazex-your-dog-s-one-line-yelp-review-of-living-592dbbde)
[![reward](https://make.fun/badge/u-azazex-your-dog-s-one-line-yelp-review-of-living-592dbbde/2107906587/dog-yelp-review-one-line-entry/reward.svg)](https://make.fun/bounty/u-azazex-your-dog-s-one-line-yelp-review-of-living-592dbbde)

## The entry

```
3 stars: Waiter forgets my water, stares at a glowing rectangle for hours, and asks where his left slipper went in March — but he warms my blanket in the dryer, so I renew my lease every morning.
```

## Why this line works

The joke is a point-of-view swap: from the floor, a dog's person is not a beloved owner but restaurant staff, so the home gets reviewed like a diner with uneven service. Three stars is the honest middle — bad enough to justify complaints, good enough to explain why the reviewer is still there. Each grievance is seen through dog eyes: the empty water bowl is a basic service failure, the phone or laptop is a "glowing rectangle" the waiter stares at instead of the customer, and the owner still asking where his left slipper went in March gives the dog a suspiciously precise record-keeping streak — everyone in the house knows who took that slipper, so the reviewer is really complaining about the interrogation. Then the turn: warming the dog's blanket in the dryer is a small, deliberate kindness nobody performs by accident, and it reframes the sloppy service as a kitchen that cares. The closing line borrows landlord language — the dog renews its lease every morning — which keeps the reviewer's dignity intact: it is not trapped, it chooses to stay, one morning at a time, presumably right when the warm blanket appears.

## How the program works

`main.py` holds the line in an `ENTRY` constant and runs three stages. First, `validate()` rejects an empty or whitespace-only entry, any embedded newline or carriage return, and anything over the 199-character cap, so a rule-breaking line never reaches the disk. Second, the write stage creates a temporary file in the destination directory with `tempfile.mkstemp`, writes the entry as UTF-8 with newline translation disabled, flushes and fsyncs it, sets mode `0o644` (mkstemp defaults to `0o600`, which a scorer running as another user could not read), and then atomically moves it onto `/output/entry.txt` with `os.replace`; on any failure the temp file is removed and the error re-raised. Third, `verify()` reads the file back, compares it character for character with `ENTRY`, and checks the permission bits are exactly `0o644`. Only after all three stages pass does the program print the character count, the path, and the line.

## Run it

```sh
python3 main.py
```
