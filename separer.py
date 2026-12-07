# Module Pistes de ctmNOTES — séparation d'un fichier audio (lancé par main.js, dans un processus à part).
#   python separer.py <fichier audio> <dossier de sortie> <4|voix>
#   4    : vocals, drums, bass, other (htdemucs_ft, les 4 modèles)
#   voix : vocals + reste (= mélange − voix) (htdemucs_ft, seulement le modèle de la voix : ~4× plus rapide)
# Sortie : WAV 16 bits 44,1 kHz dans le dossier ; sur stdout, une ligne JSON par étape :
#   {"etape":"chargement"} {"etape":"separation","pct":42} {"etape":"ecriture"} {"fini":true,"pistes":{...}} ou {"erreur":"…"}
# Le modèle est enregistré en 16 bits (moitié de la taille) et remis en 32 bits en mémoire au chargement :
# même vitesse et aucune différence mesurable (essai du 2026-12-06, Notes/ESSAI-stems-clip-2026-12-06.md).
import json, os, sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
os.environ.setdefault('DEMUCS_MLX_CACHE_DIR', str(ICI / 'modeles'))
os.environ['HF_HUB_OFFLINE'] = '1'  # jamais de téléchargement pendant la séparation
os.environ['DEMUCS_MLX_OFFLINE'] = '1'


def dire(**o):
    sys.stdout.write(json.dumps(o, ensure_ascii=False) + '\n')
    sys.stdout.flush()


def brancher_progression(n_modeles):
    # demucs-mlx compte ses segments avec une barre tqdm (une par modèle) : on la remplace par des lignes JSON 0-100
    import tqdm as _t

    etat = {'barre': -1, 'dernier': -1}

    class Barre(_t.tqdm):
        def __init__(self, *a, **k):
            k['disable'] = True
            super().__init__(*a, **k)
            self._fait = 0
            etat['barre'] += 1

        def update(self, n=1):
            self._fait += n or 0
            if self.total:
                p = int((min(etat['barre'], n_modeles - 1) + min(1, self._fait / self.total)) * 100 / n_modeles)
                if p != etat['dernier']:
                    etat['dernier'] = p
                    dire(etape='separation', pct=p)

    _t.tqdm = Barre


def main():
    if len(sys.argv) != 4 or sys.argv[3] not in ('4', 'voix'):
        dire(erreur='usage : separer.py <audio> <sortie> <4|voix>')
        return 2
    src, out, mode = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    out.mkdir(parents=True, exist_ok=True)
    dire(etape='chargement')
    import mlx.core as mx

    _load = mx.load

    def load32(*a, **k):
        r = _load(*a, **k)
        if isinstance(r, dict):
            return {n: (v.astype(mx.float32) if v.dtype == mx.float16 else v) for n, v in r.items()}
        return r

    mx.load = load32
    from demucs_mlx.api import Separator
    from demucs_mlx.audio import save_audio
    import numpy as np

    # shifts=0 : une seule passe sans décalage aléatoire (shifts=1 n'en fait aussi qu'une, au hasard) → résultat stable
    # et progression visible (demucs-mlx ne montre pas la barre avec des décalages)
    sep = Separator(model='htdemucs_ft', shifts=0, progress=True, stem='vocals' if mode == 'voix' else None)
    brancher_progression(1 if mode == 'voix' else 4)
    mix, stems = sep.separate(str(src))
    dire(etape='ecriture')
    stems = {k: np.asarray(v) for k, v in stems.items()}
    if mode == 'voix':
        stems = {'vocals': stems['vocals'], 'reste': np.asarray(mix) - stems['vocals']}
    pistes = {}
    for nom, wav in stems.items():
        dest = out / f'{nom}.wav'
        save_audio(wav, dest, samplerate=sep.samplerate, clip='clamp', bits_per_sample=16)
        pistes[nom] = str(dest)
    dire(fini=True, pistes=pistes)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as e:  # message lisible pour l'app
        dire(erreur=f'{type(e).__name__}: {e}')
        sys.exit(1)
