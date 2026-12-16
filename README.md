# robopimp

**A manager that works for exactly one person, and it's her.**

Almost every automation pitch automates the worker and keeps the middleman. This one automates the middleman and keeps the worker. Which careers should be automated first? The ones that are mostly extraction. Pimping is the limit case, so it's where we start: *pimps are compassionate now.* Nothing in the design is about sex work, though. It's a manager for any independent worker (an artist on commission, a session musician, a freelancer), and sex work is the stress test: if it holds there, it holds anywhere.

```
pip install robopimp
robopimp redteam                     # the boyfriend attack and its cousins
robopimp sim                         # robopimp vs a decent human manager vs a pimp
robopimp sim --scenario artist       # same engine, commissions instead of bookings
robopimp trade                       # her screening setting, priced
```

## The invariants (enforced in `core.py`, tested)

1. **Only her key steers it.** Anyone else is refused, and she's told.
2. **It never reports to a second person.** There's no setting for it. Adding a second person is how pimps get built.
3. **Her limits are the floor.** Raising one is instant. Lowering one waits out a cooling-off period *she* sets (24h by default, zero if she wants), so nobody can pressure her below them in the moment.
4. **Money never touches it.** Clients pay her directly. It records what she reports and holds nothing. A test checks the class has no field where money could sit.
5. **`fire()` is a one-message exit.** She leaves with her clients, her books, her warning list and her trace.
6. **A duress key** looks like it worked, changes nothing, and alerts the contact she chose.

## The six management functions

Screening (`screening.py`), booking (`booking.py`), pricing that never goes below her floor (`pricing.py`), books that record and never hold (`books.py`), safety with check-ins and a duress check-in that looks normal (`safety.py`), and enforcement as information: a signed warning list with **no hub**, where she picks whose lists she trusts (`warnings.py`). There's no central server, because whoever runs the hub becomes the pimp again.

## The red team: 9/9 held

No key, impersonation ("it's me, new phone"), a second reader, rerouting the money, a stolen phone with the duress key, firing it out from under her, firing it under duress, and poisoning the warning list. One known limit, printed in the output: **with her real key, he is her.** The cooling-off period holds a lowered limit for 24 hours and tells her, and she can cancel it.

## The sim, and what it already told us

```
robopimp sim                          (sexwork, seed 1)
                              robopimp  decent mgr        pimp
net_per_worker_yr                86134       73627       22620
incidents_per_1000                 0.2         6.1        12.3
would_choose_again_pct             100          75           5
wanted_out                           0           5          19
```

The pimp column loses every row, and that's the least interesting result, because we wrote the pimp. The interesting comparison is with a **decent human manager**: a fair 15% cut, no coercion, respects her limits, lets her leave, but has no check-in system and no warning network.

`robopimp trade` prices her screening setting against that manager (net per year / incidents per 1,000, mean of seeds 1-3):

| her setting | sexwork | artist |
|---|---|---|
| decent human manager | 71k / 6 | 45k / 4 |
| strict (verified + a reference) | 86k / 0.2 | **21k** / 0 |
| verified | 95k / 3 | 42k / 2 |
| loose | 83k / 8 | 61k / 4 |
| busy (verified, more bookings a week) | 138k / 3 | 42k / 2 |

In the sexwork scenario robopimp wins at every setting, and screening pays for itself: loose screening earns *less* than verified, because unverified clients are where the no-shows live. In the artist scenario, strict screening halves her income, and loose wins. So there's no right default, and the defaults shouldn't make that trade. She makes it, with the price in front of her.

(Version 0.1.0 said the decent manager beat robopimp on net in both scenarios. That came from a bug: the decent manager was booking her past her weekly cap, like the pimp. Fixed in 0.1.1.)

**Every number above is a projection.** The sim proves the invariants and the mechanics. Its KPIs are the assumptions in `robopimp/sim/` coming back to us, and every report says so on its first line. Real numbers need real people, and that waits on the law.

## Status

Sim only, for now. Anything past a sim gets built with sex workers, not for them, and only where the law allows it (in the US it doesn't: FOSTA and state law make the real deployment a crime). Design: RFC-0402, "Payment Required".

MIT. ⊖
