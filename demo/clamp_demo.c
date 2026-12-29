/* Demo of the PropFuzz graded reward on the poster's clamp() example.
 * The probes are written by hand for this one function and one mutant.
 * This is NOT the PropFuzz fuzzer: no AFL++, no LLVM pass, no bandit.
 *
 * Build: gcc -std=c11 -Wall -Wextra -o clamp_demo clamp_demo.c
 * Run:   clamp_demo              the three poster inputs
 *        clamp_demo 50 7 0 0     your own inputs, as pairs a b
 */
#include <stdio.h>
#include <stdlib.h>

#define KILL_BONUS 0.5 /* beta: a value chosen only for this demo */
#define LIMIT 1000000  /* keeps a + b and a - b free of overflow */

typedef struct {
    int s;          /* value just after the mutation point */
    int out;        /* returned value, used as the output */
    unsigned edges; /* one bit per branch edge taken */
} Trace;

static Trace clamp_run(int a, int b, int mutant) {
    Trace t = {0, 0, 0};
    int s = mutant ? a - b : a + b;
    t.s = s;
    if (s > 100) { t.edges |= 1u; s = 100; } else t.edges |= 2u;
    if (s > 0)   { t.edges |= 4u; t.out = s; } else { t.edges |= 8u; t.out = 0; }
    return t;
}

/* The mutation point always runs, so level 0 cannot occur. The next statement
 * always reads s, so an infected value always reaches level 3. The return value
 * is the output, so level 4 is the same event as level 5. */
static int level(Trace o, Trace m) {
    if (o.out != m.out) return 5;
    if (o.s != m.s) return 3;
    return 1;
}

static int parse(const char *text, int *v) {
    char *end;
    long n = strtol(text, &end, 10);
    if (end == text || *end || n < -LIMIT || n > LIMIT) return 0;
    *v = (int)n;
    return 1;
}

int main(int argc, char **argv) {
    static char *poster[] = {"0", "0", "200", "1", "3", "2"};
    char **in = argc > 1 ? argv + 1 : poster;
    int n = argc > 1 ? argc - 1 : 6;
    int best = 0, live = 1;
    unsigned seen = 0;

    if (n % 2) { fprintf(stderr, "Give inputs as pairs: a b\n"); return 1; }

    printf("Original: s = a + b    Mutant: s = a - b\n\n");
    printf("%-18s %-17s %-11s %-6s %-9s %-10s %s\n", "input", "s orig/mut",
           "out", "level", "new edge", "kill-only", "PropFuzz reward");
    for (int i = 0; i < n; i += 2) {
        int a, b;
        if (!parse(in[i], &a) || !parse(in[i + 1], &b)) {
            fprintf(stderr, "Inputs must be whole numbers from -%d to %d\n", LIMIT, LIMIT);
            return 1;
        }
        Trace o = clamp_run(a, b, 0), m = clamp_run(a, b, 1);
        int lv = level(o, m), fresh = (o.edges & ~seen) != 0;
        int kill = live && lv == 5;
        double r = 0;
        if (live && lv > best) r = (lv - best) / 5.0;
        if (kill) r += KILL_BONUS;
        char x[40], s[40], out[40];
        snprintf(x, sizeof x, "(%d, %d)", a, b);
        snprintf(s, sizeof s, "%d/%d", o.s, m.s);
        snprintf(out, sizeof out, "%d/%d", o.out, m.out);
        printf("%-18s %-17s %-11s %-6d %-9s %-10s %.1f%s\n", x, s, out, lv,
               fresh ? "yes" : "no", kill ? "reward" : "0", r, kill ? "  KILLED" : "");
        seen |= o.edges;
        if (lv > best) best = lv;
        if (kill) live = 0;
    }
    printf("\nBranch edges covered: %d of 4.  Mutant: %s.\n",
           !!(seen & 1) + !!(seen & 2) + !!(seen & 4) + !!(seen & 8),
           live ? "still alive" : "killed");
    return 0;
}
