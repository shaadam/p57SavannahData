(* P57 Savannah supplement, 2026-12-08: symbolic re-decisions of Propositions 1 to 4 and the appendix bounds (quantifier elimination; shares no code with the Python checks).
   Each claim line must print True; each CONTROL line is a wrong variant and must print False. *)
r[e_] := TimeConstrained[Resolve[e, Reals], 240, "TIMEOUT"];
pr[name_, v_] := Print[name, ": ", v];

(* W01 Proposition 1: m(z)+beta f(z) == mstar(z) for mstar = m + beta f, any beta; a restricted model is identifiable on three design rows *)
pr["W01 reparametrization identity", Simplify[(m[z] + beta f[z]) == ((m[z] + beta f[z]) /. beta -> beta)] && Simplify[(m[z] + b1 f[z]) - ((m[z] + (b1 - b2) f[z]) + b2 f[z]) == 0]];
x = {{1, 1/4, 0}, {1, 1/2, 1}, {1, 3/4, 1}};
pr["W01 restricted additive model rows z=1/4,1/2,3/4: det -1/4, rank 3", Det[x] == -1/4 && MatrixRank[x] == 3];
pr["W01 CONTROL two rows give rank 3", MatrixRank[x[[1 ;; 2]]] == 3];
pr["W01 CONTROL unrestricted m: beta pinned (distinct beta give distinct predictors for every m)", r[ForAll[{mm, ff, b1, b2}, b1 != b2 && ff != 0, mm + b1 ff != (mm + b1 ff - b2 ff) + b2 ff]]];

(* W02 Proposition 2 (1) and the cutoff note *)
pr["W02 strict decrease in T", r[ForAll[{u, t1, t2}, u > 0 && 0 <= t1 < t2, u/(u + t1) > u/(u + t2)]]];
pr["W02 CONTROL equal O at two T", r[ForAll[{u, t1, t2}, u > 0 && 0 <= t1 < t2, u/(u + t1) == u/(u + t2)]]];
pr["W02 O>=1/2 iff T<=U", r[ForAll[{u, t}, u > 0 && t >= 0, Equivalent[u/(u + t) >= 1/2, t <= u]]]];
pr["W02 CONTROL O>=1/2 iff T<=2U", r[ForAll[{u, t}, u > 0 && t >= 0, Equivalent[u/(u + t) >= 1/2, t <= 2 u]]]];
pr["W02 cutoff fixed for all compatible T in [0,B] iff B<=U", r[ForAll[{u, b}, u > 0 && b >= 0, Equivalent[ForAll[t, 0 <= t <= b, u/(u + t) >= 1/2], b <= u]]]];
pr["W02 unresolved (some T<=U, some T>U in [0,B]) iff B>U", r[ForAll[{u, b}, u > 0 && b >= 0, Equivalent[Exists[{t1, t2}, 0 <= t1 <= b && 0 <= t2 <= b && t1 <= u && t2 > u], b > u]]]];
pr["W02 CONTROL unresolved iff B>=U", r[ForAll[{u, b}, u > 0 && b >= 0, Equivalent[Exists[{t1, t2}, 0 <= t1 <= b && 0 <= t2 <= b && t1 <= u && t2 > u], b >= u]]]];
pr["W02 readings agree (O=1) iff T=0", r[ForAll[{u, t}, u > 0 && t >= 0, Equivalent[u/(u + t) == 1, t == 0]]]];
pr["W02 CONTROL agree iff T<=U", r[ForAll[{u, t}, u > 0 && t >= 0, Equivalent[u/(u + t) == 1, t <= u]]]];
pr["W02 second reading V/V==1 for V>0", r[ForAll[v, v > 0, v/v == 1]]];

(* W03 Proposition 2 family and the one-pixel bound *)
w = 2 k + 1;
pr["W03 central-row: (2kw+1 - kw)/w^2 == (kw+1)/w^2, ratio kw+1, at k=5: 55,111,56/121", Simplify[(2 k w + 1 - k w)/w^2 == (k w + 1)/w^2] && Simplify[((k w + 1)/w^2)/(1/w^2) == k w + 1] && ({k w, 2 k w + 1, (k w + 1)/w^2} /. k -> 5) == {55, 111, 56/121}];
pr["W03 CONTROL at k=5 jump 55/121", ((k w + 1)/w^2 /. k -> 5) == 55/121];
pr["W03 limits: central-row 1/2, diagonal 3/4", Limit[(k w + 1)/w^2, k -> Infinity] == 1/2 && Limit[(3 k^2 + 1)/(2 k + 1)^2, k -> Infinity] == 3/4];
pr["W03 CONTROL diagonal limit 1/2", Limit[(3 k^2 + 1)/(2 k + 1)^2, k -> Infinity] == 1/2];
pr["W03 diagonal jump (4k^2+1-k^2)/(2k+1)^2 == (3k^2+1)/(2k+1)^2 and <= 3/4+1/(4(2k+1)^2) for k>=1", Simplify[(4 k^2 + 1 - k^2) == 3 k^2 + 1] && r[ForAll[k, k >= 1, (3 k^2 + 1)/(2 k + 1)^2 <= 3/4 + 1/(4 (2 k + 1)^2)]]];
pr["W03 averaging bound: 1+(1-1/d)S <= 1+(3/4)(F-1) for 1<=d<=4, 0<=S<=F-1", r[ForAll[{d, s, ff}, 1 <= d <= 4 && 0 <= s <= ff - 1, 1 + (1 - 1/d) s <= 1 + (3/4) (ff - 1)]]];
pr["W03 CONTROL d<=5 allowed", r[ForAll[{d, s, ff}, 1 <= d <= 5 && 0 <= s <= ff - 1, 1 + (1 - 1/d) s <= 1 + (3/4) (ff - 1)]]];
pr["W03 (1+(3/4)(F-1))/F == 3/4+1/(4F)", Simplify[(1 + (3/4) (ff - 1))/ff == 3/4 + 1/(4 ff)]];
pr["W03 exact local change Max[b,1+M]-b == Max[0,1+M-b]", FullSimplify[Max[b, 1 + mm] - b == Max[0, 1 + mm - b], Element[{b, mm}, Reals]]];
pr["W03 whole-pixel bound 1-c/F <= 3/4+1/(4F) for c>=(F-1)/4", r[ForAll[{ff, cc}, ff >= 1 && cc >= (ff - 1)/4, 1 - cc/ff <= 3/4 + 1/(4 ff)]]];
pr["W03 integer chain 1+M-ceil(M/d) <= F-ceil((F-1)/4), F<=150", And @@ Flatten@Table[1 + mm - Ceiling[mm/d] <= ff - Ceiling[(ff - 1)/4], {ff, 1, 150}, {mm, 0, ff - 1}, {d, 1, 4}]];
pr["W03 CONTROL chain one pixel tighter", And @@ Flatten@Table[1 + mm - Ceiling[mm/d] <= ff - Ceiling[(ff - 1)/4] - 1, {ff, 2, 150}, {mm, 0, ff - 1}, {d, 1, 4}]];

(* W04 Proposition 3 and the grass floor *)
pr["W04 A=(H/L)(L/F)=H/F", Simplify[(hh/ll) (ll/ff) == hh/ff, ll != 0 && ff != 0]];
pr["W04 floor: G>=g0, O_visible>=o0, O_visible<=q => A>=g0 o0", r[ForAll[{g0, o0, g, o, q, a}, 0 < g0 <= g <= 1 && 0 < o0 <= o <= q <= 1 && a == g q, a >= g0 o0]]];
pr["W04 CONTROL drop O_visible<=q", r[ForAll[{g0, o0, g, o, q, a}, 0 < g0 <= g <= 1 && 0 < o0 <= o <= 1 && 0 < q <= 1 && a == g q, a >= g0 o0]]];
pr["W04 floor attained (g=g0, q=o=o0)", r[ForAll[{g0, o0}, 0 < g0 <= 1 && 0 < o0 <= 1, Exists[{g, o, q}, g == g0 && o == o0 && q == o0 && g q == g0 o0]]]];
pr["W04 CONTROL floor+1/100 at 1/2,1/2", r[ForAll[{g, o, q, a}, 1/2 <= g <= 1 && 1/2 <= o <= q <= 1 && a == g q, a >= 1/4 + 1/100]]];
pr["W04 g0 q<=A<=q", r[ForAll[{g0, g, q}, 0 < g0 <= g <= 1 && 0 <= q <= 1, g0 q <= g q <= q]]];
pr["W04 lower bound on q iff lower bound on A (A in [g0 q, q])", r[ForAll[{g0, qmin, g, q}, 0 < g0 <= g <= 1 && 0 < qmin <= q <= 1, g q >= g0 qmin]] && r[ForAll[{amin, g, q}, 0 < amin <= g q && 0 < g <= 1 && 0 <= q <= 1, q >= amin]]];
pr["W04 numbers 3/5*1/20 == 3/100; 1/2*1/2 == 1/4", 3/5*1/20 == 3/100 && 1/2*1/2 == 1/4];
pr["W04 CONTROL 3/5*1/20 == 3/10", 3/5*1/20 == 3/10];

(* W05 Proposition 4, eligibility, two frames, Manski *)
cond = y >= 0 && n >= 0 && u >= 0 && 0 <= e <= u && 0 <= s <= u - e && y + n + u - e > 0;
pr["W05 bounds with e ineligible unresolved units", r[ForAll[{y, n, u, e, s}, cond, y/(y + n + u) <= (y + s)/(y + n + u - e) <= (y + u)/(y + n + u)]]];
pr["W05 CONTROL positives range over all u units", r[ForAll[{y, n, u, e, s}, y >= 0 && n >= 0 && u >= 0 && 0 <= e <= u && 0 <= s <= u && y + n + u - e > 0, (y + s)/(y + n + u - e) <= (y + u)/(y + n + u)]]];
pr["W05 CONTROL upper bound (y+u-1)/J", r[ForAll[{y, n, u, e, s}, cond && u >= 1, (y + s)/(y + n + u - e) <= (y + u - 1)/(y + n + u)]]];
pr["W05 two-frame outer bounds", r[ForAll[{y1, n1, u1, s1, y2, n2, u2, s2}, y1 >= 0 && n1 >= 0 && u1 >= 0 && 0 <= s1 <= u1 && y1 + n1 + u1 > 0 && y2 >= 0 && n2 >= 0 && u2 >= 0 && 0 <= s2 <= u2 && y2 + n2 + u2 > 0,
   y1/(y1 + n1 + u1) - (y2 + u2)/(y2 + n2 + u2) <= (y1 + s1)/(y1 + n1 + u1) - (y2 + s2)/(y2 + n2 + u2) <= (y1 + u1)/(y1 + n1 + u1) - y2/(y2 + n2 + u2)]]];
pr["W05 CONTROL two-frame lower bound y1/J1-y2/J2", r[ForAll[{y1, n1, u1, s1, y2, n2, u2, s2}, y1 >= 0 && n1 >= 0 && u1 >= 0 && 0 <= s1 <= u1 && y1 + n1 + u1 > 0 && y2 >= 0 && n2 >= 0 && u2 >= 0 && 0 <= s2 <= u2 && y2 + n2 + u2 > 0,
   y1/(y1 + n1 + u1) - y2/(y2 + n2 + u2) <= (y1 + s1)/(y1 + n1 + u1) - (y2 + s2)/(y2 + n2 + u2)]]];
(* Manski (1989) worst-case bound for a binary outcome with missing labels: E[Y] in [E[Y|obs]P(obs) + k0 P(miss), E[Y|obs]P(obs) + k1 P(miss)], k0=0, k1=1 *)
mlo = (y/(y + n)) ((y + n)/(y + n + u)) + 0 (u/(y + n + u)); mhi = (y/(y + n)) ((y + n)/(y + n + u)) + 1 (u/(y + n + u));
pr["W05 Manski bound with 0/1 outcome equals [y/J,(y+u)/J]", Simplify[mlo == y/(y + n + u) && mhi == (y + u)/(y + n + u), y + n > 0 && u >= 0]];
pr["W05 CONTROL Manski lower with k0=1/2", Simplify[(y/(y + n)) ((y + n)/(y + n + u)) + (1/2) (u/(y + n + u)) == y/(y + n + u), y + n > 0 && u > 0]];
pr["W05 illustration 2,6,4: 1/6 and 1/2", {2/12, 6/12} == {1/6, 1/2} && Round[100*1/6] == 17];
pr["W05 CONTROL illustration lower 1/4", 2/12 == 1/4];

(* W06 coupled-interval projection, witness, Step 2 construction, Step 1 convexity *)
par = 0 < ql <= qu && 0 <= al <= au && 0 <= gl <= gu;
compG = Exists[{q, a}, ql <= q <= qu && al <= a <= au && a == g q];
compA = Exists[{q, g}, gl <= g <= gu && ql <= q <= qu && a == g q];
pr["W06 compatible G == [gl,gu] cap [al/qu, au/ql]", r[ForAll[{ql, qu, al, au, gl, gu, g}, Implies[par && gl <= g <= gu, Equivalent[compG, al/qu <= g <= au/ql]]]]];
pr["W06 compatible A == [al,au] cap [gl ql, gu qu]", r[ForAll[{ql, qu, al, au, gl, gu, a}, Implies[par && al <= a <= au, Equivalent[compA, gl ql <= a <= gu qu]]]]];
pr["W06 CONTROL endpoint al/ql", r[ForAll[{ql, qu, al, au, gl, gu, g}, Implies[par && gl <= g <= gu, Equivalent[compG, al/ql <= g <= au/ql]]]]];
pr["W06 witness q=1/2, A=3/10 gives G=3/5", Reduce[Exists[{q, a}, q == 1/2 && a == 3/10 && a == g q], g, Reals]];
pr["W06 Step 2 construction G=max(gl,A/qu), q=A/G satisfies both intervals for A>0 in [gl ql, gu qu]", r[ForAll[{ql, qu, gl, gu, a}, 0 < ql <= qu && 0 <= gl <= gu && 0 < a && gl ql <= a <= gu qu,
   With[{gg = Max[gl, a/qu]}, gl <= gg <= gu && ql <= a/gg <= qu]]]];
pr["W06 CONTROL construction G=gl", r[ForAll[{ql, qu, gl, gu, a}, 0 < ql <= qu && 0 < gl <= gu && 0 < a && gl ql <= a <= gu qu, ql <= a/gl <= qu]]];
pr["W06 Step 1 convexity of a closed interval", r[ForAll[{lo, hi, x1, x2, t}, lo <= hi && lo <= x1 <= hi && lo <= x2 <= hi && Min[x1, x2] <= t <= Max[x1, x2], lo <= t <= hi]]];
pr["W06 CONTROL non-convex acceptance [0,1] cup [2,3]", r[ForAll[{x1, x2, t}, (0 <= x1 <= 1 || 2 <= x1 <= 3) && (0 <= x2 <= 1 || 2 <= x2 <= 3) && Min[x1, x2] <= t <= Max[x1, x2], 0 <= t <= 1 || 2 <= t <= 3]]];
Print["MESSAGES: ", $MessageList];
