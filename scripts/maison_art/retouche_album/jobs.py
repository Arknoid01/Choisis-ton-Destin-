# lancé avec COMFY_URL ; produit /mnt/jeux/fableris-art/kids/album/retouche/<histoire>__<scène>_<g>.png
import subprocess, os, sys
R='/mnt/jeux/dev/Choisis-ton-Destin--1.9.5-copie'; A=R+'/assets/kids/album'; Q=R+'/scripts/maison_art/gen_qwen.py'
OUT='/mnt/jeux/fableris-art/kids/album/retouche'; os.makedirs(OUT, exist_ok=True)
REF='/mnt/jeux/fableris-art/kids/album/aikito_v2/sprites/aikito_assis_1202.cut.png'
KEEP=" Change nothing else in image 1: same background, same other characters, same composition, same colors, same soft hand painted watercolor children's picture book style."
DOG=("Replace the dog in image 1 with the puppy from image 2: same round head, white face with black patches around the eyes, "
     "soft floppy ears folded down, white chest and white paws, black and white body, red scarf. The puppy stays at the same place and the same size as the dog in image 1, ")
MASK="and it wears a blue diving mask over its eyes. "
W=DOG+"in the same walking pose."+KEEP
J={}
for s in ['cirque_faux_sourires/coulisses','lumiere_peur_du_noir/entree_grotte','lumiere_peur_du_noir/prologue','lumiere_peur_du_noir/sentier_falaises',
          'mots_quon_garde/fin_lente','mots_quon_garde/fin_recre','marchand_nuages/exploration_nuages','aikito_v2/chemin_colline']: J[s]=(W,True)
for s,p in [('arrivee_lac','sitting'),('devant_maison','sitting'),('fin_au_revoir','sitting'),('fin_rester','sitting'),('nouvelle_famille','sitting'),
            ('jouer_marelle','sitting'),('chercher_maison','swimming'),('premiere_rue','swimming'),('remonter','swimming')]:
    J['ville_sous_eau/'+s]=(DOG+f"in the same {p} pose, "+MASK+KEEP,True)
SH="Remove the purple and violet patches on the floor. Under the characters paint only light soft shadows in the warm color of the floor."+KEEP
for s in ['bureau_directeur','clown_coulisses','secret_clown','photo_directeur']: J['cirque_faux_sourires/'+s]=(SH,False)
J['lumiere_peur_du_noir/indice_coquillage']=("Remove the moon on the left side of the sky and paint plain starry night sky there. Keep only the one moon in the middle of the sky."+KEEP,False)
J['boo_maison_grise/lecon_douce']=("Remove the hidden child behind the little white ghost on the left: no brown haired head, no hand, no purple legs and no orange shoes under the ghost. "
  "The ghost is only a floating white sheet with a cute face and no legs, its wavy bottom edge floats just above the bench. Keep the blond boy holding the pumpkin, the puppy, the window and the pumpkins exactly as they are."+KEEP,False)
J['ville_sous_eau/boulangere']=("There is only ONE baker: keep the smiling woman on the left and remove the second woman on the right. The baker holds out a croissant toward the child. "
  "Remove the big pancakes in the water; a few small cakes float gently near the shop window. The child swims in the water, not standing on anything. "
  "The shop sign is blank, with no letters. "+DOG+"swimming, "+MASK+KEEP,True)
J['ville_sous_eau/enfants_marelle']=("Draw a hopscotch grid painted in white chalk on the sandy lake bottom, eight squares with the numbers 1 to 8. "
  "Two children in colorful clothes play hopscotch on it, jumping and floating a little above the ground. Remove the big yellow torpedo shaped fish on the left. "
  +DOG+"sitting on the square number 5, "+MASK+KEEP,True)
J['lumiere_peur_du_noir/fin_reunion']=("Remove the yellow creature in the middle of the pool. Add dozens of small glowing creatures that look like the little blue sea creature, swimming all around in the glowing pool, "
  "and two bigger ones of the same kind swimming joyfully toward the little blue creature. Keep the child, the red lantern, the puppy and the little blue creature exactly as they are."+KEEP,False)
only=sys.argv[1:]
for s,(p,ref) in J.items():
    if only and s not in only: continue
    out=f"{OUT}/{s.replace('/','__')}"
    if all(os.path.exists(f'{out}_{g}.png') for g in (1,2,3)): continue
    cmd=['python3','-I',Q,'fix',f'{A}/{s}.webp',p,out,'1','2','3']+(['--ref',REF] if ref else [])
    for essai in range(3):
        if subprocess.run(cmd).returncode==0: break
print('FINI', len(J))
