"""Your Dog's One-Line Yelp Review of Living With You.

The entry
---------
A dog does not experience a home the way its person does. From floor
level, the person is staff: the one who fills (or forgets) the water
bowl, controls the door, decides when the lights go out, and produces
food from a tall cold box the dog cannot open. So this entry reviews
the human exactly the way a diner reviews a restaurant -- a star
rating up front, a short list of service failures, and then the one
small kindness that explains why the reviewer, despite everything,
keeps coming back.

Why each detail earns its place
-------------------------------
* "3 stars" sets the tone instantly: not a disaster, not a triumph.
  A five-star dog would be mere devotion and a one-star dog would be
  a complaint; three stars is the honest middle where comedy lives,
  because it promises grievances that are real but survivable.
* "The waiter forgets my water" casts the owner as restaurant staff
  in four words and names the most basic duty a dog actually cares
  about. It is a service failure any dog owner will recognise.
* "talks to a glowing rectangle for hours" is how a phone or laptop
  looks to an animal that has no concept of either. The dog is not
  jealous of technology; it is baffled that the waiter stares at a
  lit tile instead of at the only paying customer in the room.
* "asks where his left slipper went in March" is the specific,
  slightly absurd grievance that makes the review feel lived-in
  rather than generic. The precision of "left" and "in March"
  implies the dog has been keeping records, and the reviewer's
  injured tone quietly gives the game away: everyone in the house
  knows who took that slipper, and the dog is reviewing the
  interrogation, not the loss.
* "he warms my blanket in the dryer" is the turn. It is a small,
  deliberate, slightly eccentric act of love that no one does by
  accident, and it reframes everything before it: the service is
  sloppy, but the kitchen cares.
* "so I renew my lease every morning" lands the review in landlord
  language. The dog is not trapped; it re-signs, each morning, on
  purpose -- presumably at the exact moment the warm blanket or the
  breakfast bowl appears. That daily choice is funnier and warmer
  than declaring eternal loyalty, because it keeps the reviewer's
  dignity intact while admitting the verdict never really changes.

How the program works
---------------------
The program is deliberately small and boring in the best sense: it
holds the line in a module-level constant, validates that the line
obeys the bounty rules (non-empty, a single line, at most 199
characters), writes it atomically to /output/entry.txt with
permissions any scorer account can read, then reads it back and
checks it character for character. Atomic writing matters because a
scorer should never observe a half-written file, and explicit
permissions matter because a file created by one user is useless if
the process that grades it runs as another.
"""

import os
import tempfile

# The bounty caps entries at 199 characters, so the limit lives in one
# named place instead of being sprinkled through the code as a magic
# number. If the rules ever change, this is the only line to touch.
MAX_LENGTH = 199

# Where the finished entry belongs. Kept as a constant so the write
# and verify stages can never disagree about the destination, and so
# tests can point the same functions at a temporary directory instead.
OUTPUT_PATH = "/output/entry.txt"

# The entry itself. It must stay a single line with no trailing
# newline: the newline, if any is wanted, is a property of the file
# format, not of the joke. Keeping ENTRY clean makes the character
# count honest and the read-back comparison exact.
ENTRY = (
    "3 stars: Waiter forgets my water, stares at a glowing "
    "rectangle for hours, and asks where his left slipper went "
    "in March — but he warms my blanket in the dryer, "
    "so I renew my lease every morning."
)


def validate(entry=ENTRY):
    """Check that ``entry`` obeys the bounty rules.

    Three failure modes are worth catching before anything touches
    the disk: an empty or whitespace-only line (a submission with no
    joke in it), an embedded newline or carriage return (the bounty
    asks for one line, and a stray line break would quietly turn it
    into two), and a line longer than the 199-character cap. Raising
    ValueError with a specific message beats writing a bad file and
    letting the scorer be the one to notice.
    """
    # Whitespace-only counts as empty: a line of spaces has length
    # but no content, and strip() is the honest way to test for that.
    if not entry or not entry.strip():
        raise ValueError("entry is empty or whitespace-only")
    # Check both newline spellings. "\r" alone is a line break on old
    # systems and half of one on Windows; either way it does not
    # belong inside a one-line entry.
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line")
    if len(entry) > MAX_LENGTH:
        raise ValueError(
            f"entry is {len(entry)} characters, over the {MAX_LENGTH} limit"
        )
    return entry


def write_entry(entry=ENTRY, output_path=OUTPUT_PATH):
    """Write ``entry`` to ``output_path`` atomically, mode 0o644.

    The write goes to a temporary file in the destination directory
    first, is flushed and fsynced so the bytes are really on disk,
    and is then moved over the destination with os.replace, which is
    atomic on the same filesystem. A reader therefore sees either
    the old file or the complete new one, never a torn mixture.
    """
    # The temp file must live in the destination directory: os.replace
    # is only atomic within one filesystem, and /tmp may be a
    # different mount from /output.
    destination_dir = os.path.dirname(os.path.abspath(output_path))
    os.makedirs(destination_dir, exist_ok=True)

    # mkstemp creates the file with mode 0o600 for safety. That is the
    # right default for secrets and the wrong one here, because the
    # scorer may run as a different user; we relax it to 0o644 below,
    # before the file becomes visible under its real name.
    fd, temp_path = tempfile.mkstemp(
        dir=destination_dir, prefix=".entry-", suffix=".tmp"
    )
    try:
        # newline="" disables newline translation so the bytes on disk
        # are exactly the characters in ENTRY, on every platform.
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(entry)
            # flush pushes Python's buffer into the OS; fsync pushes
            # the OS buffer onto the disk. Both are needed before the
            # rename if the file is to survive a crash intact.
            handle.flush()
            os.fsync(handle.fileno())
        # Set permissions while the file still has its temp name, so
        # there is no window where entry.txt exists but is unreadable.
        os.chmod(temp_path, 0o644)
        os.replace(temp_path, output_path)
    except BaseException:
        # Whatever went wrong, do not leave a stray temp file behind
        # to confuse the scorer or the next run. The original error
        # is re-raised so the caller sees the real cause.
        try:
            os.unlink(temp_path)
        except OSError:
            pass
        raise
    return output_path


def verify(entry=ENTRY, output_path=OUTPUT_PATH):
    """Read ``output_path`` back and check it against ``entry``.

    Writing without verifying is optimism. This reads the file as
    UTF-8 text with newline translation disabled, compares it
    character for character with the intended entry, and confirms
    the permission bits are exactly 0o644 -- readable by everyone,
    writable only by the owner.
    """
    with open(output_path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != entry:
        raise ValueError(
            f"read-back mismatch: wrote {entry!r}, read {written!r}"
        )
    # st_mode carries file-type bits as well as permissions, so mask
    # down to the low nine bits before comparing.
    mode = os.stat(output_path).st_mode & 0o777
    if mode != 0o644:
        raise ValueError(f"expected mode 0o644, found {oct(mode)}")
    return written


def main():
    """Validate, write, verify, then report what was done."""
    # Order matters: validate first so a bad line never reaches the
    # disk, and verify last so success is claimed only after proof.
    validate()
    write_entry()
    verify()
    print(f"Wrote {len(ENTRY)} characters to {OUTPUT_PATH}")
    print(ENTRY)


if __name__ == "__main__":
    main()
