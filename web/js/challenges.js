// Small challenges for the visitor's own sequence.
const REPAIR = [1, 1, 3, 2, 4, 1];

/**
 * start: the first sequence, or null to keep the current one.
 * rows: how many rows the grid offers, or null for one more than those in use.
 * answer: what to say about a sequence described by api.py.
 */
export const CHALLENGES = {
  fix: {
    start: REPAIR,
    rows: 4,
    text: "Change one value so that this becomes a sonar sequence. Use only numbers from 1 to 4.",
    answer({ sequence, sonar }) {
      const changes = REPAIR.filter((value, i) => value !== sequence[i]).length;
      if (sequence.length !== REPAIR.length || changes > 1 || Math.max(...sequence) > 4) {
        return "Change only one value, with a number from 1 to 4. “Start again” brings the sequence back.";
      }
      if (changes === 0) return "Hint: look at the dots joined by the dashed lines.";
      return sonar
        ? "Yes! Now every move gives at most one coincidence. There are two solutions: can you find the other?"
        : "Not yet: a difference still repeats.";
    },
  },
  long: {
    start: [1, 3],
    rows: 3,
    text: "Use only the numbers 1, 2 and 3. How long can your sonar sequence be?",
    answer({ sequence, sonar }) {
      if (Math.max(...sequence) > 3) return "Use only the numbers 1, 2 and 3.";
      if (!sonar) return "A difference repeats. Change a value or remove the last one.";
      return sequence.length === 6
        ? "Yes! 6 is the longest possible with these numbers."
        : `Length ${sequence.length}, and still sonar. Can you make it longer?`;
    },
  },
  free: {
    start: null,
    rows: null,
    text: "Try any sequence you like.",
    answer: ({ sonar }) => (sonar ? "It is sonar." : "It is not sonar: a difference repeats."),
  },
};
