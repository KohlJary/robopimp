# robopimp

**A manager that works for exactly one person, and it's her.**

Almost every automation pitch automates the worker and keeps the middleman. This one automates the middleman and keeps the worker. Which careers should be automated first? The ones that are mostly extraction. Pimping is the limit case, so it's where we start: *pimps are compassionate now.* Nothing in the design is about sex work, though. It's a manager for any independent worker (an artist on commission, a session musician, a freelancer), and sex work is the stress test: if it holds there, it holds anywhere.

```
pip install robopimp
robopimp redteam                     # the boyfriend attack and its cousins
robopimp sim                         # robopimp vs a decent human manager vs a pimp
robopimp sim --scenario artist       # same engine, commissions instead of bookings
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
                              robopimp  decent mgr        pimp     (sexwork, seed 1)
net_per_worker_yr                86134      100236       22620
gross_per_worker_yr              86499      117925       45240
incidents_per_1000                 0.2         5.1        12.3
would_choose_again_pct             100          70           5
wanted_out                           0           6          19
```

The pimp column loses everything, and that's the least interesting row, because we wrote the pimp. The interesting column is the **decent human manager**: a fair 15% cut, no coercion, respects her limits, lets her leave. **It beats robopimp on net to the worker**, in both scenarios. Robopimp's default screening (verified clients, one reference) turns away paying clients, and robopimp doesn't hustle for volume. Robopimp buys safety with income, and the defaults set that trade, not her. That's the next thing to build: let her tune the trade, and show her its price.

**Every number above is a projection.** The sim proves the invariants and the mechanics. Its KPIs are the assumptions in `robopimp/sim/` coming back to us, and every report says so on its first line. Real numbers need real people, and that waits on the law.

## Status

Sim only, for now. Anything past a sim gets built with sex workers, not for them, and only where the law allows it (in the US it doesn't: FOSTA and state law make the real deployment a crime). Design: RFC-0402, "Payment Required".

MIT. ⊖
