#!/bin/bash
# launcher.sh <peças (work/la)>: monta o launcher (página + peças da cópia do usuário) em private/launcher/, usado pelo APK e como modelo no PC
R=$(cd $(dirname $0)/..; pwd); L=$1; O=$R/private/launcher; mkdir -p $O/a
A=~/.local/share/ProjectNativ/Nativ/library/decrypted/PCSE00277/app0/sce_sys
for f in bg.mp4 bg.jpg logo.png tl.png tr.png bl.png br.png fill.png legends.ttf music.ogg move.ogg ok.ogg back.ogg check.ogg icon_checkbox.png; do cp $L/$f $O/a/; done
cp $L/icon_checkball.png $O/a/ball.png; python3 - "$L" "$O" <<'P'
import sys; from PIL import Image
L,O=sys.argv[1:]; im=Image.open(L+'/icon_wifi.png').convert('RGBA'); im=im.crop((im.width//2 if im.width>im.height else 0,0,im.width,im.height)) if im.width>im.height else im; im.crop(im.getbbox()).save(O+'/a/wifi.png')
P
cp $A/icon0.png $O/a/icon.png; cp $R/../RaymanOrigins-PC/runtime/assets/brand/canal_logo.jpg $O/a/canal.jpg
python3 - $R/nativ/packs/PCSE00277/launcher/index.html $L/panel.json $O/index.html <<'P'
import sys; h=open(sys.argv[1]).read().replace('__PANEL__',open(sys.argv[2]).read()); open(sys.argv[3],'w').write(h)
P
du -sh $O | cut -f1
