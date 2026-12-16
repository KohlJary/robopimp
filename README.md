# robopimp

**A manager that works for exactly one person, and it's her.**

Almost every automation pitch automates the worker and keeps the middleman. This one automates the middleman and keeps the worker. Which careers to automate first? The ones that are mostly extraction. Pimping is the limit case, so it's where we start: *pimps are compassionate now.*

What makes a manager a pimp isn't the job (screening, booking, pricing, safety). It's the leverage on top: controlling the money, isolation, dependency, a cut that grows because it can. `robopimp` is the job without the leverage, enforced in code:

- **One principal.** Only she can configure it. Anyone else gets refused, and she gets told.
- **One-message exit.** `fire()` hands her everything and shuts it down.
- **Money never touches it.** There is no field for money to sit in. The cut is the compute bill, shown to her, and it can't grow.
- **Her limits are the floor.** It never agrees to anything below them.

```python
from robopimp import Manager
m = Manager(principal="her")
m.configure("boyfriend", limits={"min_rate": 0})   # refused, and she's told
m.fire("her")                                      # everything's hers, it's gone
```

Status: a design and its invariants. Sim only, for now. Anything past a sim gets built with sex workers, not for them, and only where the law allows it.

MIT. ⊖
