# All our work that used to lie outside git

`pack.py` collects it from the motion work folders of both Macs (`caleb-work2`, `shop16`) and from the exports on the Desktop (`exports`). Copyrighted material stays out: films, their frames, and every sheet that shows them. What we made from them is in.

| Archive | What |
|---|---|
| `solves.tar.zst` | tracks, fits, solves, stations, joins, simulations, light models (`.glb`), tools, notes and logs, with every earlier state (`flow_before_*`, `work-*`) |
| `models.tar.zst` | the Blender files of the exchanges |
| `films.tar.zst` | films of Oscar and Bart, and their made-up sound |
| `pictures.tar.zst`, `pictures-spar.tar.zst` | renders and sheets for judging |
| `files.txt` | SHA-256, size, archive and path of every file |

The archives are in Git LFS, and `.lfsconfig` keeps a clone from downloading them. To get them:

    git lfs pull --include="oscar/archive/*" --exclude=""
    zstd -dc --long=31 oscar/archive/solves.tar.zst | tar -x -C OUT                          # everything
    zstd -dc --long=31 oscar/archive/solves.tar.zst | tar -x -C OUT caleb-work2/work/flow    # one folder

After new work: `python3 oscar/archive/pack.py`, then commit. `pack.py list` shows what it would take. shop16's folder is read from `~/CalebApps/fechtonomicon-work-archive/shop16/oscar-motion`; renew it with `rsync -a shop16:Library/Caches/oscar-motion/ THERE/` first.
