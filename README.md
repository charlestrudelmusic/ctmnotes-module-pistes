# Module Pistes de ctmNOTES

Module téléchargé par l'app **ctmNOTES** (Mac, Apple Silicon) quand on choisit « Séparer » dans le lecteur Clip :
séparation d'un morceau en pistes (voix, batterie, basse, autres) ou « Enlever la voix ».
Il ne sert à rien seul : c'est ctmNOTES qui le télécharge, vérifie son empreinte et le lance.

Le fichier du module se trouve dans les **Releases** de ce dépôt (`pistes-<version>-arm64.tar.gz`, empreinte SHA-256 dans
`manifeste.json`).

## Contenu
- Python autonome (python-build-standalone, licence PSF)
- [demucs-mlx](https://github.com/ssmall256/demucs-mlx) (MIT) : Demucs de Meta porté sur MLX
- [MLX](https://github.com/ml-explore/mlx) d'Apple (MIT), numpy (BSD), mlx-audio-io, mlx-spectro, tqdm, packaging
- Modèle `htdemucs_ft` de Demucs (Meta, MIT), enregistré en 16 bits
- `separer.py` : le petit programme lancé par ctmNOTES (visible ici)

Les licences de chaque composant sont dans le dossier `licences/` (et dans le module).

---

**ctmNOTES Stems module** — downloaded by the ctmNOTES app (Apple Silicon Macs) to split a song into stems
(vocals, drums, bass, other). Open-source components listed above; licences in `licences/`.
