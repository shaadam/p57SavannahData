(* Second route (Wolfram quantifier elimination) for the interval statements checked in lines C16 and C17 of p57_appendix_checks_2026-10-26.py. *)
c17 = Resolve[ForAll[{G, ql, qu, al, au}, 0 < ql <= qu && 0 <= al <= au && G >= 0,
   Exists[q, ql <= q <= qu && al <= G q <= au] \[Equivalent] (G qu >= al && G ql <= au)], Reals];
c17ctrl = Resolve[ForAll[{G, ql, qu, al, au}, 0 < ql <= qu && 0 <= al <= au && G >= 0,
   Exists[q, ql <= q <= qu && al <= G q <= au] \[Equivalent] (G ql >= al && G qu <= au)], Reals];
c17A = Resolve[ForAll[{A, gl, gu, ql, qu}, 0 <= gl <= gu && 0 < ql <= qu,
   Exists[{G, q}, gl <= G <= gu && ql <= q <= qu && A == G q] \[Equivalent] (gl ql <= A <= gu qu)], Reals];
c17Actrl = Resolve[ForAll[{A, gl, gu, ql, qu}, 0 <= gl <= gu && 0 < ql <= qu,
   Exists[{G, q}, gl <= G <= gu && ql <= q <= qu && A == G q] \[Equivalent] (gl qu <= A <= gu ql)], Reals];
(* C16 single-triple core: A=Gq, g0<=G<=1, g0>0 implies g0 q <= A <= q *)
c16 = Resolve[ForAll[{G, q, g0}, 0 < g0 <= G <= 1 && 0 < q <= 1, g0 q <= G q <= q], Reals];
c16ctrl = Resolve[ForAll[{G, q, g0}, 0 < g0 <= G <= 1 && 0 < q <= 1, G q >= q/2], Reals];
Print["C17 G-projection exact: ", c17, "   control (swapped endpoints) : ", c17ctrl];
Print["C17 A-projection exact: ", c17A, "   control (swapped) : ", c17Actrl];
Print["C16 core g0 q <= A <= q: ", c16, "   control (A >= q/2): ", c16ctrl];
