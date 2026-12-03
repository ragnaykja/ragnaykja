# Brand

Images and snippets for places outside GitHub that strip CSS, such as Foundry VTT package pages.
Same look as the profile: moonlight blue `#8592ad` and the paw print of the trail.

| File | Use |
| --- | --- |
| `avatar.png` | Round avatar with a moonlight ring, transparent background |
| `paw.png` | Paw print from `tools/build_assets.py` |
| `foundry-profile.html` | Author block for the end of a Foundry package description |

**Foundry:** paste `foundry-profile.html` into the description's *Source Code* view. Its images load
from this repository, so a change here shows up on every package page.

**Rebuild** (macOS, after changing the avatar or the paw):

```bash
swift tools/build_brand.swift <avatar image> brand
```
